"""AI (Claude) үүсгэсэн тестүүд — validators.py-ийн СПЕЦИФИКАЦИЙН (docstring) дагуу.

Тест бүр дээр спецификацийн аль заалтыг шалгаж буйг тэмдэглэв.
"""
import pytest

from validators import is_valid_email, password_strength


# --------------------------------------------------------------- is_valid_email
@pytest.mark.parametrize("email", [
    "user@example.com",
    "a@b.co",
    "first.last@mail.example.org",
    "x@y.z",
])
def test_email_valid_addresses(email):
    # бүх заалт биелнэ → True
    assert is_valid_email(email) is True


@pytest.mark.parametrize("email", [
    "userexample.com",
    "plainstring",
    "",
])
def test_email_requires_at_sign(email):
    # spec #1: '@' байх ёстой
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", [
    "a@@b.com",
    "a@b@c.com",
    "@@",
])
def test_email_exactly_one_at_sign(email):
    # spec #1: '@' яг НЭГ байх ёстой
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", [
    "user@localhost",
    "user@example",
    "a@b",
])
def test_email_domain_needs_dot(email):
    # spec #2: '@'-ийн ДАРАА дор хаяж нэг '.' байх ёстой
    assert is_valid_email(email) is False


def test_email_dot_only_before_at_is_not_enough():
    # spec #2: '.' нь '@'-ийн ДАРАА байх ёстой, өмнө нь байх нь хүрэлцэхгүй
    assert is_valid_email("first.last@localhost") is False


@pytest.mark.parametrize("email", [
    "@example.com",
    "@b.co",
])
def test_email_local_part_not_empty(email):
    # spec #3: '@'-ийн өмнөх хэсэг хоосон биш
    assert is_valid_email(email) is False


def test_email_test_com_rejected():
    # spec #4: test.com домэйн хүлээн авахгүй
    assert is_valid_email("someone@test.com") is False


def test_email_similar_domain_not_rejected():
    # spec #4: зөвхөн test.com-ийг хориглоно, төстэй домэйнийг биш
    assert is_valid_email("someone@mytest.com") is True
    assert is_valid_email("someone@test.com.mn") is True


def test_email_subdomain_of_test_com_not_rejected():
    # spec #4: «test.com домэйн» — дэд домэйн (a.test.com) өөр домэйн
    assert is_valid_email("someone@dev.test.com") is True


# ---- СПЕЦИФИКАЦИ ТОДОРХОЙГҮЙ тохиолдол #1 ----
# Шийдвэр (README-д үндэслэл): spec #2 нь зөвхөн «домэйн хэсэгт дор хаяж нэг '.' байх»-ыг
# шаарддаг. Домэйны нэрийн хэлбэрийн нэмэлт дүрмийг (хоосон label хориглох) бизнесийн
# шаардлага заагаагүй тул бид зохиож нэмэхгүй → 'a@.com' = True. AI-ийн анхны таамаглал
# (False) спецификациас давсан байсан тул тестийг устгалгүй, хүлээлтийг заавалд нь тааруулав.
def test_email_empty_domain_label_ambiguous():
    assert is_valid_email("a@.com") is True


# ---- СПЕЦИФИКАЦИ ТОДОРХОЙГҮЙ тохиолдол #2 (AI-ийн таамаглал: хориглох) ----
def test_email_test_com_uppercase_ambiguous():
    # spec #4: домэйны нэр том/жижиг үсгийг ялгадаггүй гэж үзвэл хориглох ёстой
    assert is_valid_email("A@TEST.COM") is False


# ------------------------------------------------------------ password_strength
@pytest.mark.parametrize("pw", ["", "a", "abc123", "abcde12", "1234567", "Ab1!xyz"])
def test_password_weak_when_shorter_than_8(pw):
    # weak: урт < 8 (7 тэмдэгт хүртэл)
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", ["12345678", "abcdefgh", "ABCDEFGH", "!!!!!!!!", "12345678901234"])
def test_password_medium_when_one_kind_missing(pw):
    # medium: урт >= 8, тоо ЭСВЭЛ үсэг дутуу
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", ["abcdefg1", "Abcdefg1", "1abcdefg", "pass1234", "Пароль123"])
def test_password_strong_with_digit_and_letter(pw):
    # strong: урт >= 8, дор хаяж нэг тоо БА нэг үсэг
    assert password_strength(pw) == "strong"


def test_password_boundary_length_7_vs_8():
    # зааг: 7 → weak, 8 → strong (тоо+үсэгтэй)
    assert password_strength("abcdef1") == "weak"
    assert password_strength("abcdefg1") == "strong"
