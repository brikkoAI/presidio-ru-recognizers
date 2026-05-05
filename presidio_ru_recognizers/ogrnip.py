# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Recognizer для ОГРНИП — ОГРН индивидуального предпринимателя (15 цифр).

English: recognizer for OGRNIP, the 15-digit primary state registration
number of a Russian sole proprietor (ИП).
"""

from __future__ import annotations

from typing import ClassVar

from presidio_analyzer import Pattern, PatternRecognizer

from .checksums import ogrnip

_OGRNIP_REGEX = r"(?<!\d)\d{15}(?!\d)"

_CONTEXT = [
    "огрнип",
    "ип",
    "предприниматель",
    "ogrnip",
]


class OgrnipRecognizer(PatternRecognizer):
    """Russian OGRNIP (sole proprietor primary state registration number) recognizer."""

    PATTERNS: ClassVar[list[Pattern]] = [
        Pattern(name="OGRNIP (15 digits)", regex=_OGRNIP_REGEX, score=0.4),
    ]

    CONTEXT: ClassVar[list[str]] = _CONTEXT

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "ru",
        supported_entity: str = "OGRNIP",
    ) -> None:
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> bool:
        return ogrnip(pattern_text)
