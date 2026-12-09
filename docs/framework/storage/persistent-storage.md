---
title: "Гарантированное хранилище PersistentStorage"
description: "Методы set, get, delete, getMultiple, setMultiple, deleteMultiple, формат ключей, TTL, очистка просроченных записей и неподдерживаемый clear."
ai_summary: "Хранилище получают через ServiceLocator по PersistentStorageInterface. set($key, $value, $ttl) принимает null, секунды или DateInterval, ключ до 255 символов. get() не возвращает просроченные значения, getMultiple() срок не проверяет, clear() не поддерживается."
tags: [bitrix, d7, storage, persistentstorage, ttl, service-locator]
---

# Гарантированное хранилище PersistentStorage

## Описание

Интерфейс `PersistentStorageInterface` позволяет сохранять данные с заданным временем жизни и быть уверенным, что они не исчезнут раньше срока.

Класс `ConnectionBasedPersistentStorage` работает с отдельной таблицей через ORM-класс `\Bitrix\Main\Data\Internal\Storage\PersistentStorageTable`. Каждая запись содержит четыре поля: `KEY` — ключ записи, первичный ключ длиной до 255 символов; `VALUE` — значение в формате JSON; `CREATED_AT` — дата и время создания; `EXPIRED_AT` — дата и время окончания срока хранения, вычисляется по переданному TTL. Для чтения, записи и удаления используйте методы хранилища: ORM-класс относится к внутренней реализации.

Метод `set($key, $value, $ttl = null)` сохраняет значение. `$key` — строка до 255 символов в формате `модуль.фича.уникальный_ключ`, например `mymodule.feature_processing.feature123`. `$value` — любые данные, которые можно преобразовать в JSON. `$ttl` — `null`, `int` в секундах или объект `\DateInterval`. Не рекомендуется использовать время жизни больше `604800` секунд (семь суток).

Метод `get($key, $default = null)` получает значение. Если ключ не найден или истек его срок, возвращает `$default`. Метод проверяет `EXPIRED_AT`, но оставляет просроченную запись в таблице. Агент `StorageCleanupAgent::run()` удаляет записи, у которых `EXPIRED_AT` меньше текущих даты и времени.

Метод `getMultiple()` в текущей реализации не проверяет `EXPIRED_AT` и может вернуть просроченные значения, пока агент не удалит записи. Метод `clear()` не поддерживается и вызывает `NotSupportedException`; для удаления используйте `delete()` или `deleteMultiple()`.

## Границы

- Покрывает: `PersistentStorageInterface`, `set()`, `get()`, `delete()`, пакетные методы, формат ключей и TTL.
- Не покрывает: отложенную запись и общую архитектуру хранилищ.
- Смежное — `@docs/framework/storage/deferred-storage.md`; `@docs/framework/storage/storage-overview.md`.

## Как выбрать

- Нужна проверка срока при чтении — `get()`; нужна пакетная выборка — `getMultiple()` с самостоятельной проверкой `EXPIRED_AT`.
- TTL в секундах — `int`; TTL в днях — `DateInterval`.

## Параметры

- `set($key, $value, $ttl = null)` — сохранить значение.
- `get($key, $default = null)` — прочитать значение.
- `delete($key)` — удалить запись.
- `getMultiple($keys, $default = null)` / `setMultiple($values, $ttl = null)` / `deleteMultiple($keys)` — пакетные операции.
- `$ttl` — `null`, секунды или `DateInterval`, не более 604800 секунд.

## Пример

```php
$storage = \Bitrix\Main\DI\ServiceLocator::getInstance()
    ->get(\Bitrix\Main\Data\Storage\PersistentStorageInterface::class)
;

$storage->set('mymodule.feature_processing.feature123', ['somedata' => 12345], 3600);

// Пример с DateInterval
$interval = new \DateInterval('P1D');
$storage->set('key', 'value', $interval);
```

## Антипаттерны

### ❌ Использование `getMultiple()` для проверки срока хранения
**Почему плохо:** метод не проверяет `EXPIRED_AT` и может вернуть просроченные значения.
**Как надо:** читать каждый ключ через `get()` или самостоятельно проверять данные.

### ❌ Вызов `clear()` для сброса хранилища
**Почему плохо:** метод не поддерживается и выбрасывает `NotSupportedException`.
**Как надо:** удалять записи через `delete()` или `deleteMultiple()`.

## Чек-лист

- [ ] Ключ имеет формат `модуль.фича.уникальный_ключ` и не длиннее 255 символов?
- [ ] TTL не превышает 604800 секунд?
- [ ] Для сброса используется `delete()` или `deleteMultiple()`, а не `clear()`?
- [ ] `getMultiple()` не используется там, где важна проверка срока?
- [ ] Запись читается через интерфейс, а не через `PersistentStorageTable`?

## Связанные разделы

- @docs/framework/storage/storage-overview.md — архитектура хранилищ.
- @docs/framework/storage/deferred-storage.md — отложенная запись.
- @docs/framework/service-locator/overview.md — получение сервиса.
