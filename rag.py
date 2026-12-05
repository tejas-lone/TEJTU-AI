
# ==========================================
# TEJTU AI - LOCAL PDF RAG SYSTEM
# Sentence Transformers + LanceDB
# ==========================================

import os
import uuid

import lancedb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. CONFIGURATION
# ==========================================

DB_PATH = "tejtu_rag_local_db"
TABLE_NAME = "tejtu_documents"

MODEL_NAME = "all-MiniLM-L6-v2"

db = lancedb.connect(DB_PATH)

# Load model only when first needed
_embedding_model = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        print("Loading TEJTU local embedding model...")
        _embedding_model = SentenceTransformer(MODEL_NAME)
        print("Embedding model loaded successfully!")

    return _embedding_model


# ==========================================
# 2. GENERATE EMBEDDINGS
# ==========================================

def create_embeddings(texts):

    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        batch_size=32,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    return embeddings.tolist()


# ==========================================
# 3. EXTRACT PDF TEXT
# ==========================================

def extract_pdf_text(pdf_file):

    reader = PdfReader(pdf_file)

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text() or ""

        if page_text.strip():

            extracted_pages.append(
                f"[Page {page_number}]\n{page_text}"
            )

    return "\n\n".join(extracted_pages)


# ==========================================
# 4. SPLIT TEXT INTO CHUNKS
# ==========================================

def split_text(text, chunk_size=1000, overlap=150):

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    chunks = []

    start = 0
    step = chunk_size - overlap

    while start < len(text):

        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        start += step

    return chunks


# ==========================================
# 5. GET DATABASE TABLE
# ==========================================

def get_table():

    try:
        return db.open_table(TABLE_NAME)

    except Exception:
        return None


# ==========================================
# 6. UPLOAD PDF
# ==========================================

def upload_pdf(pdf_file, user_id):

    if user_id is None:
        return False, "Invalid user account."

    try:

        filename = os.path.basename(pdf_file.name)

        # Extract text
        text = extract_pdf_text(pdf_file)

        if not text.strip():
            return False, (
                "No readable text found in this PDF. "
                "Scanned PDFs need OCR."
            )

        # Split text
        chunks = split_text(text)

        if not chunks:
            return False, "No document chunks created."

        # Generate local embeddings
        embeddings = create_embeddings(chunks)

        records = []

        for chunk, embedding in zip(chunks, embeddings):

            records.append({
                "id": str(uuid.uuid4()),
                "user_id": int(user_id),
                "document_name": filename,
                "chunk_text": chunk,
                "vector": embedding
            })

        # Open or create table
        table = get_table()

        if table is None:

            db.create_table(
                TABLE_NAME,
                data=records
            )

        else:

            # Replace same user's previous PDF
            escaped_filename = filename.replace("'", "''")

            table.delete(
                f"user_id = {int(user_id)} "
                f"AND document_name = '{escaped_filename}'"
            )

            table.add(records)

        return True, (
            f"{filename} uploaded successfully! "
            f"{len(chunks)} chunks processed."
        )

    except Exception as error:

        return False, f"PDF upload failed: {str(error)}"


# ==========================================
# 7. SEARCH PDF
# ==========================================

def search_pdf(question, user_id, limit=4):

    if not question.strip() or user_id is None:
        return []

    try:

        table = get_table()

        if table is None:
            return []

        # Local query embedding
        query_embedding = create_embeddings([question])[0]

        # Search only current user's documents
        results = (
            table.search(query_embedding)
            .where(f"user_id = {int(user_id)}")
            .limit(limit)
            .to_list()
        )

        return results

    except Exception as error:

        print("PDF Search Error:", error)

        return []


# ==========================================
# 8. GET PDF CONTEXT
# ==========================================

def get_pdf_context(question, user_id):

    results = search_pdf(question, user_id)

    if not results:
        return None

    context_parts = []

    for item in results:

        context_parts.append(
            f"""
Document: {item['document_name']}

Content:
{item['chunk_text']}
"""
        )

    return "\n\n".join(context_parts)


# ==========================================
# 9. GET USER DOCUMENTS
# ==========================================

def get_user_documents(user_id):

    try:

        table = get_table()

        if table is None:
            return []

        records = table.to_arrow().to_pylist()

        documents = {
            item["document_name"]
            for item in records
            if item["user_id"] == int(user_id)
        }

        return sorted(documents)

    except Exception as error:

        print("Document List Error:", error)

        return []


# ==========================================
# 10. DELETE ONE PDF
# ==========================================

def delete_pdf(filename, user_id):

    try:

        table = get_table()

        if table is None:
            return False, "No documents found."

        escaped_filename = filename.replace("'", "''")

        table.delete(
            f"user_id = {int(user_id)} "
            f"AND document_name = '{escaped_filename}'"
        )

        return True, f"{filename} deleted successfully."

    except Exception as error:

        return False, f"Delete failed: {str(error)}"


# ==========================================
# 11. DELETE ALL USER PDFs
# ==========================================

def delete_all_user_pdfs(user_id):

    try:

        table = get_table()

        if table is None:
            return False, "No documents found."

        table.delete(
            f"user_id = {int(user_id)}"
        )

        return True, "All your PDFs deleted successfully."

    except Exception as error:

        return False, f"Delete failed: {str(error)}"
