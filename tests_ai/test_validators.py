import pytest

import validators


# ---------- is_valid_email: зөв хэлбэрүүд ----------
@pytest.mark.parametrize(
    "email",
    [
        "a@b.co",
        "user@example.com",
        "first.last@mail.example.org",
        "x@a.b",
        "user+tag@domain.mn",
        "a@b.c.d",
    ],
)
def test_email_valid(email):
    assert validators.is_valid_email(email) is True


# ---------- Дүрэм 1: '@' яг нэг байх ёстой ----------
@pytest.mark.parametrize(
    "email",
    [
        "plainaddress",
        "",
        "user.example.com",
        "a@@b.co",
        "a@b@c.co",
        "@@",
        "a@b.co@",
    ],
)
def test_email_at_sign_count_must_be_exactly_one(email):
    assert validators.is_valid_email(email) is False


# ---------- Дүрэм 2: '@'-ийн дараа дор хаяж нэг '.' ----------
@pytest.mark.parametrize(
    "email",
    [
        "user@domain",
        "user@localhost",
        "a@b",
        "user@",
        "a.b@domain",  # '.' зөвхөн '@'-ийн өмнө байгаа нь хангалтгүй
    ],
)
def test_email_domain_must_contain_dot(email):
    assert validators.is_valid_email(email) is False


# ---------- Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш ----------
@pytest.mark.parametrize(
    "email",
    [
        "@b.co",
        "@example.com",
        "@a.b",
    ],
)
def test_email_local_part_must_not_be_empty(email):
    assert validators.is_valid_email(email) is False


# ---------- Дүрэм 4: test.com домэйныг хүлээж авахгүй ----------
@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",
        "a@test.com",
        "john.doe@test.com",
    ],
)
def test_email_test_com_domain_rejected(email):
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@test.org",
        "user@mytest.com",
        "user@test.co",
    ],
)
def test_email_similar_to_test_com_but_allowed(email):
    assert validators.is_valid_email(email) is True


# ---------- password_strength: weak ----------
@pytest.mark.parametrize(
    "pw",
    [
        "",
        "a",
        "1",
        "abc123",
        "abcd123",  # урт 7, тоо+үсэгтэй ч weak
        "1234567",  # урт 7
        "Abcdef1",  # урт 7 (зааг)
        "!!!!!!!",  # урт 7
    ],
)
def test_password_weak_when_shorter_than_8(pw):
    assert validators.password_strength(pw) == "weak"


# ---------- password_strength: medium ----------
@pytest.mark.parametrize(
    "pw",
    [
        "12345678",  # зөвхөн тоо, урт 8 (зааг)
        "abcdefgh",  # зөвхөн үсэг, урт 8 (зааг)
        "ABCDEFGHIJ",  # зөвхөн том үсэг
        "1234567890123",  # урт тоо
        "!!!!!!!!",  # тоо ч үсэг ч байхгүй
        "        ",  # 8 хоосон зай
    ],
)
def test_password_medium_when_long_but_missing_digit_or_letter(pw):
    assert validators.password_strength(pw) == "medium"


# ---------- password_strength: strong ----------
@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",  # урт 8 (зааг), тоо+үсэг
        "1bcdefgh",
        "Passw0rd",
        "a1" * 10,
        "abc123!@#",
        "1234567a",
    ],
)
def test_password_strong_when_long_with_digit_and_letter(pw):
    assert validators.password_strength(pw) == "strong"


# ---------- Урт 7 / 8 заагийг тусад нь шалгах ----------
def test_password_length_boundary_7_vs_8():
    assert validators.password_strength("abc1234") == "weak"
    assert validators.password_strength("abc12345") == "strong"
    assert validators.password_strength("abcdefgh") == "medium"
    assert validators.password_strength("abcdefg") == "weak"


# ---------- Буцах утга нь зөвхөн гурван утгын нэг ----------
@pytest.mark.parametrize("pw", ["", "short", "12345678", "abcdefgh", "abc12345"])
def test_password_returns_known_label(pw):
    assert validators.password_strength(pw) in {"weak", "medium", "strong"}
