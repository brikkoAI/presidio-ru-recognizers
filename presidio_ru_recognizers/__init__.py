# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Brikko (https://brikko.ru) and contributors.
"""Russian PII recognizers for Microsoft Presidio.

Распознаватели российских персональных данных для Microsoft Presidio:
ИНН, СНИЛС, ОГРН, ОГРНИП, паспорт РФ, телефон РФ, расчётный счёт РФ.

Quick start::

    from presidio_analyzer import AnalyzerEngine
    from presidio_ru_recognizers import register_all_ru_recognizers

    analyzer = AnalyzerEngine(supported_languages=["ru", "en"])
    register_all_ru_recognizers(analyzer.registry)

    results = analyzer.analyze(
        text="ИНН 7707083893, паспорт 4505 678901, тел +7 (495) 123-45-67",
        language="ru",
    )

Sponsored by Brikko (https://brikko.ru) — единое легальное API ко всем
LLM для российского бизнеса.
"""

from __future__ import annotations

import contextlib

from presidio_analyzer import EntityRecognizer, RecognizerRegistry

from .bank_account_rf import BankAccountRfRecognizer
from .checksums import inn10, inn12, luhn, ogrn, ogrnip, snils
from .inn import InnRecognizer
from .ogrn import OgrnRecognizer
from .ogrnip import OgrnipRecognizer
from .passport_rf import PassportRfRecognizer
from .phone_rf import PhoneRfRecognizer
from .snils import SnilsRecognizer

__version__ = "0.1.0"

# Order matters when there is span overlap: longer / higher-precision patterns
# first. Presidio's analyzer doesn't dedupe across recognizers automatically,
# but registering in this order keeps the "first match wins" downstream
# pipelines (e.g. Brikko Gateway's masker) deterministic.
_RECOGNIZER_CLASSES: tuple[type[EntityRecognizer], ...] = (
    BankAccountRfRecognizer,
    OgrnipRecognizer,
    OgrnRecognizer,
    InnRecognizer,
    SnilsRecognizer,
    PhoneRfRecognizer,
    PassportRfRecognizer,
)


def get_all_ru_recognizers() -> list[EntityRecognizer]:
    """Return a fresh list of every Russian recognizer this package ships.

    Useful if you want to inspect or filter before registering — for
    example, drop ``BankAccountRfRecognizer`` if your domain doesn't have
    bank accounts and you don't want false positives on 20-digit IDs.
    """
    # Each subclass has a no-arg default constructor; mypy can't see this
    # through Presidio's stubless ``EntityRecognizer.__init__`` signature.
    return [cls() for cls in _RECOGNIZER_CLASSES]  # type: ignore[call-arg]


def register_all_ru_recognizers(
    registry: RecognizerRegistry,
    *,
    overwrite: bool = False,
) -> list[str]:
    """Register every Russian recognizer in ``registry``.

    Args:
        registry: Presidio ``RecognizerRegistry`` (typically
            ``AnalyzerEngine().registry``).
        overwrite: If ``True``, remove any existing recognizer with the
            same name before adding. Default ``False`` — duplicates raise
            no error in current Presidio, but they double the work.

    Returns:
        List of recognizer names that were added, in registration order.
    """
    added: list[str] = []
    for recognizer in get_all_ru_recognizers():
        if overwrite:
            # ``remove_recognizer`` is a no-op on current Presidio if the
            # name is unknown; older versions raised — suppress either way.
            with contextlib.suppress(Exception):
                registry.remove_recognizer(recognizer.name)  # type: ignore[has-type]
        registry.add_recognizer(recognizer)
        added.append(recognizer.name)  # type: ignore[has-type]
    return added


__all__ = [
    "BankAccountRfRecognizer",
    "InnRecognizer",
    "OgrnRecognizer",
    "OgrnipRecognizer",
    "PassportRfRecognizer",
    "PhoneRfRecognizer",
    "SnilsRecognizer",
    "__version__",
    "get_all_ru_recognizers",
    "inn10",
    "inn12",
    "luhn",
    "ogrn",
    "ogrnip",
    "register_all_ru_recognizers",
    "snils",
]
