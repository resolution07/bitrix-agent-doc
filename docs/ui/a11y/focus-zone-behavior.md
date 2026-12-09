---
title: "Поведение FocusZone на краях и при входе фокуса"
description: "focusOutBehavior задает stop или wrap на краях зоны, focusInStrategy выбирает элемент при входе фокуса: previous, first, closest, initial."
ai_summary: "focusOutBehavior stop оставляет фокус на краю, wrap переводит его с последнего элемента на первый. focusInStrategy previous выбирает ранее активный элемент, first — первый, closest — первый или последний по направлению входа, initial — не выбирает потомка до навигации. Tab всегда позволяет выйти из контейнера."
tags: [bitrix, ui, a11y, focus, focus-zone, keyboard-navigation, javascript]
---

# Поведение FocusZone на краях и при входе фокуса

## Описание

Два параметра определяют, как зона ведет себя при выходе за границы списка и при входе фокуса в контейнер: `focusOutBehavior` и `focusInStrategy`. Оба параметра необязательны и имеют значения по умолчанию, рассчитанные на вертикальное меню.

## Границы

- Покрывает: `focusOutBehavior` со значениями `stop` и `wrap`, `focusInStrategy` со значениями `previous`, `first`, `closest`, `initial`.
- Не покрывает: константы `FocusKeys`, свою навигацию через `getNextFocusable`, параметры зоны целиком.
- Смежное — `@docs/ui/a11y/focus-zone.md`, `@docs/ui/a11y/focus-zone-keys.md`.

## Как выбрать

- Фокус должен оставаться на краю списка — `focusOutBehavior: 'stop'`.
- Нужен циклический переход по стрелкам — `focusOutBehavior: 'wrap'`.
- При входе нужен ранее активный элемент — `focusInStrategy: 'previous'`; первый — `'first'`.

## Параметры

`focusOutBehavior` определяет, что делать на первом и последнем элементе зоны.

#|
|| **Значение** | **Поведение** ||
|| `'stop'` | Фокус остается на текущем элементе. Поведение по умолчанию ||
|| `'wrap'` | Фокус переходит с последнего элемента на первый и с первого на последний ||
|#

`Tab` сохраняет возможность выйти из контейнера. Даже при `focusOutBehavior: 'wrap'` циклический переход применяется к остальным клавишам навигации.

`focusInStrategy` определяет, какой элемент становится текущим, когда фокус входит в контейнер.

#|
|| **Значение** | **Поведение** ||
|| `'previous'` | Выбирает элемент, который был активен раньше. Если такого элемента нет, выбирает первый элемент зоны. Поведение по умолчанию ||
|| `'first'` | Выбирает первый элемент зоны ||
|| `'closest'` | Выбирает первый или последний элемент в зависимости от направления входа в контейнер ||
|| `'initial'` | Не выбирает потомка до навигации пользователя. Используйте только с `activeDescendantControl` ||
|| Функция | Возвращает элемент, который должен стать текущим. Элемент должен входить в набор элементов зоны ||
|#

## Пример

Явный выбор первого элемента при входе в список:

```js
import { FocusZone } from 'ui.a11y';

const list = document.querySelector('#recent-items');
if (!list)
{
    throw new Error('Recent items list was not found.');
}

const focusZone = new FocusZone(list, {
    focusInStrategy: 'first',
});

focusZone.activate();
```

## Антипаттерны

### ❌ `focusInStrategy: 'initial'` без `activeDescendantControl`

```js
const zone = new FocusZone(list, { focusInStrategy: 'initial' });
```
**Почему плохо:** значение рассчитано на модель активного потомка; в обычной зоне потомок не выбирается до навигации и поведение становится неочевидным.
**Как надо:** использовать `'initial'` только вместе с `activeDescendantControl`.

### ❌ Ожидание выхода по `Tab` при перехвате `FocusKeys.Tab`

```js
bindKeys: FocusKeys.Tab | FocusKeys.ArrowVertical
```
**Почему плохо:** если `bindKeys` включает `Tab`, зона обрабатывает клавишу и может замкнуть переход внутри контейнера.
**Как надо:** не добавлять `FocusKeys.Tab`, если пользователь должен свободно покидать зону.

### ❌ Функция `focusInStrategy`, возвращающая элемент вне зоны

```js
focusInStrategy: () => document.querySelector('#outside-button')
```
**Почему плохо:** зона не сможет сделать такой элемент текущим, и навигация начнется с неожиданной позиции.
**Как надо:** возвращать только элемент из набора зоны.

## Чек-лист

- [ ] `focusInStrategy: 'initial'` используется только с `activeDescendantControl`?
- [ ] `bindKeys` не включает `FocusKeys.Tab`, если выход по `Tab` обязателен?
- [ ] Функция `focusInStrategy` возвращает элемент из набора зоны?
- [ ] `wrap` не мешает выходу из контейнера по `Tab`?
- [ ] Поведение на краях проверено клавиатурой?

## Связанные разделы

- @docs/ui/a11y/focus-zone.md — жизненный цикл зоны.
- @docs/ui/a11y/focus-zone-options.md — параметры `FocusZoneOptions`.
- @docs/ui/a11y/focus-zone-keys.md — константы `FocusKeys`.
- @docs/ui/a11y/focus-zone-active-descendant.md — режим активного потомка.
