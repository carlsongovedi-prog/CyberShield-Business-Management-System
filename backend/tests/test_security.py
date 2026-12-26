from app.core.security import hash_password, verify_password


def test_password_is_hashed():
    password = "CBMS-Test-Password-2026"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")


def test_correct_password_is_accepted():
    password = "CBMS-Test-Password-2026"


    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_wrong_password_is_rejected():
    password = "CBMS-Test-Password-2026"

    hashed = hash_password(password)

    assert verify_password("Wrong-Password", hashed) is False
