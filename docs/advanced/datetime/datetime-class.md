---
title: "Класс DateTime: дата, время и часовой пояс"
description: "Bitrix\\Main\\Type\\DateTime: конструктор с часовым поясом, createFromPhp, createFromTimestamp, tryParse, setTime и методы управления поясом."
ai_summary: "DateTime расширяет Date и добавляет время и часовые пояса. Конструктор принимает строку, формат и DateTimeZone; tryParse() не выбрасывает исключение. Методы setTime(), getTimeZone(), setTimeZone() и setDefaultTimeZone() управляют временем и поясом."
tags: [bitrix, datetime, d7, timezone, php]
---

# Класс DateTime: дата, время и часовой пояс

## Описание

Класс `Bitrix\Main\Type\DateTime` расширяет `Date` — добавляет работу со временем и часовыми поясами. Он наследует все методы `Date` и добавляет свои.

Используйте `DateTime` для событий, где важны часы и минуты: заказов, сообщений, логов и расписаний. Для дат без времени — дней рождения, сроков акций — достаточно `Date`, чтобы не хранить лишние часы. Объект `DateTime` умеет разбирать строку с поясом, переключаться между поясами и конвертировать время пользователя в серверное.

Сигнатура конструктора:

```php
new DateTime(?string $time = null, ?string $format = null, ?DateTimeZone $timezone = null)
```

- `$time` — строка с датой и временем. По умолчанию — текущее время.
- `$format` — формат для разбора строки. Если не передать формат, используется текущий региональный формат из настроек сайта.
- `$timezone` — часовой пояс. По умолчанию используется пояс сервера.

## Границы

- Покрывает: `Bitrix\Main\Type\DateTime` — конструктор с `DateTimeZone`, `createFromPhp()`, `createFromTimestamp()`, `tryParse()`, `setTime()`, `getTimeZone()`, `setTimeZone()`, `setDefaultTimeZone()`.
- Не покрывает: класс `Date` и региональные форматы, конвертацию времени пользователя.
- Смежное — `@docs/advanced/datetime/date-class.md`, `@docs/advanced/datetime/user-timezones.md`.

## Как выбрать

- Строка приходит из внешнего источника — `tryParse()` с проверкой на `null`.
- Формат строки гарантирован — конструктор `new DateTime()`.

## Параметры

Именованные конструкторы:

- `createFromPhp(\DateTime $datetime)` — объект из стандартного PHP-класса.
- `createFromTimestamp($timestamp)` — объект из метки времени; пояс берется из настроек PHP.
- `tryParse($timeString, $format = null)` — безопасный разбор строки: возвращает объект или `null` вместо исключения.

Методы:

- `setTime($hour, $minute, $second = 0, $microseconds = 0)` — задает время.
- `getTimeZone()` — возвращает текущий часовой пояс объекта.
- `setTimeZone(\DateTimeZone $timezone)` — устанавливает новый пояс.
- `setDefaultTimeZone()` — сбрасывает пояс на серверный по умолчанию.

## Пример

Создание объектов:

```php
use Bitrix\Main\Type\DateTime;

// Текущее время
$dt1 = new DateTime();

// Время из строки
$dt2 = new DateTime('2025-11-25 14:30:15', 'Y-m-d H:i:s');

// Время из строки с указанием часового пояса
$dt3 = new DateTime('2025-11-25 14:30:15+03:00', \DateTime::ATOM);
```

Создание из другого источника:

```php
use Bitrix\Main\Type\DateTime;

$phpDt = new \DateTime('2025-11-25 14:30:00', new \DateTimeZone('UTC'));
$dt = DateTime::createFromPhp($phpDt);
```

```php
use Bitrix\Main\Type\DateTime;

$dt = DateTime::tryParse($request['DATE'], 'd.m.Y H:i');
if ($dt === null)
{
    // Строка имеет неверный формат
}
```

Время и часовой пояс:

```php
use Bitrix\Main\Type\DateTime;

$dt = new DateTime('2025-11-25', 'Y-m-d');
$dt->setTime(9, 30);
echo $dt->format('d.m.Y H:i'); // 25.11.2025 09:30
```

```php
use Bitrix\Main\Type\DateTime;

$dt = new DateTime('2025-11-25 12:00:00', 'Y-m-d H:i:s');
$dt->setTimeZone(new \DateTimeZone('Europe/Berlin'));
```

## Чек-лист

- [ ] Ввод пользователя разбирается через `tryParse()` с проверкой на `null`?
- [ ] Часовой пояс задан явно, если время приходит из другого пояса?
- [ ] `createFromPhp()` используется для объектов `\DateTime`, а не для строк?
- [ ] Для даты без времени используется `Date`, а не `DateTime`?

## Связанные разделы

- @docs/advanced/datetime/date-class.md — класс `Date` и форматы.
- @docs/advanced/datetime/user-timezones.md — конвертация времени пользователя.
