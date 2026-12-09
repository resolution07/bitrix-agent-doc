---
title: "Модель шаблона Template: свойства и настройки"
description: "Свойства шаблона documentgenerator: NAME, CODE, FILE_ID, BODY_TYPE, REGION, WITH_STAMPS, PRODUCTS_TABLE_VARIANT и выбор провайдера."
ai_summary: "Template хранит название, код, регион, идентификатор модуля и файла, класс тела и настройки полей. BODY_TYPE по умолчанию Body\\Docx. REGION задает форматы, WITH_STAMPS управляет печатями, PRODUCTS_TABLE_VARIANT — составом таблицы товаров."
tags: [bitrix, documentgenerator, template, body, region, stamps]
---

# Модель шаблона Template: свойства и настройки

## Описание

Объект `Bitrix\DocumentGenerator\Template` хранит название, код, регион,
идентификаторы модуля и исходного файла, класс тела и настройки полей. Исходный
файл хранится отдельно от остальных данных шаблона.

Класс `Body` разбирает содержимое конкретного формата. Класс `Body\Docx`
обрабатывает основной документ, колонтитулы и другие части DOCX, извлекает
плейсхолдеры, заменяет значения и изображения.

Шаблон выбирает описание каждого плейсхолдера по приоритету: настройка для
конкретного шаблона, настройка для основного провайдера шаблона, общая настройка
без шаблона и провайдера, описание поля от `DataProviderManager`.

## Границы

- Покрывает: свойства `Template` — `NAME`, `CODE`, `FILE_ID`, `BODY_TYPE`, `REGION`, `WITH_STAMPS`, `PRODUCTS_TABLE_VARIANT` — и приоритет описания полей.
- Не покрывает: синтаксис плейсхолдеров и реализацию форматов тел.
- Плейсхолдеры — `@docs/modules/documentgenerator/templates/placeholders.md`; форматы — `@docs/modules/documentgenerator/files/formats.md`.

## Параметры

Обязательные свойства обозначены `*`.

- `ID` — идентификатор шаблона, `int`.
- `NAME`* — название длиной от 1 до 100 символов.
- `CODE` — символьный код шаблона.
- `MODULE_ID`* — идентификатор модуля, зарегистрировавшего шаблон.
- `FILE_ID`* — идентификатор исходного файла в хранилище модуля.
- `BODY_TYPE`* — класс тела. Если значение отсутствует или не наследует `Body`, используется `Body\Docx`.
- `REGION` — регион для выбора языка и региональных настроек форматирования.
- `WITH_STAMPS` — `Y` включает подписи и печати, `N` не добавляет их. По умолчанию `N`.
- `PRODUCTS_TABLE_VARIANT` — вариант табличной части: все позиции, только товары или только услуги. По умолчанию пустая строка.

## Пример

```php
use Bitrix\DocumentGenerator\Template;

$template = Template::loadById($templateId);

if ($template === null)
{
    throw new \RuntimeException('Шаблон не найден');
}

$body = $template->getBody();
$placeholders = $body->getPlaceholders();
$fields = $template->getFields();
```

`$placeholders` содержит коды, найденные в теле DOCX, а `$fields` — описания
доступных полей основного и служебного провайдеров, включая `DOCUMENT` и `SOURCE`.

## Антипаттерны

### ❌ Сохранение настроек полей через `Model\FieldTable`
**Почему плохо:** этот ORM-класс обслуживает внутреннее хранение. Прямая запись обходит нормализацию и кеш шаблона.
**Как надо:** описывать поля в провайдере или настраивать шаблон через штатный интерфейс.

### ❌ Добавление связи провайдера через `Model\TemplateProviderTable`
**Почему плохо:** связь хранится в настройках шаблона и должна согласовываться с областью применения.
**Как надо:** настраивать область применения через интерфейс модуля.

## Чек-лист

- [ ] Заполнены обязательные свойства `NAME`, `MODULE_ID`, `FILE_ID` и `BODY_TYPE`?
- [ ] `BODY_TYPE` содержит класс, наследующий `Body`, или оставлен пустым для `Body\Docx`?
- [ ] `REGION` задан, если форматы зависят от региональных настроек?
- [ ] `WITH_STAMPS` соответствует требованию к печатям и подписям в документе?
- [ ] Настройки полей задаются через провайдер или штатный интерфейс, а не `Model\FieldTable`?

## Связанные разделы

- @docs/modules/documentgenerator/templates/placeholders.md — плейсхолдеры и поля.
- @docs/modules/documentgenerator/files/formats.md — форматы тел документов.
- @docs/modules/documentgenerator/data-providers/provider-tree.md — провайдеры данных.
- @docs/modules/documentgenerator/permissions/template-access.md — доступ к шаблону.
