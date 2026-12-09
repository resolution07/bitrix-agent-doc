---
title: "URL и Uri: разбор, изменение и пересборка"
description: "Bitrix\\Main\\Web\\Uri: чтение частей URL, addParams и deleteParams с preserveDots, toAbsolute, resolveRelativeUri, punycode и isPathTraversal."
ai_summary: "Uri разбирает и пересобирает URL одним объектом: new Uri($url), addParams(), deleteParams(), (string)$uri. Для параметров с точками нужен preserveDots: true. Публичного метода выдачи query массивом у класса нет, поэтому parse_str применяют только как узкое исключение."
tags: [bitrix, d7, uri, url, query-string, redirect]
---

# URL и Uri: разбор, изменение и пересборка

## Описание

`Bitrix\Main\Web\Uri` — объект для работы с URL и URI: разобрать на части, изменить query-параметры, привести к абсолютному виду и собрать обратно строкой.

Ручная связка `parse_url()`, `parse_str()` и конкатенации ломается на мелочах: параметры с точками теряются, host и path склеиваются с двойными слэшами, fragment отваливается. `Uri` дает один предсказуемый путь для всех операций с адресом.

## Границы

- Покрывает: `Bitrix\Main\Web\Uri` — чтение частей URL, `addParams()`, `deleteParams()`, `toAbsolute()`, `resolveRelativeUri()`, punycode и проверку path traversal.
- Не покрывает: объявление HTTP-маршрутов, построение ссылок через `RoutingConfigurator`, работу с телом запроса.
- Маршруты и генерация ссылок — `@docs/framework/routing/url-generation.md`; объект запроса — `@docs/framework/request-response/request.md`; SSRF — `@docs/security/ssrf.md`.

## Как выбрать

- Нужно изменить URL и вернуть его строкой — `new Uri($url)`, затем `addParams()` и `(string)$uri`.
- Нужно прочитать только host, path, query или fragment — тоже `Uri`, без ручного разбора.
- Нужен массив query-параметров для доменной логики — взять query через `Uri`, затем локально `parse_str()`.
- Вход — строка вида `foo=1&bar=2` без остальных частей URL — `Uri` не обязателен.
- Валидируется пользовательский путь на `../` — `isPathTraversal()`, а не собственное регулярное выражение.

## Параметры

- `new Uri($url)` — разбор адреса; части читаются методами `getHost()`, `getPath()`, `getQuery()`, `getFragment()`, `getScheme()`.
- `(string)$uri` или `getUri()` — собрать строку обратно.
- `addParams(array $params, bool $preserveDots = false)` — добавить или заменить параметры.
- `deleteParams(array $names, bool $preserveDots = false)` — удалить параметры.
- `toAbsolute()` — привести относительный URI к абсолютному.
- `resolveRelativeUri($baseUri)` — объединить относительный URI с базовым.
- `convertToPunycode()` / `convertToUnicode()` — представление IDN-домена.
- `isPathTraversal()` — проверка пути на выход за пределы каталога.

## Пример

```php
use Bitrix\Main\Web\Uri;

$uri = new Uri('/company/personal/user/15/?tab=tasks');

$uri->addParams([
    'from' => 'invite',
    'success' => 'Y',
]);

$url = (string)$uri;
```

Сохранение параметров с точками:

```php
$uri->addParams(['user.name' => 'admin'], preserveDots: true);
```

Без `preserveDots: true` имя параметра превратится в `user_name`.

## Антипаттерны

### ❌ Ручная склейка query-строки
**Почему плохо:** ломается на кодировании, повторных параметрах и уже существующем query; получаются двойные `?` и потерянные части URL.
**Как надо:** `addParams()` и `deleteParams()` на объекте `Uri`.

### ❌ `parse_str()` без `preserveDots` для параметров с точками
**Почему плохо:** точки и пробелы в именах параметров заменяются подчеркиваниями, и параметр молча меняет имя.
**Как надо:** передавать `preserveDots: true` при работе через `Uri`.

### ❌ Склейка base path и относительного пути строками
**Почему плохо:** появляются двойные слэши, теряется `../`-нормализация, ломаются вложенные пути.
**Как надо:** `resolveRelativeUri()`.

### ❌ Ожидание `getQueryParams()`
**Почему плохо:** публичного метода выдачи query массивом у класса нет; код на несуществующий метод падает.
**Как надо:** взять `getQuery()` и применить `parse_str()` локально, как узкое исключение.

### ❌ Проверка path traversal собственным regex
**Почему плохо:** кодирование, `..%2f`, двойные слэши и unicode-варианты легко пропустить.
**Как надо:** `isPathTraversal()` из фреймворка.

## Исключения и legacy

- Если входные данные уже массив параметров, а не URL, собирать `Uri` ради `addParams()` не нужно: параметры передаются дальше как массив.
- Для сравнения доменов в разных представлениях используйте `convertToPunycode()` и `convertToUnicode()`, а не сравнение строк «как есть».

## Чек-лист

- [ ] URL разбирается и пересобирается через `Uri`, а не конкатенацией?
- [ ] Для параметров с точками передан `preserveDots: true`?
- [ ] Относительный путь объединяется через `resolveRelativeUri()`?
- [ ] Пользовательский путь проверяется через `isPathTraversal()`?
- [ ] Код не вызывает несуществующий `getQueryParams()`?

## Связанные разделы

- @docs/framework/routing/url-generation.md — генерация ссылок на маршруты.
- @docs/framework/request-response/request.md — параметры текущего запроса.
- @docs/security/ssrf.md — безопасность исходящих запросов по URL.
