---
title: "Параметры FocusZoneOptions"
description: "FocusZoneOptions: bindKeys, focusOutBehavior, focusInStrategy, activeDescendantControl, preventScroll, tabbableOnly и свои обработчики."
ai_summary: "FocusZoneOptions задает клавиши навигации, поведение на краях, начальный элемент, модель активного потомка и правила отбора элементов. bindKeys по умолчанию ArrowVertical и HomeAndEnd, focusOutBehavior — stop, focusInStrategy — previous, tabbableOnly — false. Параметры activeDescendantControl и onActiveDescendantChanged включают режим активного потомка."
tags: [bitrix, ui, a11y, focus, focus-zone, options, javascript]
---

# Параметры FocusZoneOptions

## Описание

Конструктор `FocusZone` принимает необязательный объект `FocusZoneOptions`. Используйте параметры, чтобы выбрать клавиши навигации, поведение на краях списка и начальный элемент. Отдельные параметры задают модель активного потомка и правила отбора элементов.

## Границы

- Покрывает: тип `FocusZoneOptions` и значения по умолчанию его параметров.
- Не покрывает: константы `FocusKeys`, поведение зоны на краях, свою навигацию.
- Смежное — `@docs/ui/a11y/focus-zone.md`, `@docs/ui/a11y/focus-zone-keys.md`.

## Как выбрать

- Нужны программно фокусируемые элементы — `tabbableOnly: false`.
- Нужны только элементы из перехода по `Tab` — `tabbableOnly: true`.
- Нужен режим активного потомка — задать `activeDescendantControl`.

## Параметры

```ts
type FocusZoneOptions = {
    bindKeys?: number;
    focusOutBehavior?: 'stop' | 'wrap';
    focusInStrategy?: 'first' | 'closest' | 'previous' | 'initial' | ((previousFocusedElement: Element) => HTMLElement | null);
    activeDescendantControl?: HTMLElement;
    onActiveDescendantChanged?: (
        newActiveDescendant: HTMLElement | null,
        previousActiveDescendant: HTMLElement | null,
        directlyActivated: boolean,
    ) => void;
    getNextFocusable?: (
        direction: FocusZoneDirection,
        from: Element | null,
        event: KeyboardEvent,
    ) => HTMLElement | null;
    focusableElementFilter?: (element: HTMLElement) => boolean;
    preventScroll?: boolean;
    ignoreHoverEvents?: boolean;
    tabbableOnly?: boolean;
};

type FocusZoneDirection = 'previous' | 'next' | 'start' | 'end';
```

#|
|| **Параметр** | **Тип** | **Описание** ||
|| `bindKeys` | `number` | Задает клавиши навигации через `FocusKeys`. По умолчанию используются <code>FocusKeys.ArrowVertical &#124; FocusKeys.HomeAndEnd</code> ||
|| `focusOutBehavior` | <code>'stop' &#124; 'wrap'</code> | Определяет поведение на первом и последнем элементе. По умолчанию — `'stop'` ||
|| `focusInStrategy` | <code>string &#124; function</code> | Определяет начальный элемент при входе фокуса в контейнер. По умолчанию — `'previous'` ||
|| `activeDescendantControl` | `HTMLElement` | Задает управляющий элемент, на котором остается DOM-фокус. Активный потомок передается через `aria-activedescendant` ||
|| `onActiveDescendantChanged` | `function` | Вызывается при изменении активного потомка. Получает новый элемент, предыдущий элемент и `directlyActivated` ||
|| `getNextFocusable` | `function` | Возвращает следующий элемент для своей навигации ||
|| `focusableElementFilter` | `function` | Исключает элементы из управления зоной ||
|| `preventScroll` | `boolean` | Передается в `focus()` и управляет прокруткой при перемещении фокуса. По умолчанию — `false` ||
|| `ignoreHoverEvents` | `boolean` | Отключает изменение активного потомка при наведении мыши. Используется только с `activeDescendantControl`. По умолчанию — `false` ||
|| `tabbableOnly` | `boolean` | Ограничивает набор элементов теми, которые доступны через `Tab`. По умолчанию — `false` ||
|#

## Пример

```js
import { FocusZone } from 'ui.a11y';

const list = document.querySelector('#recent-items');
if (!list)
{
    throw new Error('Recent items list was not found.');
}

const focusZone = new FocusZone(list, {
    focusInStrategy: 'first',
    tabbableOnly: true,
    preventScroll: true,
});

focusZone.activate();
```

## Антипаттерны

### ❌ `activeDescendantControl` без уникальных `id` у элементов

```html
<input id="city-input">
<div id="city-listbox"><div>Москва</div></div>
```
**Почему плохо:** `aria-activedescendant` ссылается на `id`, и без него скринридер не определит активный пункт.
**Как надо:** задавать уникальные `id` всем элементам, которые могут стать активным потомком.

### ❌ `tabbableOnly: true` для списка с `tabindex="-1"`

```js
const zone = new FocusZone(list, { tabbableOnly: true });
```
**Почему плохо:** элементы с отрицательным `tabindex` выпадут из навигации, и стрелки не будут их достигать.
**Как надо:** оставлять `tabbableOnly: false`, если навигация должна охватывать программно фокусируемые элементы.

## Чек-лист

- [ ] `tabbableOnly` соответствует набору элементов списка?
- [ ] `activeDescendantControl` сопровождается уникальными `id` у потомков?
- [ ] `bindKeys` передан числом через константы `FocusKeys`?
- [ ] `preventScroll` задан осознанно для сценария?
- [ ] `getNextFocusable` и `focusableElementFilter` не дублируют друг друга?

## Связанные разделы

- @docs/ui/a11y/focus-zone.md — жизненный цикл зоны.
- @docs/ui/a11y/focus-zone-keys.md — константы `FocusKeys`.
- @docs/ui/a11y/focus-zone-behavior.md — края и начальный элемент.
- @docs/ui/a11y/focus-zone-active-descendant.md — режим активного потомка.
