# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Recognizer для СНИЛС (страхового свидетельства Пенсионного фонда РФ).

Канонический формат: ``XXX-XXX-XXX YY`` (11 цифр с двумя дефисами и
пробелом перед контрольной парой). В реальных документах встречается и
без разделителей — поддерживаем оба варианта.

English: SNILS (Russian Pension Fund insurance number) recognizer.
Canonical form ``XXX-XXX-XXX YY``; we also accept the bare 11-digit form
because real source data often arrives without formatting.
"""

from __future__ import annotations

from typing import ClassVar

from presidio_analyzer import Pattern, PatternRecognizer

from .checksums import snils

# Two patterns — formatted dominant variant first, then bare digits as fallback.
# The formatted one alone matches ~all human-typed СНИЛС; bare digits catch
# OCR / DB exports.
_SNILS_FORMATTED = r"\b\d{3}-\d{3}-\d{3}\s\d{2}\b"
_SNILS_BARE = r"(?<!\d)\d{11}(?!\d)"

_CONTEXT = [
    "снилс",
    "пенсионн",
    "страхов",
    "spi",
    "snils",
]


class SnilsRecognizer(PatternRecognizer):
    """Russian Pension Fund insurance number (СНИЛС) recognizer."""

    PATTERNS: ClassVar[list[Pattern]] = [
        Pattern(name="SNILS formatted", regex=_SNILS_FORMATTED, score=0.5),
        # Bare 11 digits is a much weaker prior — could collide with phone-like
        # numbers without prefix. We rely entirely on checksum.
        Pattern(name="SNILS bare", regex=_SNILS_BARE, score=0.1),
    ]

    CONTEXT: ClassVar[list[str]] = _CONTEXT

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "ru",
        supported_entity: str = "SNILS",
    ) -> None:
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> bool:
        return snils(pattern_text)
