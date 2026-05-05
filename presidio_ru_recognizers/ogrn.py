# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Recognizer для ОГРН — основного государственного регистрационного номера юрлица (13 цифр).

English: recognizer for OGRN, the 13-digit primary state registration
number of a Russian legal entity.
"""

from __future__ import annotations

from typing import ClassVar

from presidio_analyzer import Pattern, PatternRecognizer

from .checksums import ogrn

_OGRN_REGEX = r"(?<!\d)\d{13}(?!\d)"

_CONTEXT = [
    "огрн",
    "регистрационн",
    "юрлиц",
    "юридическо",
    "ogrn",
]


class OgrnRecognizer(PatternRecognizer):
    """Russian OGRN (legal entity primary state registration number) recognizer."""

    PATTERNS: ClassVar[list[Pattern]] = [
        Pattern(name="OGRN (13 digits)", regex=_OGRN_REGEX, score=0.4),
    ]

    CONTEXT: ClassVar[list[str]] = _CONTEXT

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "ru",
        supported_entity: str = "OGRN",
    ) -> None:
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> bool:
        return ogrn(pattern_text)
