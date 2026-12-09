---
title: "Геолокация: API Manager"
description: "Методы GeoIp\\Manager для получения города, страны, координат и дополнительных данных по IP, включая getDataResult и getRealIp."
ai_summary: "Класс \\Bitrix\\Main\\Service\\GeoIp\\Manager дает статические методы getCityName(), getCountryName(), getGeoPosition() и другие. getDataResult() последовательно опрашивает обработчики и возвращает объект Data либо null. При отсутствии данных методы возвращают пустую строку."
tags: [bitrix, geolocation, geoip, manager, api]
---

# Геолокация: API Manager

## Описание

После настройки обработчиков используйте статические методы класса `\Bitrix\Main\Service\GeoIp\Manager` для получения геоданных. Система автоматически определяет реальный IP-адрес посетителя с помощью метода `GeoIp\Manager::getRealIp()`. Он корректно обрабатывает прокси и заголовки вида `X-Forwarded-For`.

Передавайте IP вручную только в особых случаях: например, при обработке фоновых задач или вебхуков.

## Границы

- Покрывает: статические методы `\Bitrix\Main\Service\GeoIp\Manager` — `getCityName()`, `getCountryName()`, `getCountryCode()`, `getGeoPosition()`, `getDataResult()`, `setLogErrors()`, `getRealIp()`.
- Не покрывает: настройку обработчиков, их параметры и приоритет.
- Смежное — `@docs/advanced/geolocation/handlers.md`.

## Как выбрать

- Нужно одно поле — точечный метод, например `getCityName()`.
- Нужно несколько полей сразу — `getDataResult()` с массивом `$fields`.

## Параметры

- `$ip` — IP-адрес. Если не указан, используется текущий IP посетителя.
- `$lang` — код языка.

Методы:

- `getCityName($ip, $lang)` — название города.
- `getCountryName($ip, $lang)` — название страны.
- `getCountryCode($ip)` — код страны.
- `getGeoPosition($ip)` — массив `latitude` и `longitude` или `null`.
- `getGeoPositionLatitude($ip)`, `getGeoPositionLongitude($ip)` — отдельные координаты.
- `getIspName($ip)`, `getOrganizationName($ip)`, `getTimezoneName($ip)`, `getCityPostCode($ip)` — дополнительные данные.
- `getDataResult($ip, $lang, $fields)` — все запрошенные поля сразу.
- `setLogErrors(true)` — запись ошибок геосервисов в системный журнал.

## Пример

Город и страна:

```php
echo \Bitrix\Main\Service\GeoIp\Manager::getCityName();

echo \Bitrix\Main\Service\GeoIp\Manager::getCityName('92.50.195.50', 'ru');
// Калининград
```

```php
echo \Bitrix\Main\Service\GeoIp\Manager::getCountryName('92.50.195.50', 'ru');
// Россия

echo \Bitrix\Main\Service\GeoIp\Manager::getCountryCode('92.50.195.50');
// RU
```

Координаты:

```php
$pos = \Bitrix\Main\Service\GeoIp\Manager::getGeoPosition('92.50.195.50');
// ['latitude' => 54.70649, 'longitude' => 20.51095]
```

```php
$lat = \Bitrix\Main\Service\GeoIp\Manager::getGeoPositionLatitude('92.50.195.50');
$lon = \Bitrix\Main\Service\GeoIp\Manager::getGeoPositionLongitude('92.50.195.50');

if ($lat !== '' && $lon !== '')
{
    echo "Координаты: $lat, $lon";
}
```

Дополнительные данные:

```php
echo \Bitrix\Main\Service\GeoIp\Manager::getIspName('92.50.195.50'); // Провайдер
echo \Bitrix\Main\Service\GeoIp\Manager::getOrganizationName('92.50.195.50'); // Организация
echo \Bitrix\Main\Service\GeoIp\Manager::getTimezoneName('92.50.195.50'); // Europe/Kaliningrad
echo \Bitrix\Main\Service\GeoIp\Manager::getCityPostCode('92.50.195.50'); // Почтовый индекс
```

Все данные сразу:

```php
$geoResult = \Bitrix\Main\Service\GeoIp\Manager::getDataResult(
    '92.50.195.50',
    'ru',
    ['countryName', 'cityName', 'latitude', 'longitude']
);

if ($geoResult && $geoResult->isSuccess())
{
    $data = $geoResult->getGeoData();
    echo $data->cityName; // Калининград
    echo $data->countryName; // Россия
    echo $data->latitude; // 54.70649
}
else
{
    echo 'Нет данных для этого IP';
}
```

Метод `getDataResult()` последовательно опрашивает активные обработчики и выбирает первый, который может вернуть все запрошенные поля. При успехе возвращает объект `\Bitrix\Main\Service\GeoIp\Data`. Если ни один обработчик не смог ответить, метод вернет `null`.

Включение лога:

```php
\Bitrix\Main\Service\GeoIp\Manager::setLogErrors(true);
$geoResult = \Bitrix\Main\Service\GeoIp\Manager::getDataResult('92.50.195.50');
```

## Антипаттерны

### ❌ Проверка через устаревшую константу `INFO_NOT_AVAILABLE`
```php
// ПЛОХО
if ($result === \Bitrix\Main\Service\GeoIp\Manager::INFO_NOT_AVAILABLE) { /* ... */ }
```
**Почему плохо:** константа устарела и не отражает фактический результат `getDataResult()`.
**Как надо:** проверять результат напрямую — `if ($geoResult && $geoResult->isSuccess())`, иначе считать, что данных нет.

### ❌ Ручная передача IP вместо `getRealIp()`
**Почему плохо:** при работе через прокси `$_SERVER['REMOTE_ADDR']` содержит адрес прокси, и геоданные оказываются неверными.
**Как надо:** не указывать `$ip`, чтобы Manager сам вызвал `getRealIp()`; передавать адрес вручную только в фоновых задачах и вебхуках.

## Исключения и legacy

- Константа `INFO_NOT_AVAILABLE` устарела: сравнение с ней допустимо в старом коде; новый код проверяет `$geoResult && $geoResult->isSuccess()`, потому что константа не отражает результат.

## Чек-лист

- [ ] `$ip` не передается вручную, чтобы Manager вызвал `getRealIp()`?
- [ ] Результат `getDataResult()` проверяется через `isSuccess()`, а не сравнением с `INFO_NOT_AVAILABLE`?
- [ ] Ручная передача IP используется только в фоновых задачах и вебхуках?
- [ ] Для нескольких полей вызывается `getDataResult()`, а не серия точечных методов?

## Связанные разделы

- @docs/advanced/geolocation/handlers.md — настройка обработчиков геолокации.
