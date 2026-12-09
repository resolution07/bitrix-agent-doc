---
title: "Стандартные форматы ответов"
description: "AjaxJson и Json, Component, файлы BFile и ResizedImage, Zip-архивы, Redirect и Converter для преобразования структур данных в JSON-ответе."
ai_summary: "AjaxJson задает структуру status/data/errors для контроллеров, Json отдает чистый JSON. Component возвращает html и assets, BFile и ResizedImage — файлы и картинки, Zip/Archive — архив. Converter переводит ключи в camelCase или snake_case битовыми масками."
tags: [bitrix, d7, response, json, files, converter]
---

# Стандартные форматы ответов

## Описание

`AjaxJson` — методы для JSON-ответов. Все ответы от контроллеров `\Bitrix\Main\Engine\Controller` имеют структуру, понятную для JS API `BX.ajax.runAction` и `BX.ajax.runComponentAction`: `status`, `data`, `errors`.

`Json` формирует JSON-ответ: преобразует данные в JSON, конвертирует в UTF-8 и устанавливает заголовок `application/json; charset=UTF-8`. Используйте его, когда нужен ответ без полей `status` и `errors`.

`Component` работает с компонентами. Для загрузки компонента через AJAX он формирует ответ с полями `html`, `assets` (`css`, `js`, `string`) и `additionalParams`.

Для файлов и изображений есть `BFile` (скачивание из таблицы `b_file`), `ResizedImage` (уменьшение изображений) и `Zip/Archive` с `Zip/ArchiveEntry`. Для NGINX можно использовать расширение mod_zip для создания архивов без нагрузки на PHP.

`Redirect` автоматически выполняет проверки безопасности и делает редирект с 301 или 302 статусом.

`Converter` конвертирует строки и массивы, используя битовые маски: `TO_SNAKE`, `TO_SNAKE_DIGIT`, `TO_CAMEL`, `TO_UPPER`, `TO_LOWER`, `LC_FIRST`, `UC_FIRST`, `KEYS`, `VALUES`, `RECURSIVE`. Предустановленный формат `Converter::OUTPUT_JSON_FORMAT` использует `TO_CAMEL`, `KEYS` и `RECURSIVE`.

## Границы

- Покрывает: `AjaxJson`, `Json`, `Component`, `BFile`, `ResizedImage`, `Zip/Archive`, `Redirect`, `Converter` с битовыми масками.
- Не покрывает: рендеринг HTML из контроллера и общую настройку `HttpResponse`.
- Смежное — `@docs/framework/controllers/responses.md`, `@docs/framework/request-response/response.md`.

## Как выбрать

- Нужен ответ без полей `status` и `errors` — `Json`.
- Нужен HTML компонента по AJAX — `Component` с `html` и `assets`.
- Нужны ключи в camelCase — `Converter(Converter::OUTPUT_JSON_FORMAT)`.
- Нужен архив без нагрузки на PHP — `Zip/Archive`, для NGINX с mod_zip.

## Параметры

- `AjaxJson` — `status`, `data`, `errors`.
- `Json($data)` — чистый JSON с UTF-8.
- `Component($name, $template, $params)` — ответ с HTML компонента.
- `BFile`, `ResizedImage`, `Zip\Archive`, `Zip\ArchiveEntry` — файлы.
- `Redirect($url)`, `setStatus('301 Moved Permanently')` — редирект.
- `Converter::__construct($format)`, `process($data)`, `toJson()`.

## Пример

```php
new \Bitrix\Main\Engine\Response\Json([
    'id' => 2208,
    'type' => 'license',
]);
/**
 Content-Type: application/json; charset=UTF-8
{"id": 2208, "type": "license"}
**/
```

```php
use Bitrix\Main\Engine\Response\Converter;

// Подготовка массива для JSON-ответа
$converter = new Converter(Converter::OUTPUT_JSON_FORMAT);
$result = $converter->process([
    'CATEGORIES' => [
        ['ID' => 1, 'NAME' => 'Foods'],
        ['ID' => 12, 'NAME' => 'Auto'],
    ]
]);
```

## Антипаттерны

### ❌ Ручная сборка JSON строкой
**Почему плохо:** легко получить неэкранированные кавычки, неверную кодировку и отсутствие заголовка `Content-Type`.
**Как надо:** использовать `Response\Json` или `AjaxJson`.

### ❌ `Redirect` без проверки адреса
**Почему плохо:** открытый редирект позволяет увести пользователя на внешний сайт через параметр URL.
**Как надо:** передавать только внутренние пути и проверять значение до создания `Redirect`.

## Чек-лист

- [ ] JSON не собирается строкой вручную?
- [ ] `Redirect` получает только проверенный внутренний путь?
- [ ] Для файлов из `b_file` используется `BFile`?
- [ ] `Converter` применяется с нужной битовой маской?
- [ ] Ответ контроллера сохраняет структуру `status`, `data`, `errors`?

## Связанные разделы

- @docs/framework/controllers/responses.md — ответы контроллера.
- @docs/framework/request-response/response.md — настройка ответа.
- @docs/framework/controllers/rendering.md — HTML-ответы.
