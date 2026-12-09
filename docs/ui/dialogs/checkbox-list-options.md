---
title: "Варианты, категории и разделы диалога с флажками"
description: "Структура данных CheckboxList: поля варианта id, title, value, defaultValue, categoryKey, locked; категории и разделы, режим без категорий, columnCount и lang."
ai_summary: "Вариант задают id, title, value, defaultValue, categoryKey и locked. Категория ссылается на раздел через sectionKey, раздел включает и выключает свои категории. params.useSectioning: false показывает варианты одним списком, columnCount задает число колонок."
tags: [bitrix, ui, dialogs, checkbox-list, javascript]
---

# Варианты, категории и разделы диалога с флажками

## Описание

Содержимое окна задают три массива, связанные ключами: `options` — варианты, каждый ссылается на категорию полем `categoryKey`; `categories` — категории, каждая может ссылаться на раздел полем `sectionKey`; `sections` — необязательный верхний уровень группировки.

Раздел — переключатель в шапке окна, который показывает или скрывает свои категории: например, один раздел объединяет поля самого документа, другой — поля связанных объектов.

Чтобы показать варианты одним списком без заголовков групп, передайте `params.useSectioning: false`. Окно не читает `categoryKey` и не показывает разделы. Массив `sections` в этом режиме не передавайте: окно продолжает проверять по нему, есть ли что показать, и без категорий выбросит ошибку.

## Границы

- Покрывает: поля варианта `id`, `title`, `value`, `defaultValue`, `categoryKey`, `locked`, категории с `sectionKey`, разделы, `useSectioning`, `columnCount`, `lang`.
- Не покрывает: события и методы окна, подключение расширения.
- Смежное — `@docs/ui/dialogs/checkbox-list.md`; события — `@docs/ui/dialogs/checkbox-list-events.md`.

## Как выбрать

- Нужны разделы в шапке — `sections` и `sectionKey` у категорий; нужен один список — `useSectioning: false` без `sections`.

## Параметры

Вариант:

- `id` — идентификатор, который окно возвращает в списке отмеченных. Обязательное поле.
- `title` — подпись флажка; без нее окно показывает `id`.
- `value` — отмечен ли флажок при открытии.
- `defaultValue` — состояние после ссылки «по умолчанию».
- `categoryKey` — ключ категории; вариант без подходящей категории не появится.
- `locked` — запрет на изменение: флажок с иконкой замка. По умолчанию `false`.

Категория: `key`, `title`, `sectionKey`. Раздел: `key`, `title`, `value`.

Вид окна: `columnCount` — число колонок (по умолчанию `4`), `popupOptions`, `lang`.

Заблокированный вариант с `value: true` всегда входит в выбор, а флажок «выбрать все» заблокированные варианты не меняет. Кнопка «Применить» неактивна, пока не отмечен ни один флажок.

## Пример

```js
const dialog = new CheckboxList({
    sections: [
        { key: 'document', title: 'Документ', value: true },
        { key: 'responsible', title: 'Ответственный', value: false },
    ],
    categories: [
        { key: 'main', title: 'Основные', sectionKey: 'document' },
        { key: 'status', title: 'Статус', sectionKey: 'document' },
        { key: 'responsibleMain', title: 'Ответственный', sectionKey: 'responsible' },
    ],
    options: [
        { id: 'NUMBER', title: 'Номер', categoryKey: 'main', value: true, defaultValue: true },
        { id: 'TYPE', title: 'Тип документа', categoryKey: 'main', value: false, defaultValue: false },
        { id: 'STATUS', title: 'Статус', categoryKey: 'status', value: true, defaultValue: true },
        { id: 'PRIORITY', title: 'Приоритет', categoryKey: 'status', value: false, defaultValue: false },
        { id: 'RESPONSIBLE_NAME', title: 'Имя', categoryKey: 'responsibleMain', value: false, defaultValue: false },
    ],
    events: {
        onApply: (event) => saveSelectedColumns(event.getData().fields),
    },
});
```

```js
const dialog = new CheckboxList({
    columnCount: 2,
    options: [
        { id: 'DRAFT', title: 'Черновик', value: true, defaultValue: true },
        { id: 'APPROVAL', title: 'На согласовании', value: true, defaultValue: true },
        { id: 'APPROVED', title: 'Согласован', value: false, defaultValue: false },
        { id: 'ARCHIVED', title: 'В архиве', value: false, defaultValue: false },
    ],
    params: {
        useSectioning: false,
    },
    events: {
        onApply: (event) => applyStatusFilter(event.getData().fields),
    },
});

dialog.show();
```

## Антипаттерны

### ❌ `sections` при `useSectioning: false`
```js
// ПЛОХО
new CheckboxList({ sections, options, params: { useSectioning: false } });
```
**Почему плохо:** без категорий окно все равно проверяет разделы и выбрасывает ошибку.
**Как надо:** не передавать `sections` в режиме одного списка.

### ❌ Категория без `sectionKey` при переданных разделах
```js
// ПЛОХО
sections: [{ key: 'document', title: 'Документ' }],
categories: [{ key: 'main', title: 'Основные' }],
```
**Почему плохо:** категорию без ссылки на существующий раздел окно не показывает — варианты пропадут.
**Как надо:** задавать `sectionKey` каждой категории.

### ❌ `id`, совпадающий у разных вариантов
```js
// ПЛОХО
options: [{ id: 'STATUS' }, { id: 'STATUS' }]
```
**Почему плохо:** выбор возвращается списком идентификаторов, поэтому повторяющийся `id` нельзя различить.
**Как надо:** задавать уникальные `id` в пределах окна.

## Чек-лист

- [ ] Каждый вариант ссылается на существующую категорию через `categoryKey`?
- [ ] У каждой категории задан `sectionKey`, если переданы разделы?
- [ ] Идентификаторы вариантов уникальны в пределах окна?
- [ ] `sections` не передаются при `useSectioning: false`?
- [ ] Заблокированные варианты с `value: true` учтены в выбранном наборе?

## Связанные разделы

- @docs/ui/dialogs/checkbox-list.md — подключение и открытие окна.
- @docs/ui/dialogs/checkbox-list-events.md — события и методы.
