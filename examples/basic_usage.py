# SPDX-License-Identifier: MIT
"""Минимальный пример использования presidio-ru-recognizers.

Запуск::

    pip install presidio-ru-recognizers
    python -m spacy download en_core_web_sm
    python examples/basic_usage.py
"""

from __future__ import annotations

from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider

from presidio_ru_recognizers import register_all_ru_recognizers


def main() -> None:
    # Stub NLP — пакет полагается только на pattern-recognizer'ы, но
    # AnalyzerEngine требует загруженный spaCy-движок.
    nlp = NlpEngineProvider(
        nlp_configuration={
            "nlp_engine_name": "spacy",
            "models": [
                {"lang_code": "en", "model_name": "en_core_web_sm"},
                {"lang_code": "ru", "model_name": "en_core_web_sm"},
            ],
        }
    ).create_engine()

    registry = RecognizerRegistry(supported_languages=["en", "ru"])
    added = register_all_ru_recognizers(registry)
    print(f"Registered {len(added)} recognizers: {', '.join(added)}\n")

    analyzer = AnalyzerEngine(
        registry=registry,
        nlp_engine=nlp,
        supported_languages=["en", "ru"],
    )

    samples = {
        "Юрлицо": (
            "ООО \"Сбербанк России\", ИНН 7707083893, ОГРН 1027700132195. "
            "Контактный телефон: +7 (495) 500-55-50. "
            "Расчётный счёт 40702810900000012345."
        ),
        "Физлицо": (
            "Иванов И.И., паспорт 4505 678901, СНИЛС 112-233-445 95, "
            "ИНН 770708389324, моб +79161234567."
        ),
        "Mixed RU+EN": (
            "Russian INN 7736207543 (Yandex) and a US phone +1 555 123 4567 "
            "in the same line."
        ),
    }

    for label, text in samples.items():
        print(f"=== {label} ===")
        print(text)
        results = analyzer.analyze(text=text, language="ru")
        for r in sorted(results, key=lambda x: x.start):
            surface = text[r.start : r.end]
            print(f"  [{r.start:3d}:{r.end:3d}] {r.entity_type:18s} "
                  f"score={r.score:.2f}  {surface!r}")
        print()


if __name__ == "__main__":
    main()
