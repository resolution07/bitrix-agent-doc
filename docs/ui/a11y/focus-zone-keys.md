---
title: "Клавиши навигации FocusKeys"
description: "Константы FocusKeys задают клавиши зоны фокуса: стрелки, Home и End, JK, HL, WS, AD, Tab, PageUp и PageDown, Backspace."
ai_summary: "Параметр bindKeys принимает комбинацию констант FocusKeys через побитовое ИЛИ. ArrowHorizontal включает ArrowLeft и ArrowRight, ArrowVertical — ArrowUp и ArrowDown, HomeAndEnd — Home и End. Есть наборы JK, HL, WS, AD, HJKL, WASD, Tab, PageUpDown, Backspace, ArrowAll и All."
tags: [bitrix, ui, a11y, focus, focus-zone, keyboard, javascript]
---

# Клавиши навигации FocusKeys

## Описание

Параметр `bindKeys` задает, какие клавиши управляют переходом по элементам. Используйте константы `FocusKeys` и объединяйте их через побитовое ИЛИ.

Для горизонтальной панели инструментов используйте `FocusKeys.ArrowHorizontal`. Для вертикального меню оставьте поведение по умолчанию или передайте `FocusKeys.ArrowVertical | FocusKeys.HomeAndEnd`.

`Tab` сохраняет возможность выйти из контейнера. Даже при `focusOutBehavior: 'wrap'` циклический переход применяется к остальным клавишам навигации.

## Границы

- Покрывает: константы `FocusKeys` — `ArrowHorizontal`, `ArrowVertical`, `HomeAndEnd`, `Tab`, `All` и производные наборы.
- Не покрывает: поведение на краях и при входе фокуса, `FocusZoneOptions` целиком.
- Смежное — `@docs/ui/a11y/focus-zone.md`, `@docs/ui/a11y/focus-zone-behavior.md`.

## Как выбрать

- Горизонтальная панель — `FocusKeys.ArrowHorizontal`.
- Вертикальное меню — `FocusKeys.ArrowVertical | FocusKeys.HomeAndEnd`.
- Виджет с буквенной навигацией — набор `JK`, `HL` или `WASD`.

## Параметры

#|
|| **Константа** | **Клавиши** ||
|| `FocusKeys.ArrowHorizontal` | `ArrowLeft`, `ArrowRight` ||
|| `FocusKeys.ArrowVertical` | `ArrowUp`, `ArrowDown` ||
|| `FocusKeys.JK` | `J`, `K` ||
|| `FocusKeys.HL` | `H`, `L` ||
|| `FocusKeys.HomeAndEnd` | `Home`, `End` ||
|| `FocusKeys.WS` | `W`, `S` ||
|| `FocusKeys.AD` | `A`, `D` ||
|| `FocusKeys.Tab` | `Tab`, `Shift+Tab` ||
|| `FocusKeys.PageUpDown` | `PageUp`, `PageDown` ||
|| `FocusKeys.Backspace` | `Backspace` ||
|| `FocusKeys.ArrowAll` | Горизонтальные и вертикальные стрелки ||
|| `FocusKeys.HJKL` | `H`, `J`, `K`, `L` ||
|| `FocusKeys.WASD` | `W`, `A`, `S`, `D` ||
|| `FocusKeys.All` | Все поддерживаемые клавиши ||
|#

## Пример

```js
import { FocusZone, FocusKeys } from 'ui.a11y';

const toolbar = document.querySelector('#editor-toolbar');
if (!toolbar)
{
    throw new Error('Editor toolbar was not found.');
}

const focusZone = new FocusZone(toolbar, {
    bindKeys: FocusKeys.ArrowHorizontal | FocusKeys.HomeAndEnd,
    focusOutBehavior: 'wrap',
});

focusZone.activate();
```

## Антипаттерны

### ❌ Передача строки вместо константы
```js
// ПЛОХО: bindKeys ожидает число — битовую маску
const focusZone = new FocusZone(toolbar, { bindKeys: 'ArrowHorizontal' });
```
**Почему плохо:** параметр имеет тип `number`; строка не включает нужные клавиши, и зона не реагирует на стрелки.
**Как надо:** передавать `FocusKeys.ArrowHorizontal`.

### ❌ `FocusKeys.All` без необходимости

```js
bindKeys: FocusKeys.All
```
**Почему плохо:** зона перехватывает `Tab`, `PageUp`, `Backspace` и другие клавиши, которые нужны браузеру и вложенным элементам.
**Как надо:** перечислять только те клавиши, которые действительно управляют навигацией виджета.

## Чек-лист

- [ ] `bindKeys` получает число, а не строку с именем константы?
- [ ] `FocusKeys.Tab` не добавлен, если пользователь должен выходить по `Tab`?
- [ ] `FocusKeys.All` не используется без необходимости?
- [ ] Набор клавиш соответствует ориентации виджета?
- [ ] Константы объединены через побитовое ИЛИ?

## Связанные разделы

- @docs/ui/a11y/focus-zone.md — жизненный цикл зоны.
- @docs/ui/a11y/focus-zone-options.md — параметры `FocusZoneOptions`.
- @docs/ui/a11y/focus-zone-behavior.md — поведение на краях и при входе фокуса.
