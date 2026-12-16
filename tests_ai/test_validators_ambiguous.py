"""Спецификаци тодорхойгүй тохиолдлууд (AI-гүй, өөрөө нэмсэн).

Сонгосон тайлбар, үндэслэлийг README-ийн Ажил 2 хэсэгт бичсэн.
"""
import pytest

import validators


@pytest.mark.parametrize("email", ["A@TEST.COM", "a@Test.Com", "a@test.com"])
def test_test_com_rejected_case_insensitive(email):
    # Домэйн нэр том жижиг үсэг ялгадаггүй тул TEST.COM нь test.com-той ижил домэйн
    assert validators.is_valid_email(email) is False


def test_dot_right_after_at_is_accepted_literally():
    # Спек: "@-ийн ДАРААХ хэсэгт дор хаяж нэг '.'" -> "a@.com"-д '.' бий
    assert validators.is_valid_email("a@.com") is True


@pytest.mark.parametrize("email", ["a@sub.test.com", "a@test.com.au", "a@mytest.com"])
def test_other_domains_containing_test_com_are_allowed(email):
    # Спек зөвхөн test.com домэйныг хориглосон
    assert validators.is_valid_email(email) is True
