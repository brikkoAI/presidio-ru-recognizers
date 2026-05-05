# SPDX-License-Identifier: MIT
"""Integration tests against Presidio's ``AnalyzerEngine``.

We construct a real ``AnalyzerEngine``, register every Russian
recognizer, and assert that the entity_type / span / score behaviour
matches what we'd expect for downstream PII masking.
"""

from __future__ import annotations

import pytest
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider

from presidio_ru_recognizers import (
    BankAccountRfRecognizer,
    InnRecognizer,
    OgrnipRecognizer,
    OgrnRecognizer,
    PassportRfRecognizer,
    PhoneRfRecognizer,
    SnilsRecognizer,
    get_all_ru_recognizers,
    register_all_ru_recognizers,
)
from tests.fixtures import (
    SAMPLE_RU_INDIVIDUAL,
    SAMPLE_RU_LEGAL,
    VALID_INN10,
    VALID_INN12,
    VALID_OGRN,
    VALID_OGRNIP,
    VALID_PASSPORT,
    VALID_PHONE,
    VALID_SNILS_FORMATTED,
)

# ---------- analyzer fixture ----------------------------------------


@pytest.fixture(scope="module")
def analyzer() -> AnalyzerEngine:
    """An ``AnalyzerEngine`` with all RU recognizers registered.

    We use a stub NLP engine for English (Presidio requires *some* NLP
    model to instantiate, even if our ru-recognizers don't consume
    its NER output). For pure pattern-based recognizers like ours, the
    stub avoids spaCy model downloads in CI.
    """
    # Configure a minimal NLP engine — we rely solely on pattern matching.
    # The spaCy model is required by Presidio for tokenisation / context
    # enhancement, but our recognizers don't consume its NER output.
    # We map both 'en' and 'ru' to the English small model as a stub
    # because shipping a real RU spaCy model to CI is out of scope for
    # a pattern-only recognizer test suite.
    configuration: dict[str, object] = {
        "nlp_engine_name": "spacy",
        "models": [
            {"lang_code": "en", "model_name": "en_core_web_sm"},
            {"lang_code": "ru", "model_name": "en_core_web_sm"},
        ],
    }
    try:
        nlp_engine = NlpEngineProvider(nlp_configuration=configuration).create_engine()
    except OSError:
        pytest.skip(
            "spaCy en_core_web_sm not installed; install with "
            "`python -m spacy download en_core_web_sm`"
        )

    registry = RecognizerRegistry(supported_languages=["en", "ru"])
    # Don't load default recognizers — keep the test surface small.
    register_all_ru_recognizers(registry)

    return AnalyzerEngine(
        registry=registry,
        nlp_engine=nlp_engine,
        supported_languages=["en", "ru"],
    )


def _entity_types(results: list, text: str) -> list[tuple[str, str]]:
    """Return ``[(entity_type, surface), ...]`` for assertions."""
    return [(r.entity_type, text[r.start : r.end]) for r in results]


# ---------- individual recognizers ----------------------------------


class TestInnRecognizer:
    @pytest.mark.parametrize("inn", VALID_INN10 + VALID_INN12)
    def test_valid_inn_detected(self, analyzer: AnalyzerEngine, inn: str) -> None:
        text = f"ИНН организации: {inn}."
        results = analyzer.analyze(text=text, language="ru", entities=["INN_RU"])
        assert any(
            r.entity_type == "INN_RU" and text[r.start : r.end] == inn
            for r in results
        ), f"INN {inn} not detected in: {results}"

    def test_invalid_inn_rejected(self, analyzer: AnalyzerEngine) -> None:
        # 7707083892 has wrong checksum — must NOT appear in results
        text = "Поддельный ИНН: 7707083892."
        results = analyzer.analyze(text=text, language="ru", entities=["INN_RU"])
        assert not any(
            text[r.start : r.end] == "7707083892" and r.score > 0.5
            for r in results
        )

    def test_score_is_max_after_validation(self, analyzer: AnalyzerEngine) -> None:
        # Real Sberbank ИНН → checksum True → Presidio sets score to MAX (1.0)
        text = "ИНН 7707083893"
        results = analyzer.analyze(text=text, language="ru", entities=["INN_RU"])
        assert any(r.score == 1.0 for r in results)


class TestSnilsRecognizer:
    @pytest.mark.parametrize("value", VALID_SNILS_FORMATTED)
    def test_formatted_snils_detected(
        self, analyzer: AnalyzerEngine, value: str
    ) -> None:
        text = f"СНИЛС: {value}"
        results = analyzer.analyze(text=text, language="ru", entities=["SNILS"])
        assert any(
            r.entity_type == "SNILS" and value in text[r.start : r.end]
            for r in results
        )


