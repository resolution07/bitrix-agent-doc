---
title: "Динамический ORM-объект Highload-блока"
description: "Динамический ORM-объект Highload-блока: compileEntity, getDataClass, наследование DataManager, одиночные и множественные поля в карте."
ai_summary: "compileEntity проверяет описание и строит ORM-карту из ID и полей UF_*. Класс данных наследует DataManager, имя формируется как <NAME>Table, getTableName возвращает TABLE_NAME. Множественное поле доступно массивом и выражением _SINGLE."
tags: [bitrix, highloadblock, orm, compileentity, dataclass, datamanager]
---

# Динамический ORM-объект Highload-блока

## Описание

Метод `HighloadBlockTable::compileEntity()` принимает описание блока, его
идентификатор или имя. Метод проверяет описание, создает ORM-карту из системного
поля `ID` и пользовательских полей, затем возвращает объект
`Bitrix\Main\ORM\Entity`.

Класс данных наследует `Bitrix\Highloadblock\DataManager`. Его имя формируется
по шаблону `\<NAME>Table` в глобальном пространстве имен, а метод
`getTableName()` возвращает значение `TABLE_NAME` из описания блока.

Каждому блоку соответствует идентификатор пользовательских полей вида
`HLBLOCK_<ID>`. Например, для блока с идентификатором `7` модуль использует
значение `HLBLOCK_7`. По этому ключу менеджер пользовательских полей получает
карту `UF_*`, которую `compileEntity()` добавляет к ORM-объекту записей.

Таблица записей появляется вместе с блоком. Сначала она содержит только
автоматически создаваемое поле `ID`. При добавлении пользовательского поля
модуль добавляет колонку с именем поля и типом хранения, соответствующим типу
пользовательского поля.

Одиночное поле становится скалярным полем ORM-объекта. Для множественного поля
модуль создает дополнительное хранилище значений: каждая строка связывает `ID`
основной записи с одним значением. В ORM-карте множественное поле доступно как
массив, а выражение с окончанием `_SINGLE` позволяет обращаться к отдельным
значениям через связь со вспомогательным объектом.

## Границы

- Покрывает: `compileEntity()`, `getDataClass()`, наследование `DataManager`, имя `<NAME>Table`, `TABLE_NAME`, `HLBLOCK_<ID>`, множественные поля и `_SINGLE`.
- Не покрывает: обновление карты после изменения структуры и поля типа `hlblock`.
- Обновление карты — `@docs/modules/highloadblocks/architecture/structure-changes.md`; связи — `@docs/modules/highloadblocks/relations/linkage.md`.

## Параметры

- `compileEntity($block)` — ORM-объект по описанию.
- `compileEntity($block, true)` — пересобрать карту.
- `getDataClass()` — полное имя класса записей.
- `getTableName()` — имя таблицы из `TABLE_NAME`.
- `_REF` — ORM-ссылка для одиночной привязки `hlblock`.
- `_SINGLE` — представление отдельных значений множественного поля.

## Пример

```php
use Bitrix\Highloadblock\HighloadBlockTable;
use Bitrix\Main\Loader;

if (!Loader::includeModule('highloadblock'))
{
    throw new \RuntimeException('Не удалось подключить модуль highloadblock');
}

$highloadBlock = HighloadBlockTable::getById($highloadBlockId)->fetch();

if (!$highloadBlock)
{
    throw new \RuntimeException('Highload-блок не найден');
}

$entity = HighloadBlockTable::compileEntity($highloadBlock);
$dataClass = $entity->getDataClass();
```

## Антипаттерны

### ❌ Независимое изменение основной таблицы и хранилища множественного поля
**Почему плохо:** прямые запросы нарушают согласованность представлений массива и отдельных значений.
**Как надо:** добавлять и изменять записи через динамический класс данных.

### ❌ Компиляция ORM перед каждой операцией
**Почему плохо:** в одном запросе повторный вызов возвращает уже созданный объект. Лишние вызовы не дают нового результата.
**Как надо:** получить класс один раз, если структура не менялась.

## Чек-лист

- [ ] Класс данных наследует `DataManager` и получен через `compileEntity()`?
- [ ] Имя таблицы берется из `getTableName()`, а не задается в коде вручную?
- [ ] Для множественного поля учтено дополнительное хранилище значений?
- [ ] Отдельные значения множественного поля читаются через `_SINGLE`, а не прямым SQL?
- [ ] ORM-карта не пересобирается перед каждой операцией без изменения структуры?

## Связанные разделы

- @docs/modules/highloadblocks/architecture/structure-changes.md — обновление карты.
- @docs/modules/highloadblocks/relations/linkage.md — поля типа `hlblock`.
- @docs/modules/highloadblocks/records/read.md — запросы к классу данных.
- @docs/modules/highloadblocks/architecture/layers.md — слои метаданных.
