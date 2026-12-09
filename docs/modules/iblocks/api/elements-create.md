---
title: "Создание элементов инфоблока через ORM"
description: "Компиляция сущности элементов, createObject и save, привязка к разделу, значения свойств через set и addTo, файлы через PropertyValue."
ai_summary: "Элементы создают через скомпилированный класс Element{API_CODE}Table: compileEntity, createObject, setName, set, addTo, save. Свойства задают по коду в верхнем регистре, файлы — через PropertyValue, множественные значения — через addTo. ElementTable не подходит для свойств."
tags: [bitrix, iblock, elements, create, orm]
---

# Создание элементов инфоблока через ORM

## Описание

ORM позволяет работать с элементами как с полноценными объектами: создавать,
читать, обновлять, удалять и работать со свойствами любого типа.

Сначала компилируют ORM-класс элементов инфоблока один раз в начале скрипта:

```php
// News — значение поля «Символьный код API» из настроек инфоблока
$elementEntity = \Bitrix\Iblock\IblockTable::compileEntity('News');
$elementNewsClass = $elementEntity->getDataClass();
```

В результате получают класс вида `\Bitrix\Iblock\Elements\Element{API_CODE}Table`.
Его используют для элементов и их свойств.

Чтобы добавить элемент, вызывают `createObject()` и указывают `setName()`,
`setCode()`, `setActive()` и значения свойств через `set('CODE', значение)`.
Для привязки к разделу используют `setIblockSectionId()`; раздел должен
существовать — ORM не создает его автоматически.

ORM проверяет обязательные свойства: если забыть заполнить обязательное
свойство, `save()` вернет ошибку «Не заполнено обязательное свойство».

Для множественного свойства используют `addTo()`, который добавляет одно
значение за раз. Чтобы заменить все значения, сначала вызывают
`removeAll('TAGS')`, затем `addTo()`.

## Границы

- Покрывает: создание элементов через `compileEntity()`, `createObject()`, `set()`, `addTo()`, `save()`, привязку к разделу и файлы через `PropertyValue`.
- Не покрывает: обновление и удаление элементов, чтение свойств.
- Обновление и удаление — `@docs/modules/iblocks/api/elements-update-delete.md`; чтение — `@docs/modules/iblocks/api/fields-read.md`; карта класса — `@docs/modules/iblocks/architecture/class-maps.md`.

## Как выбрать

- Нужны свойства при создании — скомпилированный `Element{API_CODE}Table`, не `ElementTable`.
- Одно значение свойства — `set()`; несколько — `addTo()`.
- Файловое свойство — `PropertyValue` с `ID` файла и описанием.
- Нужно заменить все значения множественного свойства — `removeAll()`, затем `addTo()`.

## Параметры

- `compileEntity('News')` — компиляция сущности элементов.
- `createObject()` — новый объект элемента.
- `setName()`, `setCode()`, `setActive()` — базовые поля.
- `set('CODE', $value)` — значение одиночного свойства.
- `addTo('CODE', $value)` — значение множественного свойства.
- `setIblockSectionId($sectionId)` — привязка к разделу.
- `save()` — сохранение с объектом результата.

## Пример

```php
$element = $elementNewsClass::createObject()
    ->setName('Обновление системы безопасности')
    ->setCode('security-update')
    ->setActive(true)
    ->set('AUTHOR', 'Ирина Петрова')
;

$result = $element->save();

if (!$result->isSuccess())
{
    foreach ($result->getErrors() as $error)
    {
        echo $error->getMessage() . "\n";
    }
    return;
}

$elementId = $element->getId();
echo "Создана новость c ID={$elementId}";
```

Множественные значения:

```php
$element = $elementNewsClass::createObject()
    ->setName('Новость с тегами')
    ->setCode('news-tags')
    ->addTo('TAGS', 'безопасность')
    ->addTo('TAGS', 'обновление')
    ->addTo('TAGS', '2026')
;

$element->save();
```

## Антипаттерны

### ❌ `ElementTable` для элемента со свойствами
**Почему плохо:** `\Bitrix\Iblock\ElementTable` работает только с базовыми
полями, свойства через `set()` не сохранятся.
**Как надо:** компилировать сущность и использовать
`Element{API_CODE}Table`.

### ❌ `set('PHOTO', 123)` для файлового свойства
**Почему плохо:** ORM ожидает объект, который хранит `ID` файла и описание,
а не число; описание потеряется.
**Как надо:** `set('PHOTO', new PropertyValue($fileId, 'Главное фото'))`.

### ❌ `set()` для множественного свойства
**Почему плохо:** метод перезаписывает значение, а не добавляет его,
поэтому сохранится только последнее.
**Как надо:** `addTo('TAGS', $value)` для каждого значения.

## Чек-лист

- [ ] Скомпилирована ли сущность через `IblockTable::compileEntity()` до создания объекта?
- [ ] Используется ли `Element{API_CODE}Table`, а не `ElementTable`, если есть свойства?
- [ ] Вызывается ли `addTo()` для множественного свойства и `set()` для одиночного?
- [ ] Передается ли `PropertyValue` для файлового свойства?
- [ ] Существует ли раздел, переданный в `setIblockSectionId()`?
- [ ] Проверяется ли результат `save()` через `isSuccess()` и `getErrors()`?

## Связанные разделы

- @docs/modules/iblocks/api/elements-update-delete.md — изменение и удаление.
- @docs/modules/iblocks/api/fields-read.md — чтение элементов и свойств.
- @docs/modules/iblocks/architecture/class-maps.md — карта класса.
