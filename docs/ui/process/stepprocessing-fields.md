---
title: "Поля параметров запуска ui.stepprocessing"
description: "optionsFields в ui.stepprocessing: типы checkbox, select, radio, text, file, поля name, type, title, value, obligatory, list, multiple и sessionStorage."
ai_summary: "optionsFields добавляет в диалог поля перед запуском. Описание содержит name и type (checkbox, select, radio, text, file), а также title, value, obligatory, emptyMessage, list, multiple, size, textSize, textLine. Значения checkbox, select и radio сохраняются в sessionStorage; text и file — нет. Набор полей можно задать только при создании процесса."
tags: [bitrix, ui, stepprocessing, javascript, fields, dialog]
---

# Поля параметров запуска ui.stepprocessing

## Описание

Параметр `optionsFields` добавляет в диалог поля, которые пользователь заполняет перед нажатием кнопки запуска. Заполненные значения расширение добавляет в каждый запрос шага под именем поля. Поля выводятся под вводным текстом в порядке описания, а кнопка запуска остается на месте.

Поля задают объектом, где ключ — имя поля, либо массивом описаний. Расширение принимает оба формата и пропускает описания без полей `name` и `type`.

## Границы

- Покрывает: `optionsFields`, типы `checkbox`, `select`, `radio`, `text`, `file`, поля `name`, `type`, `title`, `value`, `obligatory`, `list`, `multiple` и `sessionStorage`.
- Не покрывает: параметры процесса и подписи диалога.
- Смежное — `@docs/ui/process/stepprocessing.md`; `@docs/ui/process/stepprocessing-options.md`.

## Как выбрать

- Нужен выбор одного значения из списка — `select` или `radio`.
- Нужно несколько значений — `select` с `multiple`.
- Нужен один флажок — `checkbox` без `list`.
- Нужен файл — `file` с `obligatory` и `emptyMessage`.

## Параметры

| Поле описания | Описание |
| --- | --- |
| `name` | Имя поля в запросе. Обязательное |
| `type` | `checkbox`, `select`, `radio`, `text` или `file`. Обязательное |
| `title` | Подпись поля в диалоге |
| `value` | Начальное значение |
| `obligatory` | Требует заполнить поле перед запуском. По умолчанию `false` |
| `emptyMessage` | Текст предупреждения о незаполненном поле; для `file` — «Обязательно укажите файл для загрузки» |
| `list` | Варианты для `select` и `radio`: ключ — значение, значение — подпись |
| `multiple` | Несколько вариантов в `select`; `true` или `Y` |
| `size` | Число видимых строк `select`, только вместе с `multiple` |
| `textSize` / `textLine` | Столбцы и строки поля `text`. По умолчанию `50` и `10` |

Значения приходят в запрос по-разному: `checkbox` — строка `Y` или `N`; `select` с `multiple` — массив в поле `имя[]`; `radio` — значение выбранного варианта; `text` — содержимое многострочного поля; `file` — файл в теле запроса. Идентификатор поля расширение задает само.

Поле с `obligatory` проверяется при нажатии запуска: незаполненное поле получает предупреждение и процесс не стартует. Для флажка проверка всегда проходит — снятый флажок считается заполненным со значением `N`.

Значения `checkbox`, `select` и `radio` сохраняются в `sessionStorage` и подставляются при следующем открытии. Содержимое `text` и выбранный файл не сохраняются. Поля видны только до запуска; менять параметры по ходу процесса нельзя.

## Пример

```js
ProcessManager.create({
    id: 'documentExport',
    controller: 'my:content.DocumentExport',
    optionsFields: {
        format: {
            name: 'format',
            type: 'select',
            title: 'Формат файла',
            list: {
                csv: 'CSV',
                excel: 'Excel',
            },
            value: 'csv',
        },
        withDrafts: {
            name: 'withDrafts',
            type: 'checkbox',
            title: 'Включить черновики',
            value: 'N',
        },
        documentList: {
            name: 'documentList',
            type: 'text',
            title: 'Идентификаторы документов, по одному в строке',
            textLine: 5,
        },
    },
    queue: [{ action: 'export' }],
});
```

```js
const process = ProcessManager.get('documentExport');

process.showDialog();
process.getDialog().getOptionField('documentList').setValue(selectedIds.join('\n'));
```

## Антипаттерны

### ❌ addOptionsField() у созданного процесса
```js
// ПЛОХО: новое поле в диалоге не появится
process.addOptionsField({ name: 'format', type: 'select' });
```
**Почему плохо:** набор полей диалога берется только из `optionsFields`; методы `setOptionsFields()` и `addOptionsField()` наполняют внутренний список для `sessionStorage`, но новых полей не создают.
**Как надо:** задавать поля в `optionsFields` при создании процесса.

### ❌ list для checkbox в расчете на несколько вариантов
```js
// ПЛОХО: флажок будет один
optionsFields: { withDrafts: { name: 'withDrafts', type: 'checkbox', list: {...} } }
```
**Почему плохо:** поле типа `checkbox` расширение всегда выводит одним флажком, `list` для него набор вариантов не задает.
**Как надо:** для выбора из нескольких значений использовать `select` или `radio`.

### ❌ getOptionField() до showDialog()
```js
// ПЛОХО: поля еще не созданы
process.getDialog().getOptionField('documentList').setValue(ids);
```
**Почему плохо:** поля создаются вместе с окном, поэтому обращаться к ним нужно после `showDialog()`.
**Как надо:** вызывать `showDialog()`, затем `getOptionField()`.

## Чек-лист

- [ ] Поля заданы в `optionsFields` при создании процесса?
- [ ] У каждого описания есть `name` и `type`?
- [ ] Для нескольких значений используется `select` с `multiple`, а не `checkbox`?
- [ ] `getOptionField()` вызывается после `showDialog()`?
- [ ] Обязательные поля помечены `obligatory` с текстом `emptyMessage`?

## Связанные разделы

- @docs/ui/process/stepprocessing.md — обзор и запуск.
- @docs/ui/process/stepprocessing-options.md — параметры процесса.
- @docs/ui/process/stepprocessing-messages.md — подписи диалога.
