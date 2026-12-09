---
title: "Создание и использование нумератора"
description: "Создание нумератора через Numerator::create, настройка конфигурации, сохранение, загрузка по ID или типу, getNext и обновление через update."
ai_summary: "Numerator::create() возвращает пустой объект, конфигурация задается setConfig() и сохраняется save(). Загрузка выполняется методами load(), getOneByType() или getListByType(), следующий номер возвращает getNext(). Изменения существующего нумератора сохраняются через update()."
tags: [bitrix, numerator, d7, crud, numbering]
---

# Создание и использование нумератора

## Описание

Чтобы создать нумератор, используйте класс `\Bitrix\Main\Numerator\Numerator`. Метод `create()` возвращает пустой объект нумератора без имени и шаблона. Конфигурация — ассоциативный массив, где ключ — тип класса генератора, значение — параметры.

Такой формат позволяет включать в один нумератор несколько генераторов: последовательный номер, дату, префикс и случайную часть. Каждый генератор получает только свои параметры, а тип генератора определяется методом `getType()`, поэтому конфигурацию удобно собирать программно.

После настройки вызовите `save()`. При успехе `$result->getId()` содержит идентификатор нового нумератора.

## Границы

- Покрывает: `Numerator::create()`, `setConfig()`, `save()`, `load()`, `getOneByType()`, `getListByType()`, `getNext()`, `update()` и параметры генераторов.
- Не покрывает: служебные слова, устройство генераторов, хеш и динамический контекст.
- Смежное — `@docs/advanced/numerator/overview.md`; хеш и контекст — `@docs/advanced/numerator/hash-and-context.md`.

## Как выбрать

- Нумератор известен по идентификатору — загружайте его методом `load()`.
- Нужен первый нумератор типа — используйте `getOneByType()`.
- Нужны все нумераторы типа — используйте `getListByType()`.

## Параметры

- `Numerator` — `name` (название, обязательно), `template` (шаблон номера, обязательно).
- `SequentNumberGenerator` — `start` (с какого числа начинать), `step` (шаг), `periodicBy` (сброс счетчика в `start` при новом периоде), `timezone` (пояс для определения периода), `isDirectNumeration` (сквозная нумерация или независимые счетчики).
- `RandomNumberGenerator` — `length` (длина номера).
- `PrefixNumberGenerator` — `prefix` (строка символов).
- `DateNumberGenerator` — без параметров.

## Пример

Создание и сохранение:

```php
use Bitrix\Main\Numerator\Numerator;
use Bitrix\Main\Numerator\Generator;

$numerator = Numerator::create();

$config = [
    Numerator::getType() => [
        'name' => 'Мой нумератор',
        'template' => '{PREFIX}__{YEAR}/{NUMBER}--{RANDOM}',
    ],
    Generator\RandomNumberGenerator::getType() => [
        'length' => 6,
    ],
    Generator\SequentNumberGenerator::getType() => [
        'start' => 3,
        'step' => 2,
    ],
    Generator\PrefixNumberGenerator::getType() => [
        'prefix' => 'DOC',
    ],
];

$numerator->setConfig($config);

$result = $numerator->save(); // \Bitrix\Main\ORM\Data\AddResult
```

Загрузка и получение номера:

```php
use Bitrix\Main\Numerator\Numerator;

$numerator = Numerator::load($numeratorId);
```

```php
use Bitrix\Main\Numerator\Numerator;

$numerator = Numerator::getOneByType('ORDER'); // первый нумератор типа
$numerators = Numerator::getListByType('CRM_INVOICE'); // все нумераторы типа
```

```php
$number = $numerator->getNext();
```

Обновление настроек:

```php
use Bitrix\Main\Numerator\Numerator;

$numerator = Numerator::load($numeratorId);
$config = $numerator->getConfig();
$config[Numerator::getType()]['name'] = 'Обновленный нумератор';

$result = Numerator::update($id, $config);
```

## Антипаттерны

### ❌ Вызов `save()` для существующего нумератора
```php
// ПЛОХО
$numerator = Numerator::load($id);
$numerator->setConfig($newConfig);
$numerator->save();
```
**Почему плохо:** при параллельных запросах возникают конфликты, а номер может быть потерян или продублирован.
**Как надо:** для существующих нумераторов вызывать `Numerator::update($id, $config)` — он безопасно обновляет запись.

## Чек-лист

- [ ] Ключи конфигурации построены через `getType()` нужных классов?
- [ ] В конфигурации заданы обязательные `name` и `template`?
- [ ] Для существующего нумератора вызван `Numerator::update()`, а не `save()`?
- [ ] `getNext()` вызывается у загруженного нумератора?
- [ ] После сохранения идентификатор получен через `$result->getId()`?

## Связанные разделы

- @docs/advanced/numerator/overview.md — генераторы и служебные слова.
- @docs/advanced/numerator/hash-and-context.md — независимые счетчики через хеш.
- @docs/orm/entity-operations/crud-update-delete.md — общие принципы обновления записей.
