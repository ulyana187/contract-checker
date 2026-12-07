# Contract Pre-Check

Небольшой rule-based инструмент для предварительной проверки IT-договоров
(Software Development Services Agreement и подобных). Только стандартная
библиотека Python 3.8+, без внешних зависимостей.

**Это НЕ юридическая экспертиза.** Инструмент ищет текстовые паттерны и
очевидные несоответствия между пунктами. Всё, что нельзя надёжно определить
автоматически, помечается как `Requires manual review`.

## Структура

    contract_checker/
    ├── checker.py           # парсинг договора, поиск, модель данных, оркестрация правил
    ├── rules.py             # реестр правил (добавление новых — см. ниже)
    ├── report.py            # генерация Markdown-отчёта
    ├── run_checker.py       # CLI
    ├── sample_contract.txt  # тестовый пример договора
    ├── sample_report.md     # отчёт, сгенерированный по тестовому примеру
    └── tests/
        └── test_checker.py  # unit-тесты (unittest)

## Запуск

    # отчёт в stdout
    python3 run_checker.py sample_contract.txt

    # отчёт в файл
    python3 run_checker.py sample_contract.txt -o report.md

    # тесты
    python3 -m unittest discover -s tests -v

Коды выхода: 0 — High-замечаний нет, 1 — есть High-замечания, 2 — ошибка
(файл не найден, пустой, бинарный и т.п.). Исходный договор никогда не
изменяется.

## Как добавить новое правило

В rules.py:

    @register_rule("CON-0XX")
    def my_new_rule(doc):
        hit = doc.search(r"шаблон регэкспа")
        if not hit:
            return []
        return [finding_from_match(
            doc, hit,
            rule_id="CON-0XX",
            issue_type="Contradiction",
            risk="Medium",
            explanation="Что именно обнаружено и почему это важно.",
        )]

Правило автоматически подхватывается load_rules(). Отдельный сбой одного
правила не ломает общий прогон — он попадает в отчёт как "Checker error".
Для проверки отсутствующих обязательных разделов допишите строку в таблицу
REQUIRED_SECTIONS — правило сгенерируется автоматически.

## Ограничения

- Работает по ключевым словам и регэкспам: формулировки, сильно отличающиеся
  от типовых, могут быть пропущены (false negative) или помечены ошибочно
  (false positive).
- Результат — список замечаний для юриста, а не правовое заключение.
