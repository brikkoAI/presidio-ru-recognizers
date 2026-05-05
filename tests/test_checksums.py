# SPDX-License-Identifier: MIT
"""Unit tests for the pure-stdlib checksum primitives."""

from __future__ import annotations

import pytest

from presidio_ru_recognizers.checksums import (
    inn10,
    inn12,
    luhn,
    ogrn,
    ogrnip,
    snils,
)
from tests.fixtures import (
    INVALID_INN10,
    INVALID_INN12,
    INVALID_LUHN,
    INVALID_OGRN,
    INVALID_OGRNIP,
    INVALID_SNILS_FORMATTED,
    VALID_INN10,
    VALID_INN12,
    VALID_LUHN,
    VALID_OGRN,
    VALID_OGRNIP,
    VALID_SNILS_BARE,
    VALID_SNILS_FORMATTED,
)

# ---------- ИНН ------------------------------------------------------


class TestInn10:
    @pytest.mark.parametrize("value", VALID_INN10)
    def test_real_companies_validate(self, value: str) -> None:
        assert inn10(value) is True

    @pytest.mark.parametrize("value", INVALID_INN10)
    def test_invalid_rejected(self, value: str) -> None:
        assert inn10(value) is False

    def test_wrong_length(self) -> None:
        assert inn10("123") is False
        assert inn10("12345678901") is False

    def test_strips_separators(self) -> None:
        # Sberbank ИНН with arbitrary separators
        assert inn10("7707-083893") is True
        assert inn10("7707 083 893") is True

    def test_empty(self) -> None:
        assert inn10("") is False

    def test_non_digit_only(self) -> None:
        assert inn10("abcdefghij") is False


class TestInn12:
    @pytest.mark.parametrize("value", VALID_INN12)
    def test_synthetic_validate(self, value: str) -> None:
        assert inn12(value) is True

    @pytest.mark.parametrize("value", INVALID_INN12)
    def test_invalid_rejected(self, value: str) -> None:
        assert inn12(value) is False

    def test_strips_separators(self) -> None:
        assert inn12("770708-389324") is True

    def test_wrong_length(self) -> None:
        assert inn12("12345") is False


# ---------- СНИЛС ----------------------------------------------------


class TestSnils:
    @pytest.mark.parametrize("value", VALID_SNILS_FORMATTED)
    def test_formatted_validates(self, value: str) -> None:
        assert snils(value) is True

    @pytest.mark.parametrize("value", VALID_SNILS_BARE)
    def test_bare_validates(self, value: str) -> None:
        assert snils(value) is True

    @pytest.mark.parametrize("value", INVALID_SNILS_FORMATTED)
    def test_invalid_rejected(self, value: str) -> None:
        assert snils(value) is False

    def test_early_issue_zero_checksum(self) -> None:
        # Early СНИЛС (<= 001-001-998) — checksum always 00
        assert snils("00000000000") is True
        assert snils("000000123 00") is True
        assert snils("001-001-998 00") is True
        assert snils("001-001-998 12") is False

    def test_overflow_branch(self) -> None:
        # S > 101 case — pick a prefix that produces large weighted sum.
        # 999999999 → S = 9*(9+8+7+6+5+4+3+2+1) = 9*45 = 405; 405 % 101 = 1
        assert snils("999999999 01") is True


# ---------- ОГРН / ОГРНИП -------------------------------------------


class TestOgrn:
    @pytest.mark.parametrize("value", VALID_OGRN)
    def test_real_companies_validate(self, value: str) -> None:
        assert ogrn(value) is True

    @pytest.mark.parametrize("value", INVALID_OGRN)
    def test_invalid_rejected(self, value: str) -> None:
        assert ogrn(value) is False

    def test_wrong_length(self) -> None:
        assert ogrn("12345") is False
        assert ogrn("12345678901234") is False  # 14 digits


class TestOgrnip:
    @pytest.mark.parametrize("value", VALID_OGRNIP)
    def test_synthetic_validates(self, value: str) -> None:
        assert ogrnip(value) is True

    @pytest.mark.parametrize("value", INVALID_OGRNIP)
    def test_invalid_rejected(self, value: str) -> None:
        assert ogrnip(value) is False

    def test_wrong_length(self) -> None:
        assert ogrnip("1234567890") is False


# ---------- Luhn -----------------------------------------------------


class TestLuhn:
    @pytest.mark.parametrize("value", VALID_LUHN)
    def test_known_test_pans(self, value: str) -> None:
        assert luhn(value) is True

    @pytest.mark.parametrize("value", INVALID_LUHN)
    def test_invalid_rejected(self, value: str) -> None:
        assert luhn(value) is False

    def test_length_bounds(self) -> None:
        # Less than 13 or more than 19 → reject
        assert luhn("12345678901") is False  # 11 digits
        assert luhn("1" * 20) is False
