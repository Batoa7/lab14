import pytest

import validators


# ---------- is_valid_email ----------

@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "a@b",
        "@",
        "user@test.org",
        "user@test.com.au",
        "user@mytest.com",
        "user@TEST.COM",
        "a@b@c.com",
        "@example.com",
        "user@",
    ],
)
def test_is_valid_email_accepts(email):
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "",
        "plainstring",
        "user.example.com",
        " ",
        "user@test.com",
        "@test.com",
        "a@b@test.com",
    ],
)
def test_is_valid_email_rejects(email):
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize("bad", [None, 123, 4.5, ["a@b"], {"a": "@"}])
def test_is_valid_email_non_string_raises(bad):
    # `in` / `.endswith` are unsupported (or behave differently) for these types
    with pytest.raises((TypeError, AttributeError)):
        validators.is_valid_email(bad)


def test_is_valid_email_bytes_raises():
    with pytest.raises(TypeError):
        validators.is_valid_email(b"user@example.com")


# ---------- password_strength ----------

@pytest.mark.parametrize(
    "pw",
    [
        "",
        "a",
        "1234567",
        "abcdefg",
        "abc123",
        "a1b2c3d",       # 7 chars, digit+alpha -> still weak
        "       ",       # 7 spaces
        "!@#$%^&",
    ],
)
def test_password_strength_weak(pw):
    assert validators.password_strength(pw) == "weak"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",          # exactly 8, letters only
        "12345678",          # exactly 8, digits only
        "abcdefghijklmnop",
        "ABCDEFGH",
        "1234567890123",
        "!@#$%^&*",          # 8 symbols, no alpha/digit
        "        ",          # 8 spaces
        "abcd!@#$",          # alpha + symbols, no digit
        "1234!@#$",          # digit + symbols, no alpha
    ],
)
def test_password_strength_medium(pw):
    assert validators.password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",          # exactly 8, boundary
        "1abcdefg",
        "Passw0rd",
        "Abcdef12!",
        "a" * 7 + "9",
        "9" + "Z" * 20,
        "пароль123",         # unicode alpha + digit
    ],
)
def test_password_strength_strong(pw):
    assert validators.password_strength(pw) == "strong"


def test_password_strength_length_boundary():
    assert validators.password_strength("a1" * 3 + "bc"[:1]) == "weak"   # len 7
    assert validators.password_strength("a1" * 4) == "strong"             # len 8


@pytest.mark.parametrize("bad", [None, 123, 4.5])
def test_password_strength_non_sized_raises(bad):
    with pytest.raises(TypeError):
        validators.password_strength(bad)


def test_password_strength_list_input_iterates_elements():
    # Documents duck-typing: a list of 8 single-char strings behaves like a string
    pw = list("abcdefg1")
    assert validators.password_strength(pw) == "strong"
