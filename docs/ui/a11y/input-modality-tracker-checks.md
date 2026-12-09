---
title: "Проверки способа ввода и навигации"
description: "Методы трекера: getLastModality, getLastPointerType, getLastNavigationKey и isLastNavigationReversed с примерами для клавиатурных сценариев."
ai_summary: "getLastModality возвращает keyboard, pointer или unknown. getLastPointerType уточняет mouse, pen, touch или null. getLastNavigationKey возвращает последнюю навигационную клавишу Tab, Escape, стрелку, Home или End. isLastNavigationReversed определяет Shift+Tab. Используйте проверки перед восстановлением фокуса и выбором элемента при входе в контейнер."
tags: [bitrix, ui, a11y, input-modality, keyboard-navigation, javascript]
---

# Проверки способа ввода и навигации

## Описание

Методы трекера отвечают на четыре разных вопроса: чем пользователь действовал последний раз, каким указателем, какой навигационной клавишей и было ли направление перехода обратным. Проверяйте способ ввода перед действиями, которые нужны только в клавиатурном сценарии.

## Границы

- Покрывает: `getLastModality()`, `getLastPointerType()`, `getLastNavigationKey()`, `isLastNavigationReversed()`.
- Не покрывает: подключение и отключение документа, общий экземпляр трекера.
- Смежное — `@docs/ui/a11y/input-modality-tracker.md`, `@docs/ui/a11y/focus-zone-behavior.md`.

## Как выбрать

- Нужно отличить клавиатуру от указателя — `getLastModality()`.
- Нужен тип указателя — `getLastPointerType()`, но не как общий признак режима.
- Нужно направление обратного перехода — `isLastNavigationReversed()`.

## Параметры

#|
|| **Метод** | **Результат** | **Ограничение** ||
|| `getLastModality()` | `'keyboard'`, `'pointer'` или `'unknown'` | Обычный ввод текста не считается клавиатурной навигацией ||
|| `getLastPointerType()` | `'mouse'`, `'pen'`, `'touch'` или `null` | Возвращает тип только после указательного действия. Если последним действием была клавиатура, вернет `null` ||
|| `getLastNavigationKey()` | Последняя навигационная клавиша или `null` | Учитывает только `Tab`, `Escape`, стрелки, `Home` и `End`. После указательного действия возвращает `null` ||
|| `isLastNavigationReversed()` | `true` или `false` | Возвращает `true`, если последним клавиатурным действием был `Shift+Tab` ||
|#

## Пример

Восстановление фокуса только для клавиатуры:

```js
import { FocusMonitor } from 'ui.a11y';

const tracker = FocusMonitor.Instance.getModalityTracker();

if (tracker.getLastModality() === 'keyboard')
{
    FocusMonitor.Instance.restoreFocus();
}
```

Учет типа указателя:

```js
import { FocusMonitor } from 'ui.a11y';

const tracker = FocusMonitor.Instance.getModalityTracker();

if (tracker.getLastPointerType() === 'touch')
{
    document.body.classList.add('touch-input');
}
```

Реакция на `Escape`:

```js
import { FocusMonitor } from 'ui.a11y';

const tracker = FocusMonitor.Instance.getModalityTracker();
const key = tracker.getLastNavigationKey();

if (key === 'Escape')
{
    document.querySelector('#panel')?.remove();
}
```

Обратная навигация:

```js
import { FocusMonitor } from 'ui.a11y';

const tracker = FocusMonitor.Instance.getModalityTracker();

if (tracker.isLastNavigationReversed())
{
    FocusMonitor.Instance.restoreFocus();
}
```

Направление перехода использует `FocusZone`, чтобы выбрать элемент при входе в контейнер с обратной навигацией.

## Антипаттерны

### ❌ Использование `getLastPointerType()` как общего признака указателя
```js
// ПЛОХО: после нажатия Tab метод вернет null
if (tracker.getLastPointerType() !== null)
{
    enablePointerMode();
}
```
**Почему плохо:** метод возвращает тип только после указательного действия. После клавиатуры результат `null`, хотя пользователь ранее работал мышью.
**Как надо:** проверять `getLastModality() === 'pointer'`.

### ❌ Проверка `getLastNavigationKey()` для любой клавиши

```js
if (tracker.getLastNavigationKey() === 'a')
{
    enableKeyboardMode();
}
```
**Почему плохо:** метод учитывает только навигационные клавиши, а не ввод символов.
**Как надо:** обрабатывать ввод текста отдельным обработчиком `keydown`/`input`.

## Чек-лист

- [ ] Для режима указателя проверяется `getLastModality() === 'pointer'`?
- [ ] `getLastNavigationKey()` не используется для клавиш ввода символов?
- [ ] Учтено, что после указательного действия клавиатурные методы вернут `null`?
- [ ] Способ ввода считывается до изменения интерфейса?
- [ ] `isLastNavigationReversed()` применяется только для `Shift+Tab`?

## Связанные разделы

- @docs/ui/a11y/input-modality-tracker.md — общий трекер и API.
- @docs/ui/a11y/input-modality-tracker-attach.md — отдельный экземпляр.
- @docs/ui/a11y/focus-zone-behavior.md — выбор элемента при обратной навигации.
