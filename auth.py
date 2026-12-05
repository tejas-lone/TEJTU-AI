
import hashlib
import hmac
import secrets

from database import create_user, get_user_by_username


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        310000
    )

    return salt.hex(), password_hash.hex()


def register_user(username, password):
    username = username.strip()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if len(username) > 30:
        return False, "Username must not exceed 30 characters."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    salt, password_hash = hash_password(password)

    try:
        create_user(username, salt, password_hash)
        return True, "Account created successfully!"

    except Exception as error:
        if "UNIQUE" in str(error).upper():
            return False, "Username already exists."

        return False, "Registration failed. Please try again."


def login_user(username, password):
    user = get_user_by_username(username.strip())

    if not user:
        return None

    salt = bytes.fromhex(user["salt"])
    _, entered_hash = hash_password(password, salt)

    if hmac.compare_digest(entered_hash, user["password_hash"]):
        return {
            "id": user["id"],
            "username": user["username"]
        }

    return None
