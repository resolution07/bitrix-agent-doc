---
title: "Режим активного потомка в FocusZone"
description: "activeDescendantControl оставляет DOM-фокус на поле ввода и передает выбранный пункт через aria-activedescendant; пример комбобокса."
ai_summary: "Если DOM-фокус должен оставаться на управляющем элементе, передайте activeDescendantControl. FocusZone обновляет aria-activedescendant у этого элемента, а выбранный пункт передается через id потомка. onActiveDescendantChanged получает новый и предыдущий элементы и признак directlyActivated. ignoreHoverEvents отключает выбор при наведении."
tags: [bitrix, ui, a11y, focus, focus-zone, combobox, aria, javascript]
---

# Режим активного потомка в FocusZone

## Описание

Передайте параметр `activeDescendantControl`, если DOM-фокус должен оставаться на управляющем элементе, а активный пункт должен передаваться через `aria-activedescendant`. В такой модели активный потомок показывает выбранный пункт списка, но браузерный фокус остается на поле ввода.

Для корректной ARIA-разметки оформите управляющий элемент и список по паттерну нужного виджета, например комбобокса или списка вариантов. Элементы, которые могут стать активными потомками, должны иметь уникальные `id`, потому что значение `aria-activedescendant` ссылается на `id` выбранного элемента.

## Границы

- Покрывает: `activeDescendantControl`, `onActiveDescendantChanged()`, `ignoreHoverEvents`, `focusInStrategy: 'initial'`.
- Не покрывает: клавиши навигации, поведение на краях зоны, общий жизненный цикл `FocusZone`.
- Смежное — `@docs/ui/a11y/focus-zone.md`, `@docs/ui/a11y/focus-zone-options.md`.

## Как выбрать

- Фокус должен оставаться в поле ввода — включить `activeDescendantControl`.
- Выбор при наведении мыши не нужен — `ignoreHoverEvents: true`.
- Потомок не должен выбираться до навигации — `focusInStrategy: 'initial'`.

## Параметры

- `activeDescendantControl` — `HTMLElement`, на котором остается DOM-фокус.
- `onActiveDescendantChanged(newElement, previousElement, directlyActivated)` — вызывается при изменении активного потомка. `directlyActivated` равен `true`, если активный потомок изменился после клавиши навигации.
- `ignoreHoverEvents` — `boolean`, по умолчанию `false`. Отключает изменение активного потомка при наведении мыши. Действует только в режиме `activeDescendantControl`.
- `focusInStrategy: 'initial'` — не выбирает потомка до навигации пользователя; применяется только в этом режиме.

## Пример

```js
import { FocusZone, FocusKeys } from 'ui.a11y';

const input = document.querySelector('#city-input');
const listbox = document.querySelector('#city-listbox');
if (!input || !listbox)
{
    throw new Error('City input or listbox was not found.');
}

const focusZone = new FocusZone(listbox, {
    activeDescendantControl: input,
    bindKeys: FocusKeys.ArrowVertical | FocusKeys.HomeAndEnd,
    focusInStrategy: 'first',
    onActiveDescendantChanged(newElement) {
        if (newElement)
        {
            input.value = (newElement.textContent ?? '').trim();
        }
    },
});

focusZone.activate();
```

В этом режиме `FocusZone` обновляет `aria-activedescendant` у управляющего элемента. DOM-фокус остается на `activeDescendantControl`, поэтому пользователь продолжает вводить текст в поле.

Если нужно запретить выбор элемента при наведении мыши, передайте `ignoreHoverEvents: true`.

## Антипаттерны

### ❌ Управляющий элемент без ARIA-роли
```html
<!-- ПЛОХО: нет combobox и aria-controls -->
<input id="city-input">
<div id="city-listbox">...</div>
```
**Почему плохо:** `aria-activedescendant` работает только в правильно размеченном виджете; без ролей скринридер не свяжет поле и список.
**Как надо:** оформить поле и список по паттерну комбобокса или списка вариантов.

### ❌ Дублирующиеся `id` у пунктов списка

```html
<div id="city-listbox">
    <div id="city">Москва</div>
    <div id="city">Казань</div>
</div>
```
**Почему плохо:** `aria-activedescendant` ссылается на `id`, и при дубле скринридер прочитает не тот пункт.
**Как надо:** задавать уникальные `id` всем потенциальным активным потомкам.

### ❌ Изменение `input.value` без учета ввода пользователя

```js
onActiveDescendantChanged(newElement) {
    input.value = newElement.textContent;
}
```
**Почему плохо:** обработчик `onActiveDescendantChanged` перезаписывает текст, который пользователь продолжает набирать.
**Как надо:** синхронизировать значение только при навигации по списку и не мешать вводу.

## Чек-лист

- [ ] Управляющий элемент и список размечены по ARIA-паттерну виджета?
- [ ] Все потенциальные активные потомки имеют уникальные `id`?
- [ ] `aria-activedescendant` обновляется на управляющем элементе?
- [ ] Обработчик не перезаписывает текст, который вводит пользователь?
- [ ] `ignoreHoverEvents` и `focusInStrategy: 'initial'` применены только в этом режиме?

## Связанные разделы

- @docs/ui/a11y/focus-zone.md — жизненный цикл зоны.
- @docs/ui/a11y/focus-zone-options.md — параметры `FocusZoneOptions`.
- @docs/ui/a11y/focus-zone-behavior.md — выбор начального элемента.
