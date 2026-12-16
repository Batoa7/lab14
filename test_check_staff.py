"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity, k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    return [why.split()[0] for _, why in found]


# ------------------------------------------------------------------ Uniqueness
def test_u2_same_id_other_person_flags_lower_row():
    rows = rows_of(row(), row(firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == [(3, "U2 S10001 мөр 2-д өөр хүнд олгогдсон")]


def test_u2_same_person_other_fields_is_not_u2():
    # Нэг хүн, нэг ID, зөвхөн утас өөр -> өөр хүнд олгогдоогүй
    rows = rows_of(row(), row(ext_phone="9999"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c1_required_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(email=value)))) == ["C1"]


@pytest.mark.parametrize("field,value", [("room", "-"), ("room", " "), ("ext_phone", "0"),
                                         ("room", "мэдээлэл байхгvй")])
def test_c2_optional_placeholder_is_found(field, value):
    assert codes(check_completeness(rows_of(row(**{field: value})))) == ["C2"]


def test_completeness_clean_row_and_empty_optional_ok():
    assert check_completeness(rows_of(row(), row(room="", ext_phone=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email,code", [
    ("bold.b@example", "V2"), ("bold.b@@example.edu", "V2"), ("bold.bexample.edu", "V2"),
    ("bold.b@example.edu.", "V2"),
    ("a@example.edu; b@example.edu", "V3"), ("a@example.edu,b@example.edu", "V3"),
    ("a@example.edu b@example.edu", "V3"),
])
def test_validity_email_errors(email, code):
    assert codes(check_validity(rows_of(row(email=email)))) == [code]


@pytest.mark.parametrize("kw,code", [
    ({"staff_id": "S1234"}, "V1"), ({"ext_phone": "123"}, "V4"), ({"room": "30a"}, "V5"),
    ({"hire_date": "2019/03/15"}, "V6"), ({"hire_date": "2026-13-01"}, "V6"),
    ({"updated_at": "15.03.2026"}, "V6"), ({"hire_date": "2026-09-02"}, "V7"),
])
def test_validity_other_errors(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [code]


def test_validity_clean_and_boundaries_ok():
    rows = rows_of(row(), row(hire_date="2026-09-01"), row(room="321а"), row(room="", ext_phone=""))
    assert check_validity(rows) == []


def test_validity_skips_placeholder_counted_in_completeness():
    assert check_validity(rows_of(row(email=""), row(room="мэдээлэл байхгүй"))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("kw,code", [
    ({"firstname": "Tэмүүлэн"}, "K1"),          # латин T
    ({"lastname": "Эpдэнэ"}, "K1"),             # латин p
    ({"firstname": "Бат "}, "K2"), ({"lastname": " Сүх"}, "K2"), ({"firstname": "Нямдорж  "}, "K2"),
    ({"job_title": "Lecturer"}, "K3"),
    ({"education": "MSc"}, "K4"), ({"education": "магистр"}, "K4"), ({"education": "Магистр "}, "K4"),
])
def test_consistency_errors(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [code]


def test_consistency_clean_and_hyphen_name_ok():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ"), row(education="Доктор", job_title="Дэд профессор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_accuracy_unknown_unit_and_wrong_name():
    rows = rows_of(row(unit_id="U99"), row(unit_name="Программ хангамжийн тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == ["A1", "A2"]


def test_accuracy_clean_rows_ok():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_one_day_before_boundary():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == ["T1"]


def test_t1_boundary_day_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row())) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combination():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]
