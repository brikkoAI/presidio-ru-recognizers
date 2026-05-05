# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Recognizer для ИНН (10 цифр для юрлица, 12 цифр для физлица/ИП).

Один recognizer на оба формата: Presidio сам выберет совпавший паттерн
и передаст подстроку в ``validate_result``, который маршрутизирует на
``inn10`` / ``inn12`` по длине.

English: single recognizer covering both 10-digit (legal entity) and
12-digit (individual / sole proprietor) Russian TIN. Both share the same
``INN_RU`` entity type — checksum picks the right validator by length.
"""

from __future__ import annotations

from typing import ClassVar

from presidio_analyzer import Pattern, PatternRecognizer

from .checksums import inn10, inn12

# Word-boundary protected: 10 / 12 consecutive digits not abutted by other digits.
# We don't allow internal separators here — real ИНН is written contiguously.
_INN10_REGEX = r"(?<!\d)\d{10}(?!\d)"
_INN12_REGEX = r"(?<!\d)\d{12}(?!\d)"

_CONTEXT = [
    "инн",
    "налогоплательщик",
    "налоговый",
    "tin",
]


class InnRecognizer(PatternRecognizer):
    """Russian Taxpayer Identification Number (ИНН) recognizer.

    Detects both 10-digit (legal entity) and 12-digit (individual / sole
    proprietor) forms. Score is set to ``MAX_SCORE`` (1.0) by Presidio
    when ``validate_result`` returns ``True``, and to ``MIN_SCORE`` (0.0)
    — dropping the result — when it returns ``False``. Pre-validation
    score is therefore mostly cosmetic; we set it to 0.4 so even unvalidated
    matches (shouldn't happen in practice) sit below the default analyzer
    threshold of 0.35.
    """

    PATTERNS: ClassVar[list[Pattern]] = [
        Pattern(name="INN-10 (legal entity)", regex=_INN10_REGEX, score=0.4),
        Pattern(name="INN-12 (individual/IP)", regex=_INN12_REGEX, score=0.4),
    ]

    CONTEXT: ClassVar[list[str]] = _CONTEXT

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "ru",
        supported_entity: str = "INN_RU",
    ) -> None:
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> bool:
        """Дёргаем ``inn10`` / ``inn12`` по длине строки."""
        digits = "".join(c for c in pattern_text if c.isdigit())
        if len(digits) == 10:
            return inn10(digits)
        if len(digits) == 12:
            return inn12(digits)
        return False
