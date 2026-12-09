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

## Границы

- Покрывает: `Bitrix\Main\Data\Cache` — `createInstance()`, `initCache()`, `getVars()`, `startDataCache()`, `endDataCache()`, `abortDataCache()` и кеширование буфера вывода.
- Не покрывает: управляемый и тегированный кеш, композитный сайт, настройку хранилищ кеша.
- Управляемый кеш и сброс по тегам — `@docs/performance/caching/managed-caching.md`; композитный сайт — `@docs/performance/composite/overview.md`.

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

## Исключения и legacy

- `CPHPCache` — тонкая обертка над `Cache` с тем же жизненным циклом (`InitCache`, `GetVars`, `StartDataCache`, `EndDataCache`). В старом файле компонента ее оставляют, если миграция файла не входит в задачу.
- `Application::getInstance()->getCache()` возвращает новый объект, а не общий синглтон. Для локального кеша в сервисе предпочтителен `createInstance()`.

## Чек-лист

- [ ] `$id` кеша строится из всех параметров, влияющих на результат?
- [ ] `$dir` задан и различается у разных наборов данных?
- [ ] TTL соответствует частоте изменения данных?
- [ ] При ошибке или невалидных данных вызывается `abortDataCache()`, а не `endDataCache()`?
- [ ] Персональные данные не кешируются в общий ключ без `USER_ID` и групп?

## Связанные разделы

- @docs/performance/caching/unmanaged-caching.md — неуправляемое кеширование.
- @docs/performance/caching/managed-caching.md — управляемое кеширование и сброс по тегам.
