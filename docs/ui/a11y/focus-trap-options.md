---
title: "Параметры FocusTrapOptions"
description: "FocusTrapOptions: initialFocus, forceInitialFocus, restoreFocus, looped, isolateOutside, границы startBoundary и endBoundary, preventScroll."
ai_summary: "Конструктор FocusTrap принимает FocusTrapOptions с типами InitialFocus, RestoreFocus и FocusBoundaryTarget. initialFocus по умолчанию true, restoreFocus и looped — true, preventScroll — true, isolateOutside — false. suppressFocusOnRestore нужен для старых виджетов, а outsideExceptionSelectors задает исключения из inert."
tags: [bitrix, ui, a11y, focus, focus-trap, options, javascript]
---

# Параметры FocusTrapOptions

## Описание

Конструктор `FocusTrap` принимает необязательный объект `FocusTrapOptions`. Полный состав объекта нужен, если вы описываете параметры в TypeScript или настраиваете поведение ловушки в нестандартном сценарии.

Значения по умолчанию рассчитаны на модальное окно: начальный фокус на первом элементе, циклический обход `Tab`, возврат фокуса на элемент-инициатор и запрет прокрутки при программном перемещении фокуса.

## Границы

- Покрывает: тип `FocusTrapOptions` и значения по умолчанию всех параметров конструктора `FocusTrap`.
- Не покрывает: подробности `initialFocus`, `restoreFocus`, `inert` и жизненный цикл ловушки.
- Смежное — `@docs/ui/a11y/focus-trap.md`, `@docs/ui/a11y/focus-trap-isolate.md`.

## Как выбрать

- Стандартное модальное окно — оставить значения по умолчанию.
- Возврат фокуса вызывает поведение старого виджета — включить `suppressFocusOnRestore`.
- Фон должен быть изолирован — `isolateOutside: true` и список исключений.

## Параметры

```ts
type FocusTrapOptions = {
    initialFocus?: InitialFocus | InitialFocus[];
    forceInitialFocus?: boolean;
    restoreFocus?: RestoreFocus;
    preventScroll?: boolean;
    suppressFocusOnRestore?: boolean;
    looped?: boolean;
    isolateOutside?: boolean;
    outsideExceptionSelectors?: string[];
    startBoundary?: FocusBoundaryTarget;
    endBoundary?: FocusBoundaryTarget;
};

type InitialFocus = 'first-tabbable' | 'container' | string | boolean | (() => HTMLElement | null);
type RestoreFocus = boolean | string | HTMLElement | (() => HTMLElement | null);
type FocusBoundaryTarget = string | HTMLElement | (() => HTMLElement | null);
```

| Параметр | Тип | Описание |
| --- | --- | --- |
| `initialFocus` | <code>InitialFocus &#124; InitialFocus[]</code> | Определяет, какой элемент получит фокус при активации. Не выполняется, если внутри контейнера уже есть активный элемент. По умолчанию `true` |
| `forceInitialFocus` | `boolean` | Применяет `initialFocus` при активации, даже если один из элементов контейнера уже находится в фокусе. По умолчанию `false` |
| `restoreFocus` | `RestoreFocus` | Определяет, куда вернется фокус при деактивации. По умолчанию `true` |
| `preventScroll` | `boolean` | Запрещает прокрутку страницы при программном перемещении фокуса. По умолчанию `true` |
| `suppressFocusOnRestore` | `boolean` | Временно снимает обработчики `focus` при возврате фокуса. Нужен для старых виджетов, где возврат фокуса вызывает нежелательное поведение |
| `looped` | `boolean` | Включает циклический обход `Tab` от последнего элемента к первому и обратно. По умолчанию `true` |
| `isolateOutside` | `boolean` | Добавляет атрибут `inert` всем элементам за пределами контейнера на время активности ловушки. По умолчанию `false` |
| `outsideExceptionSelectors` | `string[]` | Задает CSS-селекторы элементов вне контейнера, которые не получают `inert` при `isolateOutside: true` |
| `startBoundary` | `FocusBoundaryTarget` | Задает элемент, который получает фокус при нажатии `Shift+Tab` на первом элементе контейнера |
| `endBoundary` | `FocusBoundaryTarget` | Задает элемент, который получает фокус при нажатии `Tab` на последнем элементе контейнера |

## Пример

```js
import { FocusTrap } from 'ui.a11y';

const container = document.querySelector('#dialog');
if (!container)
{
    throw new Error('Dialog container was not found.');
}

const trap = new FocusTrap(container, {
    initialFocus: '#confirm-button',
    looped: true,
    preventScroll: true,
    isolateOutside: true,
});

trap.activate();
```

## Антипаттерны

### ❌ `preventScroll: false` для модального окна

```js
const trap = new FocusTrap(container, { preventScroll: false });
```
**Почему плохо:** при установке фокуса страница под окном прокручивается, и пользователь теряет контекст.
**Как надо:** оставлять `preventScroll` включенным, а прокрутку разрешать точечно через `{ preventScroll: false }` в конкретном вызове.

### ❌ `isolateOutside: true` без исключений

```js
const trap = new FocusTrap(container, { isolateOutside: true });
```
**Почему плохо:** тултипы и выпадающие подсказки поверх окна получают `inert` и перестают быть доступными.
**Как надо:** перечислять такие элементы в `outsideExceptionSelectors`.

## Чек-лист

- [ ] `preventScroll` включен для модального окна?
- [ ] `isolateOutside` сопровождается `outsideExceptionSelectors`?
- [ ] `suppressFocusOnRestore` применен только для старых виджетов?
- [ ] `looped` соответствует ожидаемому обходу `Tab`?
- [ ] Параметры переданы объектом в конструктор, а не меняются после активации?

## Связанные разделы

- @docs/ui/a11y/focus-trap.md — жизненный цикл ловушки.
- @docs/ui/a11y/focus-trap-initial-focus.md — значения `initialFocus` и границы.
- @docs/ui/a11y/focus-trap-restore-focus.md — значения `restoreFocus`.
- @docs/ui/a11y/focus-trap-isolate.md — `inert` и исключения.
