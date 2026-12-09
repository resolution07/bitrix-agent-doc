---
title: "Подключение модуля через Loader::includeModule"
description: "Метод Loader::includeModule и requireModule: возвращаемые значения, поиск модуля в /local/ и /bitrix/, обработка LoaderException при подключении."
ai_summary: "Loader::includeModule('crm') регистрирует пространство имен модуля, подключает include.php при его наличии и возвращает true или false. Для классов, следующих namespace модуля, include.php не нужен. requireModule() бросает LoaderException, если модуль недоступен. Папка модуля ищется сначала в /local/modules/, затем в /bitrix/modules/."
tags: [bitrix, d7, autoloading, loader, modules]
---

# Подключение модуля через Loader::includeModule

## Описание

Метод `Loader::includeModule()` подключает установленный модуль: регистрирует пространство имен для папки `lib/` и подключает файл `include.php`, если он существует. Файл `lib/autoload.php` метод не подключает. Для классов, которые следуют соглашению модуля, отдельная регистрация автозагрузки не нужна.

`include.php` не создают для классов. Он нужен только для процедурного API, констант или особых случаев. Если файла нет, модуль все равно загрузится, а классы из `lib/` будут доступны по namespace.

Загрузчик ищет папку модуля сначала в `/local/modules/`, затем в `/bitrix/modules/`. Если папка есть в `/local/modules/`, он использует ее. Повторный вызов в рамках одного запроса возвращает сохраненный результат и не подключает модуль заново.

Если модуль обязателен для работы кода, используйте `Loader::requireModule()`. По умолчанию этот метод выбрасывает `LoaderException`, когда `includeModule()` возвращает `false`. Метод `Loader::setRequireThrowException(false)` отключает это поведение: `requireModule()` возвращает `false` при неудачном подключении. Проверка имени модуля продолжает выбрасывать исключение.

## Границы

- Покрывает: `Loader::includeModule()`, `requireModule()`, `setRequireThrowException()`, поиск модуля в `/local/modules/` и `/bitrix/modules/`, роль `include.php`.
- Не покрывает: соглашение о классах модуля и явную регистрацию классов.
- Смежное — `@docs/framework/autoloading/module-classes.md` — классы в `lib/`; `@docs/framework/autoloading/custom-autoloading.md` — регистрация классов.

## Как выбрать

- Если модуль обязателен — `requireModule()`, если может отсутствовать — `includeModule()` с проверкой результата.
- Если исключение при отсутствии модуля не нужно — `setRequireThrowException(false)`.

## Параметры

- `includeModule(string $moduleName)` — подключает модуль. Возвращает `true`, если модуль подключен, и `false`, если модуль не установлен, его папка отсутствует или файл `include.php` вернул `false`.
- `requireModule(string $moduleName)` — подключает обязательный модуль и при неудаче выбрасывает `LoaderException`.
- `setRequireThrowException(bool $flag)` — управляет поведением `requireModule()` при неудачном подключении.

При пустом или некорректном имени модуля метод выбрасывает исключение `Bitrix\Main\LoaderException`.

## Пример

```php
// Подключим модуль CRM, который уже установлен в системе
if (\Bitrix\Main\Loader::includeModule('crm'))
{
    // Теперь можно работать с классами CRM
}
else
{
    // Обработка случая, когда модуль недоступен
    throw new \Exception('Не удалось подключить модуль CRM');
}
```

```php
\Bitrix\Main\Loader::requireModule('crm');
// Теперь можно работать с классами CRM
```

## Антипаттерны

### ❌ Подключение файлов модуля вручную
```php
// ПЛОХО
require_once $_SERVER['DOCUMENT_ROOT'] . '/bitrix/modules/crm/lib/foo.php';
```
**Почему плохо:** ручной `require` обходит автозагрузку, ломается при смене структуры модуля и не работает для классов из `/local/modules/`.
**Как надо:** подключать модуль через `Loader::includeModule()` или `Loader::requireModule()`.

### ❌ Игнорирование результата `includeModule()`
**Почему плохо:** `false` означает, что модуль не установлен или `include.php` вернул `false`; дальнейший вызов классов модуля приведет к фатальной ошибке. Ошибки и исключения из кода `include.php` при этом не следует считать результатом `false`.
**Как надо:** проверять результат или использовать `requireModule()`, если модуль обязателен.

## Исключения и legacy

- `include.php` для классов не создают: файл нужен только для процедурного API, констант и legacy-кода.

## Чек-лист

- [ ] Результат `includeModule()` проверяется или используется `requireModule()`?
- [ ] В коде нет `require` файлов модуля по абсолютному пути?
- [ ] `include.php` не создан ради классов, которые грузятся по namespace?
- [ ] Обрабатывается `LoaderException` при пустом или некорректном имени модуля?
- [ ] Модуль подключается до первого обращения к его классам?

## Связанные разделы

- @docs/framework/autoloading/module-classes.md — размещение классов в `lib/` и соответствие пространств имен.
- @docs/framework/autoloading/custom-autoloading.md — явная регистрация классов и PSR-4.
