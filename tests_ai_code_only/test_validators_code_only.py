"""AI (Claude)-д ЗӨВХӨН кодыг (docstring-гүй) өгч бичүүлсэн тестүүд.

Спецификацгүй тул AI кодын ажиллагааг «зөв» гэж үзсэн.
"""
import pytest

from validators import is_valid_email, password_strength


def test_email_without_at_is_invalid():
    assert is_valid_email("userexample.com") is False


def test_email_with_at_is_valid():
    assert is_valid_email("user@example.com") is True


def test_email_test_com_is_rejected():
    assert is_valid_email("someone@test.com") is False


def test_email_other_domain_is_accepted():
    assert is_valid_email("someone@mytest.com") is True


# Доорх хоёр нь кодын одоогийн үр дүн (True)-г «хэвийн» гэж үзсэн тест
def test_email_minimal_with_at_only_check():
    assert is_valid_email("a@b") is True


def test_email_empty_local_part_accepted_by_code():
    assert is_valid_email("@example.com") is True


def test_email_multiple_at_accepted_by_code():
    assert is_valid_email("a@@b.com") is True


@pytest.mark.parametrize("pw", ["", "short", "1234567"])
def test_password_short_is_weak(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", ["12345678", "abcdefgh"])
def test_password_long_single_kind_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", ["abcdefg1", "Passw0rd!"])
def test_password_long_mixed_is_strong(pw):
    assert password_strength(pw) == "strong"
