---
title: "Класс Cache: управление кешем в PHP"
description: "Основной класс Bitrix\\Main\\Data\\Cache: создание экземпляра, initCache, getVars, startDataCache, endDataCache, abortDataCache и кеширование буфера вывода."
ai_summary: "Cache — основной класс для кеширования PHP-переменных и HTML. initCache проверяет кеш, startDataCache начинает создание, endDataCache сохраняет данные, abortDataCache отменяет запись."
tags: [bitrix, performance, caching, cache-class, php]
---

# Класс Cache: управление кешем в PHP

## Описание

`Bitrix\Main\Data\Cache` — основной класс для кеширования PHP-переменных и HTML-результатов. Экземпляр можно получить статическим методом `createInstance()` или через объект приложения.

Класс поддерживает два сценария: кеширование данных (проверка через `initCache()`, чтение через `getVars()`, запись через `endDataCache()`) и кеширование буфера вывода, когда сохраненный HTML выводится непосредственно в `startDataCache()`. Если данные невалидны или возникла ошибка, создание кеша отменяется методом `abortDataCache()`.

## Параметры

- `createInstance()` — создает экземпляр класса.
- `initCache($time, $id, $dir)` — проверяет наличие кеша:
  - `$time` — время жизни кеша в секундах;
  - `$id` — уникальный идентификатор кеша;
  - `$dir` — каталог хранения, необязательный параметр.
- `getVars()` — получает данные из кеша.
- `startDataCache()` — начинает создание нового кеша.
- `endDataCache($data)` — сохраняет данные в кеш.
- `abortDataCache()` — отменяет создание кеша; применяется при ошибках или если данные недействительны.

## Пример

Получить экземпляр кеша:

```php
// Получить экземпляр кеша через статический метод Cache::createInstance()
$cache = Bitrix\Main\Data\Cache::createInstance();

// Получить экземпляр кеша через объект приложения
$cache = Bitrix\Main\Application::getInstance()->getCache();
```

Инициализировать кеш с дополнительными параметрами и отменить запись при невалидных данных:

```php
// Инициализация кеша с дополнительными параметрами
if ($cache->initCache(
    $cacheTime, // Время жизни кеша в секундах
    $cacheId, // Уникальный идентификатор кеша
    $cacheDir // Путь к подкаталогу в кеше
))
{
    $result = $cache->getVars();
}
elseif ($cache->startDataCache())
{
    $result = [];
    // Если данные недействительны, отменяем кеширование
    if ($isInvalid)
    {
        $cache->abortDataCache();
    }
    else
    {
        // Сохраняем валидные данные
        $cache->endDataCache($result);
    }
}
```

Кеширование буфера вывода:

```php
$cache = Bitrix\Main\Data\Cache::createInstance();

// Если есть закешированные данные, они выведутся в буфер в методе Cache::startDataCache
if ($cache->startDataCache(3600, 'xxxx'))
{
    echo 'Какой-нибудь HTML';

    $cache->endDataCache();
}
```

## Антипаттерны

### ❌ Использование `$GLOBALS['CACHE_MANAGER']` в новом коде
**Почему плохо:** это устаревший интерфейс; он не дает единого API для разных хранилищ и хуже переносится между версиями ядра.
**Как надо:** использовать `\Bitrix\Main\Data\Cache::createInstance()` или `Application::getInstance()->getCache()`.

### ❌ Кеш без уникального `$id`
**Почему плохо:** разные наборы данных перезаписывают друг друга, и сайт начинает показывать чужие или устаревшие данные.
**Как надо:** строить `$id` из всех параметров, влияющих на результат, и при необходимости добавлять каталог `$dir`.

## Связанные разделы

- @docs/performance/caching/unmanaged-caching.md — неуправляемое кеширование.
- @docs/performance/caching/managed-caching.md — управляемое кеширование.
- @docs/performance/caching/managed-caching.md — тегированный кеш.
