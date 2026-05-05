# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Recognizer для российских телефонных номеров.

Формат: ``+7`` или ``8`` + 10 цифр, с произвольными разделителями
(пробел, дефис, скобки, точка). Жёстко 11 цифр после нормализации.

English: Russian phone-number recognizer. ``+7`` or ``8`` followed by 10
digits, with arbitrary separators (space, dash, parens, dot). Validates
to exactly 11 digits after stripping non-digits.
"""

from __future__ import annotations

import re
from typing import ClassVar

from presidio_analyzer import Pattern, PatternRecognizer

# Greedy-but-bounded: at most 3 separator chars between groups so we don't
# bridge across paragraph breaks. Total digit count is enforced in
# ``validate_result``.
_PHONE_REGEX = (
    r"(?:\+7|\b8)[\s\-().]{0,3}\d{3}[\s\-().]{0,3}\d{3}"
    r"[\s\-().]{0,3}\d{2}[\s\-().]{0,3}\d{2}\b"
)

_CONTEXT = [
    "тел",
    "телефон",
    "моб",
    "сотов",
    "phone",
    "mobile",
]

_DIGITS_RE = re.compile(r"\D")


class PhoneRfRecognizer(PatternRecognizer):
    """Russian +7 / 8 phone-number recognizer."""

    PATTERNS: ClassVar[list[Pattern]] = [
        Pattern(name="RU phone (+7 / 8)", regex=_PHONE_REGEX, score=0.6),
    ]

    CONTEXT: ClassVar[list[str]] = _CONTEXT

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "ru",
        supported_entity: str = "PHONE_RF",
    ) -> None:
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> bool:
        """Exactly 11 digits, starting with 7 or 8, after stripping separators."""
        digits = _DIGITS_RE.sub("", pattern_text)
        return len(digits) == 11 and digits.startswith(("7", "8"))
