---
title: "Нумератор: хеш и динамический контекст"
description: "Независимые счетчики нумератора через хеш, способы установки хеша и передача контекста через DynamicConfigurable."
ai_summary: "Нумератор с {NUMBER} может вести несколько независимых счетчиков по хешу: getNext('A') и getNext('B') дают отдельные последовательности. Хеш задается в load(), setHash() или getNext(), а контекст передается через setDynamicConfig() при реализации DynamicConfigurable."
tags: [bitrix, numerator, hash, dynamic-config, d7]
---

# Нумератор: хеш и динамический контекст

## Описание

Нумератор с `{NUMBER}` может отвечать за несколько последовательных номеров и иметь несколько независимых счетчиков. Хеш — это ключ, который разделяет последовательности: один и тот же шаблон ведет отдельный счетчик для каждого значения хеша. Это удобно, когда номера нужно нумеровать отдельно по менеджеру, региону или типу документа, не создавая отдельный нумератор на каждую группу.

Динамический контекст решает другую задачу: он передает генератору данные, от которых зависит сам номер, например идентификатор клиента или компании. В отличие от хеша, контекст не создает отдельный счетчик, а влияет на подстановку значений в шаблон.

Если запросить следующий номер у нумератора без хеша, получите последовательно увеличивающееся число.

```php
use Bitrix\Main\Numerator\Numerator;

$numerator = Numerator::create();
$numerator->setConfig([
    Numerator::getType() => [
        'name' => 'test sequence',
        'template' => '{NUMBER}',
    ],
]);
$result = $numerator->save();
$numerator = Numerator::load($result->getId());
echo $numerator->getNext() . PHP_EOL;
$numerator = Numerator::load($result->getId());
echo $numerator->getNext() . PHP_EOL;
$numerator = Numerator::load($result->getId());
echo $numerator->getNext() . PHP_EOL;

// Получим
// 1
// 2
// 3
```

Если задать хеш и запросить номер для разного хеша, получите независимые счетчики.

```php
use Bitrix\Main\Numerator\Numerator;

$numerator = Numerator::create();
$numerator->setConfig([
    Numerator::getType() => [
        'name' => 'sequence',
        'template' => '{NUMBER}',
    ],
]);
$result = $numerator->save();
$numerator = Numerator::load($result->getId());
echo $numerator->getNext('A') . PHP_EOL;
$numerator = Numerator::load($result->getId());
echo $numerator->getNext('B') . PHP_EOL;
$numerator = Numerator::load($result->getId());
echo $numerator->getNext('A') . PHP_EOL;

// Получим
// 1
// 1
// 2
```

## Границы

- Покрывает: хеш для независимых счетчиков (`getNext()`, `setHash()`, `load()`), интерфейс `Hashable` и динамический контекст через `DynamicConfigurable` и `setDynamicConfig()`.
- Не покрывает: создание и сохранение нумератора, собственные генераторы.
- Смежное — `@docs/advanced/numerator/create-and-manage.md`; устройство нумератора — `@docs/advanced/numerator/overview.md`.

## Как выбрать

- Нужны независимые счетчики по менеджеру, региону или типу документа — задавайте хеш.
- Нужно передать генератору данные для подстановки в шаблон — используйте динамический контекст.

## Параметры

Хеш можно установить тремя способами:

1. В методе `load` вторым параметром в виде объекта, реализующего интерфейс `Hashable`.
2. В `setHash` через сеттер в виде объекта `Hashable`.
3. В методе `getNext` в виде строки.

## Пример

```php
use Bitrix\Main\Numerator\Numerator;

Numerator::load($numeratorId, $hashable);
```

```php
$numerator->setHash($hashable);
```

```php
$hash = 'MANAGER_42';
$numerator->getNext($hash);
```

## Динамический контекст

В нумератор передают дополнительные данные, если генератор реализует интерфейс `DynamicConfigurable`. Контекст или источник данных можно передать двумя способами:

1. При загрузке нумератора методом `load`.

```php
$numerator = Numerator::load($id, $source);
```

2. Через метод `setDynamicConfig`.

```php
$numerator->setDynamicConfig($config);
```

## Чек-лист

- [ ] Для раздельных последовательностей в `getNext()` передан хеш?
- [ ] Объект, переданный в `load()` или `setHash()`, реализует `Hashable`?
- [ ] Хеш задается в одном из трех мест: `load()`, `setHash()`, `getNext()`?
- [ ] Динамический контекст передается только генератору с `DynamicConfigurable`?
- [ ] `setDynamicConfig()` не используется для разделения счетчиков?

## Связанные разделы

- @docs/advanced/numerator/overview.md — устройство нумератора и генераторы.
- @docs/advanced/numerator/create-and-manage.md — создание и сохранение нумератора.
