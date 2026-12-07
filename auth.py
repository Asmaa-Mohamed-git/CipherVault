import hashlib
import hmac
import os
from database import get_connection

ITERATIONS = 600_000


def hash_password(password, salt=None):
    if salt is None:
        salt = os.urandom(16)
    derived_key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )
    return derived_key.hex(), salt.hex()


def register_user(username, password):
    password_hash, salt = hash_password(password)
    connection = get_connection()
    try:
        connection.execute(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username, password_hash, salt)
        )
        connection.commit()
        return True, "Registration successful! You can now log in."
    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            return False, "This username is already registered."
        return False, "Could not create the account. Please try again."
    finally:
        connection.close()


def authenticate_user(username, password):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT password_hash, salt FROM users WHERE username = ?",
            (username,)
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        return False

    stored_hash, salt_hex = row
    calculated_hash, _ = hash_password(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(calculated_hash, stored_hash)
