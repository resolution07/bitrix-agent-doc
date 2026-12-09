---
title: "Плейсхолдеры DOCX и получение полей шаблона"
description: "Синтаксис плейсхолдеров, загрузка шаблона по ID, выбор основного провайдера и проверка соответствия полей шаблона."
ai_summary: "Плейсхолдер записывается в фигурных скобках, точка разделяет уровни провайдеров. Template::loadById возвращает шаблон, getPlaceholders — коды из тела, getFields — описания полей. Неизвестный плейсхолдер заменяется пустой строкой."
tags: [bitrix, documentgenerator, placeholders, template, docx, fields]
---

# Плейсхолдеры DOCX и получение полей шаблона

## Описание

Добавьте текстовые плейсхолдеры в DOCX самостоятельно и заключите каждый код
в фигурные скобки. Код может содержать латинские буквы, цифры, точки, символы
`_` и `-`.

```text
{DOCUMENT.DOCUMENT_NUMBER}
{DOCUMENT.DOCUMENT_CREATE_TIME}
{SOURCE.CLIENT.NAME}
```

Точка разделяет уровни провайдеров. Например, путь `SOURCE.CLIENT.NAME`
последовательно обращается к полю `CLIENT` основного провайдера и полю `NAME`
вложенного провайдера.

Word может сохранить один плейсхолдер несколькими фрагментами внутри DOCX.
При загрузке шаблона модуль объединяет такие фрагменты. Если поле не
определяется, заново введите весь плейсхолдер одним стилем и повторно загрузите
файл.

Во время обработки модуль заменяет неизвестный плейсхолдер пустой строкой.
До генерации проверьте, что для каждого кода из `$body->getPlaceholders()` есть
ключ с таким же именем в `$template->getFields()`. Отсутствующий ключ указывает
на опечатку в плейсхолдере или на недоступное поле провайдера.

Если поля зависят от основного провайдера, передайте его класс в
`setSourceType()` до первого вызова `getFields()`. Объект шаблона кеширует
рассчитанный список полей в памяти.

## Границы

- Покрывает: синтаксис плейсхолдеров в DOCX, `Template::loadById()`, `setSourceType()`, `getPlaceholders()`, `getFields()` и сверку полей.
- Не покрывает: модификаторы и типы значений.
- Модификаторы — `@docs/modules/documentgenerator/templates/modifiers.md`; свойства шаблона — `@docs/modules/documentgenerator/templates/template-model.md`.

## Параметры

- `Template::loadById(int $id)` — шаблон или `null`.
- `Template::setSourceType($class)` — основной провайдер.
- `Template::getSourceType()` — класс или `null`, если провайдер не зарегистрирован.
- `Template::getBody()` — объект тела шаблона.
- `Body::getPlaceholders()` — коды плейсхолдеров из тела.
- `Template::getFields()` — описания полей, включая `SOURCE` и `DOCUMENT`.

## Пример

```php
use Bitrix\DocumentGenerator\DataProvider;
use Bitrix\DocumentGenerator\Template;
use Bitrix\Main\Loader;

if (!Loader::includeModule('documentgenerator'))
{
    throw new \RuntimeException('Модуль documentgenerator не установлен');
}

$templateId = 17;
/** @var class-string<DataProvider> $providerClass */
$providerClass = Acme\Documents\OrderDataProvider::class;

$template = Template::loadById($templateId);
if ($template === null)
{
    throw new \RuntimeException('Шаблон не найден');
}

$template->setSourceType($providerClass);
if ($template->getSourceType() === null)
{
    throw new \RuntimeException('Класс провайдера недоступен для шаблона');
}

$body = $template->getBody();
if ($body === null)
{
    throw new \RuntimeException('Не удалось получить тело шаблона');
}

$placeholders = $body->getPlaceholders();
$fields = $template->getFields();
```

## Антипаттерны

### ❌ Генерация без сверки `getPlaceholders()` и `getFields()`
**Почему плохо:** неизвестный плейсхолдер молча заменяется пустой строкой, и документ выглядит успешным, но без данных.
**Как надо:** сверять коды до генерации и исправлять опечатки или описания полей.

### ❌ Вызов `getFields()` до `setSourceType()`
**Почему плохо:** список полей рассчитывается для другого провайдера и кешируется в объекте шаблона.
**Как надо:** сначала задать основной провайдер, затем получать поля.

## Чек-лист

- [ ] Коды из `getPlaceholders()` сверены с ключами `getFields()` до генерации?
- [ ] `setSourceType()` вызван до первого `getFields()`?
- [ ] Плейсхолдер, потерянный Word, набран заново одним стилем?
- [ ] Код плейсхолдера содержит только латиницу, цифры, точки, `_` и `-`?
- [ ] Для отсутствующего поля исправлена опечатка или описание провайдера, а не оставлена пустая строка?

## Связанные разделы

- @docs/modules/documentgenerator/templates/template-model.md — свойства шаблона.
- @docs/modules/documentgenerator/templates/modifiers.md — модификаторы плейсхолдеров.
- @docs/modules/documentgenerator/data-providers/provider-tree.md — дерево провайдеров.
- @docs/modules/documentgenerator/templates/repeat-blocks.md — повторяемые блоки.
