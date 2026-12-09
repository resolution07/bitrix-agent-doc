---
title: "Диалог с флажками ui.dialogs.checkbox-list"
description: "Окно CheckboxList: подключение расширения с зависимостями, обязательные categories и options, метод show и повторное открытие с destroyPopupAfterClose."
ai_summary: "ui.dialogs.checkbox-list создает модальное окно со списком флажков. Конструктору нужны массивы categories и options, выбор отдает событие onApply. Кнопки Применить и Отменить удаляют окно, поэтому для повторного открытия задают params.destroyPopupAfterClose: false."
tags: [bitrix, ui, dialogs, checkbox-list, javascript]
---

# Диалог с флажками ui.dialogs.checkbox-list

## Описание

Диалог с флажками — модальное окно со списком вариантов, в котором пользователь отмечает нужные флажками и нажимает кнопку «Применить». Варианты можно сгруппировать по категориям, а категории — по разделам, которые пользователь включает и выключает в шапке окна.

В продукте в таком окне выбирают колонки таблицы `main.ui.grid`, поля фильтра `main.ui.filter` и поля карточки канбана CRM.

Окно создает класс `CheckboxList` из расширения `ui.dialogs.checkbox-list`. Расширение показывает варианты, ведет поиск и сообщает, какие флажки отмечены. Сохраняет выбор разработчик — в обработчике события `onApply`. Вне модульного JavaScript класс доступен как `BX.UI.CheckboxList`.

## Границы

- Покрывает: расширение `ui.dialogs.checkbox-list`, класс `CheckboxList`, обязательные `categories` и `options`, `events.onApply`, `show()`, `destroyPopupAfterClose`.
- Не покрывает: структуру вариантов и разделов, события и методы окна.
- Смежное — `@docs/ui/dialogs/checkbox-list-options.md`; события — `@docs/ui/dialogs/checkbox-list-events.md`.

## Как выбрать

- Окно открывается повторно — `params.destroyPopupAfterClose: false` или новый экземпляр; однократно — значения по умолчанию.

## Параметры

Обязательные параметры конструктора:

- `categories` — массив категорий, то есть групп вариантов с заголовком.
- `options` — массив вариантов, то есть флажков в окне.

Если `categories` или `options` не массив, конструктор выбрасывает исключение `Error`. Параметр `params.useSectioning: false` отключает эту проверку вместе с категориями.

Обработчики передают в параметре `events`. Конструктор создаст окно и без него, но без обработчика `onApply` выбор пользователя никуда не попадет.

По умолчанию кнопки «Применить» и «Отменить» удаляют окно, а не закрывают его, поэтому метод `show()` у того же экземпляра окно повторно не откроет. Чтобы открывать окно несколько раз, создавайте новый экземпляр или передайте `params.destroyPopupAfterClose: false`. Крестик в шапке, `Esc` и щелчок вне окна закрывают окно, а не удаляют его.

## Пример

```php
\Bitrix\Main\UI\Extension::load(['ui.dialogs.checkbox-list', 'ui.buttons']);
```

```js
import { CheckboxList } from 'ui.dialogs.checkbox-list';

const dialog = new CheckboxList({
    lang: {
        title: 'Колонки списка документов',
    },
    categories: [
        { key: 'main', title: 'Основные' },
        { key: 'extra', title: 'Дополнительные' },
    ],
    options: [
        { id: 'NUMBER', title: 'Номер', categoryKey: 'main', value: true, defaultValue: true },
        { id: 'DATE', title: 'Дата', categoryKey: 'main', value: true, defaultValue: true },
        { id: 'STATUS', title: 'Статус', categoryKey: 'main', value: true, defaultValue: true },
        { id: 'TYPE', title: 'Тип документа', categoryKey: 'extra', value: false, defaultValue: false },
        { id: 'PRIORITY', title: 'Приоритет', categoryKey: 'extra', value: false, defaultValue: false },
    ],
    events: {
        onApply: (event) => {
            console.log(event.getData().fields);
            // ['NUMBER', 'DATE', 'STATUS'], если пользователь ничего не менял
        },
    },
});

dialog.show();
```

Повторное открытие одного экземпляра:

```js
const dialog = new CheckboxList({
    categories,
    options,
    params: {
        destroyPopupAfterClose: false,
    },
    events: {
        onApply: (event) => saveSelectedColumns(event.getData().fields),
    },
});

document.getElementById('columns-button').addEventListener('click', () => {
    dialog.show();
});
```

## Антипаттерны

### ❌ Повторный `show()` без `destroyPopupAfterClose`
```js
// ПЛОХО
dialog.show();
// пользователь нажал «Применить»
dialog.show();
```
**Почему плохо:** кнопки по умолчанию удаляют окно, поэтому второй вызов ничего не покажет.
**Как надо:** задавать `params: { destroyPopupAfterClose: false }` или создавать новый экземпляр.

### ❌ Окно без загрузки `ui.buttons`
```php
// ПЛОХО
\Bitrix\Main\UI\Extension::load('ui.dialogs.checkbox-list');
```
**Почему плохо:** кнопки оформлены стилями `ui.buttons`, но это расширение не входит в зависимости, поэтому кнопки останутся без оформления.
**Как надо:** загружать оба расширения: `['ui.dialogs.checkbox-list', 'ui.buttons']`.

## Чек-лист

- [ ] `categories` и `options` переданы массивами?
- [ ] Загружены оба расширения: `ui.dialogs.checkbox-list` и `ui.buttons`?
- [ ] Для повторного открытия задан `params.destroyPopupAfterClose: false`?
- [ ] Обработчик `onApply` сохраняет выбор пользователя?
- [ ] Без категорий используется `params.useSectioning: false`?

## Связанные разделы

- @docs/ui/dialogs/checkbox-list-options.md — варианты, категории и разделы.
- @docs/ui/dialogs/checkbox-list-events.md — события, методы и нижняя панель.
- @docs/ui/main/grid.md — таблица, колонки которой выбирают в окне.
