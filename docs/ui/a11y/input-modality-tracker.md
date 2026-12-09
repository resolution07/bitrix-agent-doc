---
title: "Трекер способа ввода InputModalityTracker"
description: "InputModalityTracker из ui.a11y определяет последний способ ввода, тип указателя и навигационную клавишу для клавиатурных сценариев."
ai_summary: "InputModalityTracker отслеживает, чем пользователь управлял интерфейсом: клавиатурой или указателем. В обычном сценарии трекер не создают вручную, а получают через FocusMonitor.Instance.getModalityTracker(). Методы getLastModality, getLastPointerType, getLastNavigationKey и isLastNavigationReversed возвращают последнее зафиксированное действие."
tags: [bitrix, ui, a11y, input-modality, focus, javascript]
---

# Трекер способа ввода InputModalityTracker

## Описание

`InputModalityTracker` отслеживает, чем пользователь в последний раз управлял интерфейсом: клавиатурой или указателем. Используйте его, когда компоненту нужно отличить клавиатурный сценарий от работы мышью, стилусом или касанием.

В обычном сценарии не создавайте трекер вручную. Расширение `ui.a11y` инициализирует `FocusMonitor`, а монитор содержит общий экземпляр `InputModalityTracker`. Получайте его через `FocusMonitor.Instance.getModalityTracker()`.

Используйте общий трекер, если компонент работает на странице с уже подключенным `ui.a11y`. Так данные о последнем способе ввода будут совпадать с теми, которые использует восстановление фокуса и навигация внутри `FocusZone`.

## Границы

- Покрывает: `InputModalityTracker` — получение через `getModalityTracker()`, состав методов и ограничения.
- Не покрывает: отдельный экземпляр и `attach()`, подробные проверки способа ввода.
- Смежное — `@docs/ui/a11y/input-modality-tracker-checks.md`, `@docs/ui/a11y/focus-monitor-modality.md`.

## Как выбрать

- Компонент на странице с `ui.a11y` — общий трекер через `FocusMonitor.Instance.getModalityTracker()`.
- Изолированный документ — отдельный экземпляр с `attach()`.

## Параметры

#|
|| **Метод** | **Что делает** ||
|| `attach(doc)` | Подключает документ к отслеживанию клавиатуры и указателя ||
|| `detach(doc)` | Отключает документ от отслеживания ||
|| `getLastModality()` | Возвращает последний способ ввода: `'keyboard'`, `'pointer'` или `'unknown'` ||
|| `getLastPointerType()` | Возвращает тип последнего указателя: `'mouse'`, `'pen'`, `'touch'` или `null` ||
|| `getLastNavigationKey()` | Возвращает последнюю навигационную клавишу или `null` ||
|| `isLastNavigationReversed()` | Возвращает `true`, если последним клавиатурным действием был `Shift+Tab` ||
|| `InputModalityTracker.enableDebug()` | Включает отладочный вывод ||
|| `InputModalityTracker.disableDebug()` | Отключает отладочный вывод ||
|#

Ограничения: обычный ввод текста не считается клавиатурной навигацией; после указательного действия методы клавиатуры возвращают `null`.

## Пример

```js
import { FocusMonitor } from 'ui.a11y';

const tracker = FocusMonitor.Instance.getModalityTracker();
```

Включение отладочного вывода:

```js
import { InputModalityTracker } from 'ui.a11y';

InputModalityTracker.enableDebug();
InputModalityTracker.disableDebug();
```

## Антипаттерны

### ❌ Ручное создание трекера на странице с `ui.a11y`
```js
// ПЛОХО: отдельный трекер не знает о действиях, которые видит общий
import { InputModalityTracker } from 'ui.a11y';

const tracker = new InputModalityTracker();
tracker.attach(document);
```
**Почему плохо:** данные о последнем способе ввода расходятся с `FocusMonitor` и `FocusZone`, и компоненты принимают разные решения по одному сценарию.
**Как надо:** получать общий трекер через `FocusMonitor.Instance.getModalityTracker()`.

### ❌ Проверка способа ввода после действия

```js
panel.remove();

if (tracker.getLastModality() === 'keyboard')
{
    FocusMonitor.Instance.restoreFocus();
}
```
**Почему плохо:** трекер хранит последнее событие; если проверить его после программного изменения фокуса, результат может не соответствовать действию пользователя.
**Как надо:** считывать способ ввода в обработчике действия до изменения интерфейса.

## Чек-лист

- [ ] Трекер получен через `getModalityTracker()`, а не через `new InputModalityTracker()`?
- [ ] Способ ввода считывается до удаления или перерисовки элемента?
- [ ] Код не ожидает клавиатурных данных после указательного действия?
- [ ] Обычный ввод текста не считается навигацией?
- [ ] Отладочный вывод отключен после проверки?

## Связанные разделы

- @docs/ui/a11y/input-modality-tracker-checks.md — проверки способа ввода и клавиш.
- @docs/ui/a11y/input-modality-tracker-attach.md — отдельный экземпляр и `attach()`.
- @docs/ui/a11y/focus-monitor-modality.md — способ ввода в `FocusMonitor`.
