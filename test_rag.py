
import io
from rag import upload_pdf, get_user_documents, get_pdf_context

# Sample PDF file path
PDF_PATH = "sample.pdf"

# Test user ID
USER_ID = 1

try:
    with open(PDF_PATH, "rb") as pdf:
        pdf_file = io.BytesIO(pdf.read())
        pdf_file.name = PDF_PATH

    success, message = upload_pdf(pdf_file, USER_ID)

    print("UPLOAD:", message)

    if success:
        print("\nDOCUMENTS:")
        print(get_user_documents(USER_ID))

        print("\nPDF SEARCH TEST:")
        context = get_pdf_context(
            "What is this document about?",
            USER_ID
        )

        print(context or "No relevant content found.")

except FileNotFoundError:
    print("Please put a PDF named sample.pdf in your project folder.")

except Exception as error:
    print("TEST ERROR:", error)
