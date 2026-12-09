---
title: "Получение, переименование и локализация блока"
description: "getList с LANG_NAME и FIELDS_COUNT, update NAME и TABLE_NAME, HighloadBlockLangTable и ограничения переименования."
ai_summary: "getById возвращает описание, getList позволяет выбрать FIELDS_COUNT и LANG.NAME. update меняет NAME и TABLE_NAME, переименовывая таблицу и хранилища множественных полей. Локализованные названия хранит HighloadBlockLangTable по ключу ID и LID."
tags: [bitrix, highloadblock, manage, update, rename, localization]
---

# Получение, переименование и локализация блока

## Описание

Если известен идентификатор, используйте `getById()`. Метод `fetch()` возвращает
массив описания или `false`. Для поиска по имени, таблице или другим полям
используйте `getList()`. Поле `FIELDS_COUNT` содержит вычисляемое количество
пользовательских полей блока, а `LANG_NAME` — название для текущего языка,
если оно настроено.

Метод `update()` принимает идентификатор блока и изменяемые поля. Изменение
`NAME` влияет на имя динамического ORM-класса при следующей компиляции.
Изменение `TABLE_NAME` переименовывает таблицу записей и дополнительные
хранилища множественных полей.

После переименования завершите текущий сценарий изменения структуры. В следующем
запросе получите описание блока заново и вызовите `compileEntity()` без второго
аргумента. Такой порядок исключает одновременную работу с классами, созданными
по старому и новому описанию.

`HighloadBlockLangTable` хранит название блока для каждого языка. Запись
определяется составным ключом: `ID` блока и `LID` языка. Поле `LID` содержит
не более двух символов, а `NAME` — не более 100. Локализованное название
используется в административном интерфейсе, значение `NAME` в описании блока
при этом не меняется.

## Границы

- Покрывает: `getById()`, `getList()` с `FIELDS_COUNT` и `LANG_NAME`, `update()` для `NAME` и `TABLE_NAME`, `HighloadBlockLangTable`.
- Не покрывает: создание блока и обновление ORM-карты после переименования.
- Создание блока — `@docs/modules/highloadblocks/manage/create-block.md`; новый запрос — `@docs/modules/highloadblocks/architecture/structure-changes.md`.

## Параметры

- `getList(['select' => ['ID', 'NAME', 'TABLE_NAME', 'FIELDS_COUNT', 'LANG_NAME' => 'LANG.NAME']])`.
- `update($id, ['NAME' => ..., 'TABLE_NAME' => ...])`.
- `HighloadBlockLangTable::getByPrimary(['ID' => ..., 'LID' => ...])`.
- `LID` — идентификатор языка, до двух символов.
- `NAME` — локализованное название, до 100 символов.

## Пример

```php
use Bitrix\Highloadblock\HighloadBlockTable;

$highloadBlocks = HighloadBlockTable::getList([
    'select' => [
        'ID',
        'NAME',
        'TABLE_NAME',
        'FIELDS_COUNT',
        'LANG_NAME' => 'LANG.NAME',
    ],
    'order' => ['NAME' => 'ASC'],
])->fetchAll();
```

```php
$result = HighloadBlockTable::update($highloadBlockId, [
    'NAME' => 'CatalogColor',
    'TABLE_NAME' => 'catalog_color',
]);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Параллельное переименование одного блока
**Почему плохо:** метод меняет описание и таблицы поэтапно. При ошибке часть изменений может сохраниться.
**Как надо:** выполнять изменение в одном процессе и предусмотреть восстановление.

### ❌ Использование `LANG.NAME` вместо `NAME` в коде
**Почему плохо:** локализованное название не участвует в формировании класса и таблицы. Оно предназначено для интерфейса.
**Как надо:** различать `NAME` описания и `LANG_NAME` представления.

## Чек-лист

- [ ] После изменения `TABLE_NAME` таблица и хранилища множественных полей переименованы?
- [ ] После переименования структура перечитывается в новом запросе?
- [ ] `LANG_NAME` используется только для интерфейса, а не для класса или таблицы?
- [ ] `LID` содержит не более двух символов, а локализованное `NAME` — не более 100?
- [ ] Изменение блока выполняется в одном процессе без параллельных правок?

## Связанные разделы

- @docs/modules/highloadblocks/manage/create-block.md — создание блока.
- @docs/modules/highloadblocks/architecture/structure-changes.md — новый запрос после переименования.
- @docs/modules/highloadblocks/architecture/layers.md — метаданные.
- @docs/modules/highloadblocks/relations/directory.md — зависимость справочника от `TABLE_NAME`.
