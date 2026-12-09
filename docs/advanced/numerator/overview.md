---
title: "Нумератор: назначение и генераторы"
description: "Нумератор Bitrix генерирует уникальные номера по шаблону: базовые и дополнительные генераторы, служебные слова и настройки."
ai_summary: "Нумератор создает уникальные номера по шаблону со служебными словами {NUMBER}, {YEAR}, {RANDOM}, {PREFIX}. Генераторы подставляют значения вместо слов, набор слов зависит от типа нумератора. Уникальность сохраняется даже при одновременных запросах."
tags: [bitrix, numerator, numbering, d7, generators]
---

# Нумератор: назначение и генераторы

## Описание

Нумератор генерирует уникальные номера по заданному шаблону. В шаблоне используются служебные слова: `{NUMBER}`, `{YEAR}`, `{RANDOM}` и другие. Нумератор обеспечивает уникальность порядковых номеров даже при одновременных запросах.

Нумератор состоит из генераторов — классов, которые подставляют значения вместо служебных слов. Каждый генератор работает только с определенными типами нумераторов. Список доступных слов зависит от типа и получается методом `getTemplateWordsForType`.

## Границы

- Покрывает: назначение нумератора, служебные слова шаблона, базовые и дополнительные генераторы, `getTemplateWordsForType()` и `getSettingsFields()`.
- Не покрывает: создание и сохранение нумератора, собственные генераторы.
- Смежное — `@docs/advanced/numerator/create-and-manage.md`; свой генератор — `@docs/advanced/numerator/custom-generator.md`.

## Параметры

Для всех типов нумераторов доступно четыре базовых генератора.

| Генератор | Служебные слова |
|---|---|
| `RandomNumberGenerator` | `{RANDOM}` — случайная строка из заглавных латинских букв и цифр |
| `DateNumberGenerator` | `{DAY}` — день месяца с ведущим нулем (`01`, `23`); `{MONTH}` — месяц с ведущим нулем (`03`, `11`); `{YEAR}` — текущий год |
| `SequentNumberGenerator` | `{NUMBER}` — уникальный последовательный номер |
| `PrefixNumberGenerator` | `{PREFIX}` — фиксированный текст из настроек |

Дополнительные генераторы зависят от типа:

| Тип нумератора | Служебные слова |
|---|---|
| `DOCUMENT` | `{CLIENT_ID}` — идентификатор клиента; `{SELF_ID}` — идентификатор объекта с данными; `{SELF_COMPANY_ID}` — идентификатор компании |
| `CRM_QUOTE` | `{QUOTE_ID}` — номер предложения; `{USER_ID_QUOTES_COUNT}` — идентификатор пользователя и число его предложений |
| `CRM_INVOICE` | `{INVOICE_ID}` — номер счета; `{USER_ID_INVOICES_COUNT}` — идентификатор пользователя и число его счетов |
| `ORDER` | `{USER_ID_ORDERS_COUNT}` — идентификатор пользователя и число его заказов; `{ORDER_ID}` — номер заказа |

Пример преобразования:

```
Шаблон:      {PREFIX}__{YEAR}/{NUMBER}--{RANDOM}
               ↓          ↓       ↓         ↓
Генераторы:  Prefix     Date   Sequent   Random
               ↓          ↓       ↓         ↓
Значения:    'DOC'     '2025'   '007'   'A3F9K2'

Готовый номер:  DOC__2025/007--A3F9K2
```

## Пример

Список слов для типа:

```php
use Bitrix\Main\Numerator\Numerator;

$templateWords = Numerator::getTemplateWordsForType('DOCUMENT');
// Или 'ALL', чтобы получить слова для всех типов
```

Результат с базовым набором:

```php
[
    'Bitrix_Main_Numerator_Generator_SequentNumberGenerator' => [
        '{NUMBER}',
    ],
    'Bitrix_Main_Numerator_Generator_DateNumberGenerator' => [
        '{DAY}',
        '{MONTH}',
        '{YEAR}',
    ],
    'Bitrix_Main_Numerator_Generator_RandomNumberGenerator' => [
        '{RANDOM}',
    ],
    'Bitrix_Main_Numerator_Generator_PrefixNumberGenerator' => [
        '{PREFIX}',
    ],
];
```

Настройки нумератора для интерфейса:

```php
use Bitrix\Main\Numerator\Numerator;

$settings = Numerator::getSettingsFields('DOCUMENT');
```

Метод возвращает два массива: `settingsFields` описывает интерфейс настроек (типы полей, заголовки, значения по умолчанию), а `settingsWords` связывает служебные слова с названиями в интерфейсе.

## Чек-лист

- [ ] Шаблон собран из служебных слов, допустимых для типа нумератора?
- [ ] Список слов для типа получен через `Numerator::getTemplateWordsForType()`?
- [ ] Слова дополнительных генераторов соответствуют типу (`DOCUMENT`, `ORDER`, `CRM_INVOICE`)?
- [ ] Настройки интерфейса берутся из `Numerator::getSettingsFields()`?
- [ ] `{NUMBER}` используется, когда нужен уникальный последовательный номер?

## Связанные разделы

- @docs/advanced/numerator/create-and-manage.md — создание, сохранение и получение номеров.
- @docs/advanced/numerator/custom-generator.md — собственный генератор.
- @docs/advanced/numerator/hash-and-context.md — хеш и динамический контекст.
