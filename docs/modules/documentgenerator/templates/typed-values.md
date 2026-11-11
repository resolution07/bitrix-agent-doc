---
title: "Типы значений: дата, имя, телефон, адрес и деньги"
description: "Классы Value для DATE, NAME, PHONE, адреса и денег CRM: параметры формата, падежи имени, формы телефона и валюта."
ai_summary: "DATE использует Value\\DateTime и параметр format. NAME принимает массив частей имени, format и case. PHONE разбирает номер через Parser и поддерживает E.164, International, National. Адрес и деньги CRM имеют собственные модификаторы Format, Separator, CurId, WZ, NS, W."
tags: [bitrix, documentgenerator, value, date, name, phone, money]
---

# Типы значений: дата, имя, телефон, адрес и деньги

## Описание

Тип поля определяет класс `Value`, который готовит значение к вставке в тело.
Провайдер возвращает предметные данные, а форматирование выполняет класс
значения с учетом шаблона и региональных настроек контекста.

`DATE` использует `Value\DateTime`. По умолчанию класс берет формат даты из
региональных настроек текущего контекста генерации, параметр `format`
переопределяет его для одного плейсхолдера. Класс принимает `Bitrix\Main\Type\Date`,
дату и время или строку, которую может разобрать Framework.

`NAME` использует `Value\Name`. Исходное значение — массив с частями имени:
`TITLE`, `NAME`, `SECOND_NAME`, `LAST_NAME` и при необходимости `GENDER`.
Параметр `case` изменяет падеж русскоязычного имени: `-1` именительный, `0`
родительный, `1` дательный, `2` винительный, `3` творительный, `4` предложный.
Если пол определить нельзя, части имени остаются в исходном падеже.

`PHONE` использует `Value\PhoneNumber` и разбирает строку через
`Bitrix\Main\PhoneNumber\Parser`. Значение `format` — `E.164`, `International`
или `National`; по умолчанию `International`.

## Параметры

- `format` — формат даты или порядок частей имени с подстановками `#NAME#`, `#LAST_NAME#`, `#SECOND_NAME#`, `#NAME_SHORT#`.
- `case` — падеж имени от `-1` до `4`.
- `GENDER` — `F` или `M` для определения падежа.
- `Format`, `Separator`, `ShowType` — модификаторы адреса CRM.
- `CurId`, `WZ`, `NS`, `W` — модификаторы денег CRM.

## Пример

```text
{DOCUMENT.DOCUMENT_CREATE_TIME~format=DD.MM.YYYY}
{SOURCE.CONTACT.NAME~format=#LAST_NAME# #NAME_SHORT# #SECOND_NAME_SHORT#,case=1}
{SOURCE.CLIENT.ADDRESS~Format=4,Separator=2,ShowType=Y}
{SOURCE.OPPORTUNITY~CurId=RUB,W=Y}
```

## Антипаттерны

### ❌ Форматирование даты в провайдере
**Почему плохо:** формат зависит от региона шаблона. Строка, подготовленная в провайдере, не изменится при смене `REGION`.
**Как надо:** возвращать `Date` или исходную строку и задавать тип `DATE`.

### ❌ Передача в `NAME` простой строки
**Почему плохо:** класс ожидает массив частей имени, иначе падеж и формат не применяются.
**Как надо:** передавать массив с `NAME`, `LAST_NAME`, `SECOND_NAME` и `GENDER`.

## Связанные разделы

- @docs/modules/documentgenerator/templates/modifiers.md — синтаксис модификаторов.
- @docs/modules/documentgenerator/templates/template-model.md — регион шаблона.
- @docs/modules/documentgenerator/data-providers/describing-fields.md — ключ `TYPE`.
- @docs/modules/documentgenerator/templates/empty-required.md — пустые значения.
