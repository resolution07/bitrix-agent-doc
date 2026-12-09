---
title: "Своя навигация и фильтры FocusZone"
description: "getNextFocusable задает переход в сетке, focusableElementFilter и tabbableOnly исключают элементы, refreshElements обновляет набор."
ai_summary: "getNextFocusable получает направление previous, next, start, end, текущий элемент и событие клавиатуры. Если функция вернула null, используется стандартная линейная навигация. focusableElementFilter исключает элементы, tabbableOnly ограничивает набор элементами с tabindex >= 0. refreshElements обновляет состав после перерисовки."
tags: [bitrix, ui, a11y, focus, focus-zone, custom-navigation, javascript]
---

# Своя навигация и фильтры FocusZone

## Описание

Параметр `getNextFocusable` задает функцию, которая выбирает следующий элемент. Используйте его для сеток и сложных виджетов, где линейного перехода недостаточно.

Функция получает направление, текущий элемент и событие клавиатуры. Если функция возвращает `null`, `FocusZone` использует стандартную линейную навигацию. Отдельное значение для остановки перехода не предусмотрено. Значение `direction` принимает один из вариантов: `'previous'`, `'next'`, `'start'`, `'end'`.

## Границы

- Покрывает: `getNextFocusable()`, `focusableElementFilter()`, `tabbableOnly` и `refreshElements()`.
- Не покрывает: константы `FocusKeys`, поведение на краях и при входе фокуса.
- Смежное — `@docs/ui/a11y/focus-zone.md`, `@docs/ui/a11y/interactivity-checker.md`.

## Как выбрать

- Навигация линейная — оставить стандартное поведение, `getNextFocusable` не нужен.
- Навигация по сетке — задать `getNextFocusable` с расчетом координат.
- Часть элементов не участвует — исключить их через `focusableElementFilter`.

## Параметры

- `getNextFocusable(direction, from, event)` — возвращает `HTMLElement | null`.
- `focusableElementFilter(element)` — верните `false`, чтобы элемент не участвовал в навигации.
- `tabbableOnly` — `boolean`, по умолчанию `false`. Если `true`, зона управляет только элементами с `tabindex` больше или равным `0`.
- `refreshElements()` — обновляет набор элементов после изменения состава контейнера.

По умолчанию `FocusZone` учитывает все фокусируемые элементы, включая элементы с `tabindex="-1"`. Элемент с `tabindex="-1"` можно сфокусировать программно, но обычный переход по клавише `Tab` пропускает такой элемент.

## Пример

Навигация по сетке календаря:

```js
import { FocusZone, FocusKeys } from 'ui.a11y';

const grid = document.querySelector('#calendar-grid');
if (!grid)
{
    throw new Error('Calendar grid was not found.');
}

const focusZone = new FocusZone(grid, {
    bindKeys: FocusKeys.ArrowAll | FocusKeys.HomeAndEnd,
    getNextFocusable(direction, from, event) {
        const currentCell = from?.closest('[data-row][data-column]');
        if (!currentCell)
        {
            return null;
        }

        let row = Number(currentCell.dataset.row);
        let column = Number(currentCell.dataset.column);

        switch (event.key)
        {
            case 'ArrowRight':
                column += 1;
                break;
            case 'ArrowLeft':
                column -= 1;
                break;
            case 'ArrowDown':
                row += 1;
                break;
            case 'ArrowUp':
                row -= 1;
                break;
            default:
                return null;
        }

        return grid.querySelector(`[data-row="${row}"][data-column="${column}"]`);
    },
});

focusZone.activate();
```

Исключение отключенных действий:

```js
import { FocusZone } from 'ui.a11y';

const actions = document.querySelector('#actions-list');
if (!actions)
{
    throw new Error('Actions list was not found.');
}

const focusZone = new FocusZone(actions, {
    focusableElementFilter: (element) => element.dataset.disabledAction !== 'true',
});

focusZone.activate();
```

## Антипаттерны

### ❌ Возврат `null` как попытка остановить навигацию

```js
getNextFocusable() {
    return null;
}
```
**Почему плохо:** `null` означает переход к стандартной линейной навигации, а не запрет перехода.
**Как надо:** исключать элемент через `focusableElementFilter` или возвращать допустимый элемент.

### ❌ Учет невидимых ячеек в сетке

```js
return grid.querySelector(`[data-row="${row}"][data-column="${column}"]`);
```
**Почему плохо:** фокус уходит в скрытую или пустую ячейку, и навигация выглядит сломанной.
**Как надо:** проверять существование и фокусируемость найденного элемента через `InteractivityChecker`.

## Чек-лист

- [ ] `getNextFocusable()` возвращает элемент или `null`, а не бросает исключение?
- [ ] При `null` учтено, что включается стандартная линейная навигация?
- [ ] Возвращаемый элемент проверен на существование и фокусируемость?
- [ ] `focusableElementFilter` возвращает `false` для исключаемых элементов?
- [ ] `refreshElements()` вызывается после изменения состава контейнера?

## Связанные разделы

- @docs/ui/a11y/focus-zone.md — жизненный цикл зоны.
- @docs/ui/a11y/focus-zone-options.md — параметры `FocusZoneOptions`.
- @docs/ui/a11y/interactivity-checker.md — проверки перед перемещением фокуса.
