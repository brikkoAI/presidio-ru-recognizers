# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Recognizer для расчётного счёта юрлица в банке РФ (20 цифр).

Полная структурная валидация требует БИК-зависимой контрольной суммы и
справочника ЦБ РФ. Здесь — только regex 20 подряд цифр с word-boundary;
score низкий, чтобы false-positive на длинных ID-шниках не доминировали.
Подключайте в паре с context-словами ("счёт", "р/с", "расчётный").

English: Russian bank account recognizer. The full BIC-dependent
checksum requires the Central Bank of Russia BIC catalogue and is out of
scope for this package — we ship a regex-only recognizer with a low base
score, expected to be augmented by ``ContextAwareEnhancer``.
"""

from __future__ import annotations

from typing import ClassVar

from presidio_analyzer import Pattern, PatternRecognizer

_BANK_ACCOUNT_REGEX = r"(?<!\d)\d{20}(?!\d)"

_CONTEXT = [
    "счёт",
    "счет",
    "р/с",
    "расчётн",
    "расчетн",
    "корреспондентск",
    "к/с",
    "account",
]


class BankAccountRfRecognizer(PatternRecognizer):
    """Russian 20-digit bank-account-number recognizer (regex-only, no checksum)."""

    PATTERNS: ClassVar[list[Pattern]] = [
        Pattern(name="RU bank account (20 digits)", regex=_BANK_ACCOUNT_REGEX, score=0.3),
    ]

    CONTEXT: ClassVar[list[str]] = _CONTEXT

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "ru",
        supported_entity: str = "BANK_ACCOUNT_RF",
    ) -> None:
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )
