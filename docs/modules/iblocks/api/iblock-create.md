---
title: "Создание инфоблока через API"
description: "CIBlock::Add: обязательные параметры IBLOCK_TYPE_ID, NAME, LID и API_CODE, настройка простых прав через GROUP_ID и расширенные права."
ai_summary: "Инфоблок создают через CIBlock::Add, передавая тип, название, привязку к сайтам LID и API_CODE для ORM. Права задают массивом GROUP_ID или расширенными классами CIBlockRights, CIBlockSectionRights, CIBlockElementRights. ORM не создает инфоблок полностью."
tags: [bitrix, iblock, ciblock, create, rights]
---

# Создание инфоблока через API

## Описание

ORM не поддерживает полное создание инфоблока. `IblockTable::add()` добавляет
базовую запись в таблицу `b_iblock`, но не привязывает инфоблок к сайту,
не назначает права, не включает SEO-наследование и не гарантирует видимость
в административном разделе.

Чтобы инфоблок работал на сайте, используют классический API. В метод
`CIBlock::Add()` обязательно передают:

- `IBLOCK_TYPE_ID` — идентификатор типа инфоблоков; тип должен существовать;
- `NAME` — название инфоблока;
- `LID` — массив идентификаторов сайтов; без привязки инфоблок не отобразится
  на сайте;
- `API_CODE` — символьный код API, необходимый для дальнейшей работы через
  D7 ORM.

С помощью параметра `GROUP_ID` настраивают простые права доступа: передают
массив из идентификаторов групп и уровней прав. Идентификаторы групп получают
через `\Bitrix\Main\GroupTable` или в разделе *Настройки > Пользователи >
Группы пользователей*. Чтобы назначить простые права в существующем инфоблоке,
используют `CIBlockElement::SetPermission()`.

Расширенные права настраивают классами `CIBlockRights` (инфоблок),
`CIBlockSectionRights` (раздел) и `CIBlockElementRights` (элемент).

## Границы

- Покрывает: `CIBlock::Add()` — обязательные `IBLOCK_TYPE_ID`, `NAME`, `LID`, `API_CODE`, простые права `GROUP_ID` и расширенные классы прав.
- Не покрывает: создание типов инфоблоков и свойств.
- Типы — `@docs/modules/iblocks/api/iblock-types.md`; свойства — `@docs/modules/iblocks/api/properties.md`; инфоблок товаров — `@docs/modules/catalog/products/simple-product.md`.

## Как выбрать

- Нужен инфоблок, видимый на сайте, — `CIBlock::Add()` с `LID`, `API_CODE` и правами.
- Простые права — `GROUP_ID`; расширенные — `CIBlockRights`, `CIBlockSectionRights`, `CIBlockElementRights`.

## Параметры

- `IBLOCK_TYPE_ID` — код существующего типа.
- `NAME`, `CODE` — название и символьный код.
- `API_CODE` — код для генерации ORM-сущности.
- `ACTIVE` — `Y`/`N`.
- `LID` — массив кодов сайтов.
- `GROUP_ID` — массив «группа → уровень прав».
- `CIBlockRights::PUBLIC_READ`, `EDIT_ACCESS` — уровни прав.

## Пример

```php
\Bitrix\Main\Loader::includeModule('iblock');

$iblock = new \CIBlock;

$result = $iblock->Add([
    'IBLOCK_TYPE_ID' => 'mynews',
    'NAME'           => 'Новости моей компании',
    'CODE'           => 'mycompany_news',
    'API_CODE'       => 'News',             // обязательно для объектного ORM
    'ACTIVE'         => 'Y',
    'LID'            => ['s1'],             // привязка к сайту с идентификатором s1
    'GROUP_ID'       => [                   // права доступа
        2  => \CIBlockRights::PUBLIC_READ,  // Все пользователи — чтение
        8  => \CIBlockRights::EDIT_ACCESS,  // Контент-редакторы — запись
    ],
]);

if (!$result)
{
    throw new \Exception($iblock->getLastError()->getMessage());
}

$iblockId = $result;
```

## Антипаттерны

### ❌ Создание инфоблока без `LID`
**Почему плохо:** инфоблок существует, но не привязан к сайту, поэтому
компоненты и страницы его не видят.
**Как надо:** передавать массив кодов сайтов в `LID`.

### ❌ Создание инфоблока без `API_CODE`
**Почему плохо:** не будет сгенерирован класс `Element{ApiCode}Table`,
и работа со свойствами через объектный ORM станет недоступной.
**Как надо:** задавать `API_CODE` сразу при создании.

### ❌ Игнорирование ошибки `Add()`
**Почему плохо:** при неверном `IBLOCK_TYPE_ID` метод вернет `false`,
а последующие операции будут работать с пустым `$iblockId`.
**Как надо:** проверять результат и читать `getLastError()`.

## Чек-лист

- [ ] Переданы ли `LID` и существующий `IBLOCK_TYPE_ID`?
- [ ] Задан ли `API_CODE` при создании?
- [ ] Проверяется ли результат `Add()` и читается ли `getLastError()`?
- [ ] Настроены ли права через `GROUP_ID` или классы `*Rights`?

## Связанные разделы

- @docs/modules/iblocks/api/iblock-types.md — создание типа.
- @docs/modules/iblocks/api/properties.md — свойства инфоблока.
- @docs/modules/catalog/products/simple-product.md — инфоблок товаров.
