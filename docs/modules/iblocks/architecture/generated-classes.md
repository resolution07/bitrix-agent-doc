---
title: "Генерируемые классы инфоблока и их иерархия"
description: "Тройка классов Element{ApiCode}Table, EO_Element{ApiCode} и коллекция, архитектура наследования, выбор базового класса по VERSION и расширение."
ai_summary: "Для инфоблока с API_CODE система создает три класса: таблицу, объект и коллекцию. Таблица наследует логику ElementTable через CommonElementTable и ElementV1Table/ElementV2Table в зависимости от VERSION. Наследовать сгенерированный класс можно, но нельзя переопределять getMap()."
tags: [bitrix, iblock, orm, generated-classes, inheritance]
---

# Генерируемые классы инфоблока и их иерархия

## Описание

Для инфоблока с заполненным `API_CODE` система автоматически создает три
связанных ORM-класса в пространстве имен `\Bitrix\Iblock\Elements\`.

1. `Element{ApiCode}Table` — статический класс-таблица. Главный интерфейс
   для операций с базой данных: `add()`, `update()`, `getList()`, `delete()`.
2. `EO_Element{ApiCode}` — класс-объект. Представляет одну запись: `getName()`,
   `setName()`, `save()`.
3. `EO_Element{ApiCode}_Collection` — класс-коллекция. Представляет набор
   объектов, позволяет перебирать записи и выполнять групповые операции.

Для разделов создается аналогичная тройка, но в именах используется `ID`
инфоблока: `Section{ID}Table`, `EO_Section{ID}`, `EO_Section{ID}_Collection`.

Сгенерированные классы наследуют базовую логику от общих классов модуля.
Цепочка для элементов: `ElementTable` → `CommonElementTable` →
`ElementV1Table` или `ElementV2Table` → `Element{ApiCode}Table`. Система выбирает
базовый класс по полю `VERSION` инфоблока. Класс создается при первом обращении
или при вызове `IblockTable::compileEntity()`; для него автоматически задается
фильтр по `IBLOCK_ID`.

## Границы

- Покрывает: тройку классов `Element{ApiCode}Table`, `EO_Element{ApiCode}`, коллекцию, цепочку наследования и выбор `ElementV1Table`/`ElementV2Table`.
- Не покрывает: карту полей класса и версии хранения свойств.
- Карты классов — `@docs/modules/iblocks/architecture/class-maps.md`; версии хранения — `@docs/modules/iblocks/storage-versions.md`; создание элементов — `@docs/modules/iblocks/api/elements-create.md`.

## Как выбрать

- Нужны свои методы — наследовать `Element{ApiCode}Table` в своем пространстве имен.
- Нужно вычисляемое поле — `runtime` в конкретном запросе.

## Параметры

- `Element{ApiCode}Table` — таблица элементов инфоблока.
- `EO_Element{ApiCode}` — объект одной записи.
- `EO_Element{ApiCode}_Collection` — коллекция объектов.
- `ElementV1Table` / `ElementV2Table` — базовый класс по версии хранения свойств.

## Пример

```php
use Bitrix\Iblock\Elements\ElementClothesTable;

// 1. Table: получаем данные
$collection = ElementClothesTable::getList()->fetchCollection();

// 2. Collection: работаем с набором
foreach ($collection as $element)
{
    // 3. Object: меняем каждую запись
    $element->setSort(100);
}

// 4. Collection: сохраняем все изменения
$collection->save();
```

Расширение сгенерированного класса:

```php
// Создаем свой класс на основе сгенерированного
class MyClothesTable extends \Bitrix\Iblock\Elements\ElementClothesTable
{
    public static function getActiveClothes()
    {
        return static::getList([
            'filter' => ['ACTIVE' => 'Y'],
            'order' => ['SORT' => 'ASC']
        ])->fetchCollection();
    }
}
```

## Антипаттерны

### ❌ Правка файла сгенерированного класса
**Почему плохо:** класс создается системой и зависит от настроек инфоблока,
изменения потеряются при перекомпиляции.
**Как надо:** расширять `Element{ApiCode}Table` в своем пространстве имен.

### ❌ Переопределение `getMap()` в наследнике
**Почему плохо:** ORM берет уже скомпилированную карту родительского класса,
поэтому новые поля в карту элемента не попадут.
**Как надо:** добавлять вычисляемое поле как `runtime`-поле в конкретном
запросе.

## Чек-лист

- [ ] Не правится ли файл сгенерированного класса вручную?
- [ ] Расширяется ли класс в своем пространстве имен, а не перекомпиляцией?
- [ ] Не переопределяется ли `getMap()` в наследнике?
- [ ] Используется ли `runtime`-поле для вычисляемых значений?

## Связанные разделы

- @docs/modules/iblocks/architecture/class-maps.md — карты классов.
- @docs/modules/iblocks/storage-versions.md — версии хранения и базовые классы.
- @docs/modules/iblocks/api/elements-create.md — создание элементов.
