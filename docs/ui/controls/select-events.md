---
title: "Событие update и управление списком ui.select"
description: "Событие update в ui.select, getTarget и unsubscribe, методы showMenu, hideMenu, isMenuShown, клавиши Space, ArrowDown, Enter, Esc, popupParams и свои стили."
ai_summary: "Select вызывает одно событие update со значением выбранного варианта при закрытии списка и при setValue с известным значением. Событие приходит на каждое закрытие, поэтому сравнивайте значение с предыдущим. showMenu(), hideMenu() и isMenuShown() управляют открытием, popupParams настраивает окно, но ширину задают через containerClassname."
tags: [bitrix, ui, select, javascript, events, keyboard]
---

# Событие update и управление списком ui.select

## Описание

Класс `Select` наследует `EventEmitter` из `main.core.events` и вызывает одно событие в пространстве имен `BX.UI.Select`. Открытием списка из кода управляют три метода, а внешний вид окна настраивает `popupParams`.

## Границы

- Покрывает: событие `update`, `getTarget()`, `unsubscribe()`, методы `showMenu()`, `hideMenu()`, `isMenuShown()`, клавиши и `popupParams`.
- Не покрывает: создание списка и его параметры, поиск и работу со значением.
- Смежное — `@docs/ui/controls/select.md`, `@docs/ui/controls/select-search.md`.

## Как выбрать

- Нужен запрос по выбору — сравнивайте новое значение с предыдущим, иначе запрос повторится.

## Параметры

| Событие | Данные | Когда срабатывает |
| --- | --- | --- |
| `update` | Значение `value` выбранного варианта | При закрытии списка с выбранным вариантом и при вызове `setValue()` с известным значением |

- `getTarget()` — возвращает экземпляр `Select`, в котором произошел выбор: так один обработчик различает несколько списков.
- `unsubscribe('update', handler)` — отписывает обработчик; передайте ту же функцию, что и в `subscribe()`.
- `showMenu()` — открывает список; при первом вызове создает меню, при следующих переиспользует.
- `hideMenu()` — закрывает список и подставляет в поле подпись выбранного варианта.
- `isMenuShown()` — возвращает `true`, если список открыт.

Клавиши: `Space` открывает закрытый список (если список открыт и включен поиск, пробел попадает в поле); `ArrowDown` и `ArrowUp` переводят подсветку и прокручивают список; `Enter` выбирает подсвеченный вариант и закрывает список; `Esc` закрывает список, не меняя выбор.

`popupParams` принимает объект `PopupOptions` и передается двум окнам: списку вариантов и окну с сообщением о пустом результате. Ширину в нем не задавайте: компонент открывает список по ширине поля. Обработчик `events.onAfterClose` вызывается последним и один раз, когда закрыты оба окна.

Компонент собирает контейнер из классов `ui-select`, `ui-ctl`, `ui-ctl-after-icon`, `ui-ctl-dropdown` и добавляет `containerClassname`. Пока список открыт, контейнер получает модификатор `--open`. Меню открывается с классом `select-menu-popup`; пункт получает `ui-select__menu-item` и `menu-popup-no-icon`, подсвеченный — еще и `menu-popup-item-open`.

## Пример

```js
import { Select } from 'ui.select';

const select = new Select({
    options: documentTypes,
});

select.subscribe('update', (event) => {
    const documentType = event.getData();

    loadTemplates(documentType);
});

select.renderTo(document.getElementById('document-type'));
```

```js
// Список select создан в предыдущем примере
let currentValue = select.getValue();

select.subscribe('update', (event) => {
    const value = event.getData();

    if (value === currentValue)
    {
        return;
    }

    currentValue = value;
    loadTemplates(value);
});
```

```js
document.getElementById('choose-type').addEventListener('click', () => {
    if (select.isMenuShown())
    {
        select.hideMenu();
    }
    else
    {
        select.showMenu();
    }
});
```

```css
.select-menu-popup .ui-select__menu-item {
    font-weight: 600;
}
```

## Антипаттерны

### ❌ Запрос в обработчике update без сравнения значения
```js
// ПЛОХО: запрос уйдет и при повторном закрытии без смены выбора
select.subscribe('update', (event) => {
    loadTemplates(event.getData());
});
```
**Почему плохо:** пока вариант выбран, событие приходит на каждое закрытие списка, в том числе когда пользователь открыл и закрыл его, не меняя выбор; запросы дублируются.
**Как надо:** сравнивать новое значение с предыдущим, как во втором примере.

### ❌ Ширина списка в popupParams
```js
// ПЛОХО: ширина не применится
new Select({ options, popupParams: { width: 400 } });
```
**Почему плохо:** компонент открывает список по ширине поля и замеряет ее при первом открытии; ширину задают контейнеру через `containerClassname`.
**Как надо:** передавать `containerClassname` и задавать ширину CSS-правилом.

### ❌ className в popupParams без учета стандартного класса
```js
// ПЛОХО: стандартное оформление меню пропадет
new Select({ options, popupParams: { className: 'my-popup' } });
```
**Почему плохо:** значение `className` заменяет класс `select-menu-popup`, и меню теряет стандартное оформление.
**Как надо:** передавать `className`, только если готовы задать оформление меню полностью.

## Чек-лист

- [ ] В обработчике `update` значение сравнивается с предыдущим?
- [ ] Ширина списка задается через `containerClassname`, а не `popupParams`?
- [ ] `className` в `popupParams` не ломает класс `select-menu-popup`?
- [ ] Для отписки передана та же функция, что и в `subscribe()`?
- [ ] Открытие и закрытие управляются `showMenu()`, `hideMenu()`, `isMenuShown()`?

## Связанные разделы

- @docs/ui/controls/select.md — создание списка.
- @docs/ui/controls/select-search.md — поиск и значение.
- @docs/ui/forms/forms-layout.md — классы `ui-ctl`.