class TestOgrnRecognizer:
    @pytest.mark.parametrize("value", VALID_OGRN)
    def test_valid_ogrn(self, analyzer: AnalyzerEngine, value: str) -> None:
        text = f"ОГРН: {value}"
        results = analyzer.analyze(text=text, language="ru", entities=["OGRN"])
        assert any(
            r.entity_type == "OGRN" and text[r.start : r.end] == value
            for r in results
        )


class TestOgrnipRecognizer:
    @pytest.mark.parametrize("value", VALID_OGRNIP)
    def test_valid_ogrnip(self, analyzer: AnalyzerEngine, value: str) -> None:
        text = f"ОГРНИП: {value}"
        results = analyzer.analyze(text=text, language="ru", entities=["OGRNIP"])
        assert any(
            r.entity_type == "OGRNIP" and text[r.start : r.end] == value
            for r in results
        )


class TestPassportRecognizer:
    @pytest.mark.parametrize("value", VALID_PASSPORT)
    def test_passport_detected(
        self, analyzer: AnalyzerEngine, value: str
    ) -> None:
        text = f"Паспорт {value} выдан УФМС"
        results = analyzer.analyze(text=text, language="ru", entities=["PASSPORT_RF"])
        assert any(
            r.entity_type == "PASSPORT_RF" and text[r.start : r.end] == value
            for r in results
        ), f"Passport {value!r} not detected"


class TestPhoneRecognizer:
    @pytest.mark.parametrize("value", VALID_PHONE)
    def test_ru_phone_detected(self, analyzer: AnalyzerEngine, value: str) -> None:
        text = f"Звоните: {value}"
        results = analyzer.analyze(text=text, language="ru", entities=["PHONE_RF"])
        assert any(r.entity_type == "PHONE_RF" for r in results), (
            f"Phone {value!r} not detected"
        )

    def test_us_phone_not_detected(self, analyzer: AnalyzerEngine) -> None:
        text = "Call +1 555 123 4567"
        results = analyzer.analyze(text=text, language="ru", entities=["PHONE_RF"])
        assert all(r.entity_type != "PHONE_RF" for r in results)


class TestBankAccountRecognizer:
    def test_20_digit_account_detected(self, analyzer: AnalyzerEngine) -> None:
        text = "р/с 40702810900000012345 в Сбербанке"
        results = analyzer.analyze(
            text=text, language="ru", entities=["BANK_ACCOUNT_RF"]
        )
        assert any(r.entity_type == "BANK_ACCOUNT_RF" for r in results)


# ---------- end-to-end ----------------------------------------------


class TestEndToEnd:
    def test_legal_paragraph(self, analyzer: AnalyzerEngine) -> None:
        results = analyzer.analyze(text=SAMPLE_RU_LEGAL, language="ru")
        types = {r.entity_type for r in results}
        # At minimum: ИНН, ОГРН, телефон, расчётный счёт.
        assert "INN_RU" in types
        assert "OGRN" in types
        assert "PHONE_RF" in types
        assert "BANK_ACCOUNT_RF" in types

    def test_individual_paragraph(self, analyzer: AnalyzerEngine) -> None:
        results = analyzer.analyze(text=SAMPLE_RU_INDIVIDUAL, language="ru")
        types = {r.entity_type for r in results}
        assert "PASSPORT_RF" in types
        assert "SNILS" in types
        assert "INN_RU" in types
        assert "PHONE_RF" in types


# ---------- helpers --------------------------------------------------


def test_get_all_returns_seven_recognizers() -> None:
    recognizers = get_all_ru_recognizers()
    assert len(recognizers) == 7
    classes = {type(r) for r in recognizers}
    assert classes == {
        BankAccountRfRecognizer,
        OgrnipRecognizer,
        OgrnRecognizer,
        InnRecognizer,
        SnilsRecognizer,
        PhoneRfRecognizer,
        PassportRfRecognizer,
    }


def test_register_returns_added_names() -> None:
    registry = RecognizerRegistry()
    added = register_all_ru_recognizers(registry)
    assert len(added) == 7
    # Every name should be unique
    assert len(set(added)) == 7


def test_overwrite_flag_idempotent() -> None:
    registry = RecognizerRegistry()
    register_all_ru_recognizers(registry)
    # Without overwrite — duplicates accumulate.
    register_all_ru_recognizers(registry, overwrite=True)
    # We don't assert exact registry size (Presidio internals may vary),
    # only that it doesn't crash and returns a sane name list.
    names = register_all_ru_recognizers(registry, overwrite=True)
    assert len(names) == 7
