---
title: "Класс Date: работа с датой"
description: "Bitrix\\Main\\Type\\Date для даты без времени: региональный формат, создание объекта, именованные конструкторы и основные методы."
ai_summary: "Date хранит только дату и выводит ее в формате сайта из региональных настроек Culture. Объект создается конструктором new Date($time, $format) или методами createFromPhp(), createFromTimestamp(), createFromText(). Поддерживаются format(), add(), setDate(), getTimestamp(), getDiff() и isCorrect()."
tags: [bitrix, datetime, date, d7, culture, formats]
---

# Класс Date: работа с датой

## Описание

Bitrix Framework работает с датой и временем с помощью двух классов: `Bitrix\Main\Type\Date` — для даты, `Bitrix\Main\Type\DateTime` — для даты и времени.

Классы основаны на стандартном PHP-классе `\DateTime`, но учитывают региональные настройки и часовой пояс продукта Битрикс.

```php
use Bitrix\Main\Type\Date;
use Bitrix\Main\Type\DateTime;

$date = new Date('25.11.2025', 'd.m.Y');
$datetime = new DateTime('25.11.2025 14:30:00', 'd.m.Y H:i:s');

echo $date->format('d.m.Y H:i:s');  // 25.11.2025 00:00:00
echo $datetime->format('d.m.Y H:i:s'); // 25.11.2025 14:30:00
```

Класс `Bitrix\Main\Type\Date` хранит только дату. Такой формат подходит для даты рождения, сроков акций или других событий без указания времени. После создания система устанавливает объекту время `00:00:00`.

Если строка имеет неверный формат, конструктор выбрасывает исключение `Main\ObjectException`.

## Границы

- Покрывает: `Bitrix\Main\Type\Date` — конструктор, `createFromPhp()`, `createFromText()`, `createFromTimestamp()`, `format()`, `add()`, `setDate()`, `getTimestamp()`, `getDiff()`, `isCorrect()`, форматы `Culture`.
- Не покрывает: `DateTime`, работу с часовыми поясами пользователя.
- Смежное — `@docs/advanced/datetime/datetime-class.md`, `@docs/advanced/datetime/user-timezones.md`, `@docs/advanced/localization/regional-settings.md`.

## Как выбрать

- Нужна только дата без времени — `Date`.
- Нужны часы и минуты — `DateTime`.
- Нужен разбор словесной даты вроде «вчера» — `Date::createFromText()`.

## Параметры

Формат вывода берется из региональных настроек — объекта `Bitrix\Main\Context\Culture`, который классы получают через `\Bitrix\Main\Context::getCurrent()->getCulture()`.

- `Culture::getDateFormat()` — формат короткой даты, например `DD.MM.YYYY`.
- `Culture::getDateTimeFormat()` — формат даты и времени.

Метод `convertFormatToPhp` преобразует региональные маски в формат PHP: `YYYY` → `Y`, `MMMM` → `F`, `MM` → `m`, `DD` → `d`, `TT`/`T` → `A`/`a`, `MI` → `i`, `SS` → `s`, `HH` → `H`, `H` → `G`, `GG` → `h`, `G` → `g`.

Основные методы:

- `format($format)` — форматирует по маске PHP.
- `toString()` — строка с учетом региональных настроек.
- `add($interval)` — сдвиг на интервал (`P10D`, `-P1M`, `+5 days`).
- `setDate($year, $month, $day)` — установка даты.
- `getTimestamp()` — метка времени.
- `getDiff(Date $time)` — интервал `\DateInterval`.
- `isCorrect($time, $format = null)` — проверка строки.

## Пример

Именованные конструкторы:

```php
use Bitrix\Main\Type\Date;

$phpDate = new \DateTime('2025-11-25 14:30:00');
$date = Date::createFromPhp($phpDate); // 2025-11-25 00:00:00
```

```php
use Bitrix\Main\Type\Date;

$date = Date::createFromText('вчера'); // Для сайта на русском языке
echo $date?->format('d.m.Y H:i:s'); // Вчерашняя дата со временем окончания рабочего дня
```

`createFromText()` разбирает числовые даты и словесные выражения на языке сайта (`вчера`, `завтра`, `yesterday`, `tomorrow`). Метод объявлен в `Date`, но возвращает `DateTime`. Если в тексте нет времени, подставляется время окончания рабочего дня из настроек модуля Календарь, по умолчанию — `18:00`.

Сдвиг и разница дат:

```php
use Bitrix\Main\Type\Date;

$date1 = new Date('01.02.2025', 'd.m.Y');
$date1->add('P10D');
echo $date1; // 11.02.2025

$d1 = new Date('2025-01-01', 'Y-m-d');
$d2 = new Date('2025-01-10', 'Y-m-d');
$diff = $d2->getDiff($d1);
echo $diff->days; // 9
```

## Чек-лист

- [ ] Для даты без времени используется `Date`, а не `DateTime`?
- [ ] Формат вывода берется из `Culture`, а не задан жестко?
- [ ] Неверный формат строки обрабатывается через `isCorrect()` или перехват `Main\ObjectException`?
- [ ] Учтено, что `createFromText()` возвращает `DateTime`?

## Связанные разделы

- @docs/advanced/datetime/datetime-class.md — класс `DateTime`.
- @docs/advanced/datetime/user-timezones.md — часовые пояса пользователя.
- @docs/advanced/localization/regional-settings.md — региональные настройки.
