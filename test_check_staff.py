"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)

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

def reasons(found):
    """[(мөр, шалтгаан)] → [(мөр, шалтгаан-ийн эхний үг/код)]"""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------- Uniqueness (U2)
def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх"))
    assert reasons(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_id_same_person_is_not_u2():
    # яг ижил мөр нь U1 болно, U2 биш (нэг мөрийг хоёр дүрмээр давхар тоохгүй)
    rows = rows_of(row(), row())
    assert reasons(check_uniqueness(rows)) == [(3, "U1")]


# ------------------------------------------------------------------ Completeness
def test_cp_empty_required_and_placeholder_found():
    rows = rows_of(row(email=""), row(staff_id="S10002", email="a.b@example.edu", room="мэдээлэл байхгүй"),
                   row(staff_id="S10003", email="c.d@example.edu", ext_phone="0"))
    assert reasons(check_completeness(rows)) == [(2, "CP1"), (3, "CP2"), (4, "CP2")]


def test_cp_latin_lookalike_placeholder_is_found():
    # «байхгvй» — «ү» биш латин «v»
    rows = rows_of(row(room="мэдээлэл байхгvй"))
    assert [n for n, _ in check_completeness(rows)] == [2]


def test_cp_clean_row_and_empty_optional_not_counted():
    # заавал биш ext_phone/room үнэхээр хоосон бол зөрчил биш
    rows = rows_of(row(), row(staff_id="S10002", ext_phone="", room=""))
    assert check_completeness(rows) == []


def test_cp_whitespace_only_optional_is_placeholder():
    rows = rows_of(row(room=" "))
    assert [n for n, _ in check_completeness(rows)] == [2]


# ---------------------------------------------------------------------- Validity
def test_v_bad_emails_are_found():
    bad = ["batbayar.s@example", "ariunaa.s@@example.edu", "uyanga.bexample.edu", "nomin.n@example.edu."]
    rows = rows_of(*[row(email=e) for e in bad])
    assert [n for n, _ in check_validity(rows)] == [2, 3, 4, 5]


def test_v_multiple_emails_in_one_cell_found():
    rows = rows_of(row(email="a.b@example.edu; info@example.edu"),
                   row(email="a.b@example.edu, info@example.edu"),
                   row(email="a.b@example.edu info@example.edu"))
    assert reasons(check_validity(rows)) == [(2, "V2"), (3, "V2"), (4, "V2")]


def test_v_bad_dates_found():
    rows = rows_of(row(hire_date="2019/03/15"), row(hire_date="15.03.2019"), row(hire_date="2026-13-01"))
    assert [n for n, _ in check_validity(rows)] == [2, 3, 4]


def test_v_hire_date_boundary_asof():
    # as-of 2026-09-01: тэр өдөр зөв, дараагийн өдөр зөрчил
    ok = check_validity(rows_of(row(hire_date="2026-09-01")))
    bad = check_validity(rows_of(row(hire_date="2026-09-02")))
    assert ok == []
    assert reasons(bad) == [(2, "V7")]


def test_v_clean_row_and_room_with_letter_not_counted():
    assert check_validity(rows_of(row(), row(room="321а"), row(ext_phone="", room=""))) == []


def test_v_placeholder_not_double_counted_as_validity():
    # орлуулагч утга нь Completeness-ийн зөрчил; Validity-д дахин тоохгүй
    rows = rows_of(row(ext_phone="0", room="-", email=""))
    assert check_validity(rows) == []


# ------------------------------------------------------------------- Consistency
def test_cs_latin_lookalike_and_spaces_in_name_found():
    rows = rows_of(row(firstname="Эpдэнэ"),            # латин p
                   row(lastname=" Сүх"), row(lastname="Номин "), row(firstname="Нямдорж  "))
    assert [n for n, _ in check_consistency(rows)] == [2, 3, 4, 5]


def test_cs_education_outside_list_found():
    rows = rows_of(*[row(education=e) for e in ("MSc", "Master", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)")])
    assert [n for n, _ in check_consistency(rows)] == [2, 3, 4, 5, 6, 7]


def test_cs_clean_names_hyphen_and_listed_values_not_counted():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ", education="Доктор", job_title="Дэд профессор"))
    assert check_consistency(rows) == []


# ---------------------------------------------------------------------- Accuracy
def test_a_unit_name_mismatch_found():
    rows = rows_of(row(unit_id="U02"))   # unit_name нь U01-ийнх хэвээр
    assert reasons(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a_unknown_unit_id_found():
    rows = rows_of(row(unit_id="U99"))
    assert reasons(check_accuracy(rows, UNITS)) == [(2, "A1")]


def test_a_matching_unit_not_counted():
    assert check_accuracy(rows_of(row()), UNITS) == []


# ------------------------------------------------------------------- Timeliness
def test_t_stale_record_found():
    assert reasons(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_t_boundary_2024_09_01_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_t_recent_record_not_counted():
    assert check_timeliness(rows_of(row(updated_at="2026-03-01"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_unique_combination_is_found():
    rows = rows_of(row(), row(), row(unit_id="U02", job_title="Профессор", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_shared_combinations_not_counted():
    rows = rows_of(row(), row(staff_id="S10002"))
    assert k_anonymity(rows) == []


# ---------------------------------------------- нэгдсэн: цэвэр мөр хэзээ ч зөрчил биш
def test_clean_row_has_no_violations_in_any_dimension():
    rows = rows_of(row())
    assert check_uniqueness(rows) == [] and check_completeness(rows) == []
    assert check_validity(rows) == [] and check_consistency(rows) == []
    assert check_accuracy(rows, UNITS) == [] and check_timeliness(rows) == []
