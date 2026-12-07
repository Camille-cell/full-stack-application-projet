from app.core.security import hash_password, verify_password
import hashlib

def test_hash_password_uses_random_salt():
    password="MotDePasse##"
    hash1=hash_password(password)
    hash2=hash_password(password)

    assert hash1!=hash2

def test_verify_password():
    password="MotDePasse##"
    stored=hash_password(password)

    assert verify_password(password, stored) is True
    assert verify_password("MauvaisMotDePasse", stored) is False

def test_verify_password_with_invalid_hash():
    assert verify_password("password","x") is False
    assert verify_password("password","") is False
    assert verify_password("password","pbkdf2_sha256$0$abc$def") is False


def test_verify_password_with_different_iterations():
    password="MotDePasse##"
    salt = b"0123456789abcdef"
    iterations = 10_000

    dk=hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations,)
    stored= (f"pbkdf2_sha256${iterations}"
             f"${salt.hex()}${dk.hex()}")
    assert verify_password(password, stored) is True