# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Recognizer для паспорта РФ.

Серия (4 цифры) + номер (6 цифр). Допустимые разделители: пробел, дефис,
без разделителя. Контрольной суммы у паспорта РФ нет — точность
определения опирается на регулярное выражение и контекстные слова
("паспорт", "серия", "номер").

English: Russian internal-passport recognizer. Series (4 digits) + number
(6 digits) with optional space/dash separator. No checksum exists in the
passport spec, so we rely on the strict 4+6 layout and Russian context
words to keep precision up.
"""

from __future__ import annotations

from typing import ClassVar

from presidio_analyzer import Pattern, PatternRecognizer

# Strict 4-then-6 with optional single separator. Word boundaries on both
# sides to avoid swallowing fragments of longer digit runs.
_PASSPORT_REGEX = r"\b\d{4}[\s\-]?\d{6}\b"

_CONTEXT = [
    "паспорт",
    "серия",
    "выдан",
    "passport",
]


class PassportRfRecognizer(PatternRecognizer):
    """Russian internal passport (4 digits series + 6 digits number) recognizer.

    Без КС → score у регекспа сознательно низкий (0.4). С контекстным
    словом "паспорт"/"серия" Presidio автоматически бустит уверенность
    через ``ContextAwareEnhancer`` (если он подключён в pipeline).
    """

    PATTERNS: ClassVar[list[Pattern]] = [
        Pattern(name="RU passport (4+6)", regex=_PASSPORT_REGEX, score=0.4),
    ]

    CONTEXT: ClassVar[list[str]] = _CONTEXT

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "ru",
        supported_entity: str = "PASSPORT_RF",
    ) -> None:
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )
