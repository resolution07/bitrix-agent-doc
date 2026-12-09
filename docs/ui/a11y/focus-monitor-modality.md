---
title: "Способ ввода в FocusMonitor"
description: "FocusMonitor определяет последний способ ввода и отдает трекер InputModalityTracker: клавиатура, указатель, тип указателя и навигационная клавиша."
ai_summary: "getLastInputModality() возвращает keyboard, pointer или unknown. Клавиатурной навигацией считаются Tab, Escape, стрелки, Home и End, а обычный ввод текста — нет. getModalityTracker() отдает общий InputModalityTracker с методами getLastNavigationKey, isLastNavigationReversed и getLastPointerType."
tags: [bitrix, ui, a11y, focus, input-modality, javascript]
---

# Способ ввода в FocusMonitor

## Описание

Метод `getLastInputModality()` возвращает последний способ ввода, который зафиксировал монитор. Проверяйте его перед действиями, которые нужны только в клавиатурном сценарии: например, после удаления активного элемента можно восстановить фокус для пользователя клавиатуры и не менять фокус после клика мышью.

Если код компонента должен учитывать детали последнего действия, получите трекер через `getModalityTracker()`. Трекер — общий экземпляр `InputModalityTracker`, который использует `FocusMonitor`.

## Границы

- Покрывает: `getLastInputModality()` со значениями `keyboard`, `pointer`, `unknown` и `getModalityTracker()` у `FocusMonitor`.
- Не покрывает: полный API `InputModalityTracker`, общий механизм восстановления фокуса.
- Смежное — `@docs/ui/a11y/input-modality-tracker.md`, `@docs/ui/a11y/focus-zone.md`.

## Как выбрать

- Действие нужно только пользователю клавиатуры — проверять `getLastInputModality()` перед восстановлением фокуса.
- Нужны последняя клавиша, направление `Shift+Tab` или тип указателя — брать трекер через `getModalityTracker()`.

## Параметры

| Значение `getLastInputModality()` | Когда возвращается |
| --- | --- |
| `'keyboard'` | Пользователь нажал навигационную клавишу: `Tab`, `Escape`, стрелки, `Home` или `End` |
| `'pointer'` | Пользователь нажал кнопку мыши, коснулся экрана или использовал другой указатель |
| `'unknown'` | Монитор еще не зафиксировал клавиатурное или указательное действие |

Метод трекера `getLastPointerType()` возвращает тип указателя, который пользователь применил последним:

- `'mouse'` — мышь;
- `'pen'` — стилус;
- `'touch'` — касание экрана;
- `null` — последнее действие не было указательным.

## Пример

Проверка способа ввода перед восстановлением фокуса:

```js
import { FocusMonitor } from 'ui.a11y';

const modality = FocusMonitor.Instance.getLastInputModality();

if (modality === 'keyboard')
{
    FocusMonitor.Instance.restoreFocus();
}
```

Детали последнего действия через трекер:

```js
import { FocusMonitor } from 'ui.a11y';

const tracker = FocusMonitor.Instance.getModalityTracker();

if (tracker.getLastModality() === 'keyboard')
{
    const key = tracker.getLastNavigationKey();
    const reversed = tracker.isLastNavigationReversed();
}
```

Учет типа указателя:

```js
import { FocusMonitor } from 'ui.a11y';

const tracker = FocusMonitor.Instance.getModalityTracker();
const pointerType = tracker.getLastPointerType();

if (pointerType === 'touch')
{
    document.body.classList.add('touch-input');
}
```

## Антипаттерны

### ❌ Считать обычный ввод текста клавиатурной навигацией
```js
// ПЛОХО: любое нажатие клавиши трактуется как навигация
document.addEventListener('keydown', () => {
    FocusMonitor.Instance.restoreFocus();
});
```
**Почему плохо:** трекер переводит в `'keyboard'` только навигационные клавиши — `Tab`, `Escape`, стрелки, `Home`, `End`. Ввод символов в поле не должен менять фокус.
**Как надо:** проверять `getLastInputModality()` или `getLastNavigationKey()`.

### ❌ Отдельный трекер вместо общего

```js
const tracker = new InputModalityTracker();
tracker.attach(document);
```
**Почему плохо:** данные о последнем способе ввода расходятся с теми, что использует восстановление фокуса и `FocusZone`.
**Как надо:** получать трекер через `FocusMonitor.Instance.getModalityTracker()`.

## Чек-лист

- [ ] Способ ввода проверяется до изменения интерфейса?
- [ ] Восстановление фокуса выполняется только при `'keyboard'`?
- [ ] Трекер получен через `getModalityTracker()`, а не создан вручную?
- [ ] Обычный ввод текста не трактуется как клавиатурная навигация?
- [ ] Тип указателя проверяется через `getLastPointerType()`, а не как общий признак?

## Связанные разделы

- @docs/ui/a11y/focus-monitor.md — общий экземпляр монитора.
- @docs/ui/a11y/input-modality-tracker.md — полный API трекера.
- @docs/ui/a11y/focus-zone.md — навигация, учитывающая направление входа.
