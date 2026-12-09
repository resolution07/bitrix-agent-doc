---
title: "Основные точки входа в API Highload-блоков"
description: "HighloadBlockTable, compileEntity, getDataClass и работа с записями, права и компоненты в одном сценарии."
ai_summary: "HighloadBlockTable получает и изменяет описания блоков. compileEntity возвращает ORM-описание, getDataClass — имя динамического класса. Прямой вызов класса не проверяет права, события записей настраиваются через ORM, вывод — компонентами highloadblock.list и view."
tags: [bitrix, highloadblock, api, compileentity, dataclass, components]
---

# Основные точки входа в API Highload-блоков

## Описание

Перед обращением к API подключите модуль `highloadblock`. Основные задачи
распределены между несколькими объектами:

- `Bitrix\Highloadblock\HighloadBlockTable` получает и изменяет описания блоков;
- `HighloadBlockTable::compileEntity()` возвращает ORM-описание таблицы;
- `getDataClass()` возвращает имя динамического класса данных;
- методы динамического класса выполняют операции с записями.

Прямой вызов динамического ORM-класса не проверяет права текущего пользователя
автоматически. Перед чтением или изменением записей определите пользователя
и проверьте разрешенную операцию на уровне приложения.

Для реакции на добавление, изменение и удаление записей используйте события
динамического ORM-объекта. Для типового вывода списка и отдельной записи
в публичной части используйте компоненты `bitrix:highloadblock.list` и
`bitrix:highloadblock.view`.

## Границы

- Покрывает: `HighloadBlockTable`, `compileEntity()`, `getDataClass()`, операции динамического класса, `HighloadBlockRightsTable::getOperationsName()`, компоненты списка и просмотра.
- Не покрывает: проверку прав перед ORM-вызовом и устройство динамического класса.
- Права — `@docs/modules/highloadblocks/events/access.md`; динамический класс — `@docs/modules/highloadblocks/architecture/dynamic-entity.md`.

## Параметры

- `HighloadBlockTable::getById($id)` — описание блока.
- `HighloadBlockTable::compileEntity($block)` — `Bitrix\Main\ORM\Entity`.
- `Entity::getDataClass()` — полное имя класса записей.
- `$dataClass::getList()`, `add()`, `update()`, `delete()` — операции с записями.
- `HighloadBlockRightsTable::getOperationsName()` — разрешенные операции.
- `bitrix:highloadblock.list`, `bitrix:highloadblock.view` — вывод данных.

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

$record = $dataClass::getList([
    'select' => ['ID', 'UF_NAME'],
    'order' => ['ID' => 'ASC'],
    'limit' => 1,
])->fetch();
```

`fetch()` вернет массив первой найденной записи или `false`, если записей нет.
Поле `UF_NAME` должно существовать в выбранном блоке.

## Антипаттерны

### ❌ Работа с записями без проверки прав
**Почему плохо:** динамический класс не применяет правила доступа блока. Любой код с именем класса читает и меняет данные.
**Как надо:** проверять `hl_element_read`, `hl_element_write` или `hl_element_delete` до вызова ORM.

### ❌ Обращение к таблице блока напрямую
**Почему плохо:** обход ORM теряет события, проверку пользовательских полей и синхронизацию множественных значений.
**Как надо:** использовать динамический класс данных.

## Чек-лист

- [ ] Модуль `highloadblock` подключен до обращения к API?
- [ ] Перед чтением или изменением записей проверена операция `hl_element_*`?
- [ ] Для работы с записями используется динамический класс, а не таблица блока напрямую?
- [ ] События записей настраиваются на динамическом ORM-объекте?
- [ ] Для типового вывода используются компоненты `bitrix:highloadblock.list` и `bitrix:highloadblock.view`?

## Связанные разделы

- @docs/modules/highloadblocks/records/read.md — чтение записей.
- @docs/modules/highloadblocks/events/access.md — проверка прав.
- @docs/modules/highloadblocks/components/list.md — компонент списка.
- @docs/modules/highloadblocks/architecture/dynamic-entity.md — динамический ORM-объект.
