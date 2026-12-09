---
title: "Восстановление фокуса в FocusMonitor"
description: "Автоматическое и ручное восстановление фокуса в FocusMonitor: настройка restoreLostFocus, метод restoreFocus и корневой элемент data-focus-root."
ai_summary: "FocusMonitor.shouldRestoreLostFocus() сообщает, включено ли автоматическое восстановление. Настройка restoreLostFocus задается в секции ui конфигурации ядра в /bitrix/.settings_extra.php. Метод restoreFocus() переносит фокус на последний подходящий элемент истории, а если его нет — на элемент с data-focus-root, затем на main или body. getRoot(doc?) возвращает этот корневой элемент."
tags: [bitrix, ui, a11y, focus, restore-focus, javascript]
---

# Восстановление фокуса в FocusMonitor

## Описание

Метод `restoreFocus()` переносит фокус на последний подходящий элемент из истории и ничего не возвращает. Если такого элемента нет, монитор переносит фокус на корневой элемент страницы.

Используйте ручное восстановление, когда компонент закрывает панель, удаляет строку или перерисовывает список, из-за чего активный элемент может исчезнуть. Метод не переносит фокус на элемент из истории, если этот элемент уже удален из DOM или не может получить фокус.

Автоматическое восстановление срабатывает только для клавиатурного сценария. При работе мышью, стилусом или касанием монитор не восстанавливает фокус автоматически.

## Границы

- Покрывает: `restoreFocus()`, `getRoot()`, настройку `restoreLostFocus` и корневой элемент `data-focus-root`.
- Не покрывает: проверку способа ввода, возврат фокуса в `FocusTrap` и `FocusNavigator`.
- Смежное — `@docs/ui/a11y/focus-monitor-modality.md`, `@docs/ui/a11y/focus-navigator-move.md`.

## Как выбрать

- Нужно гарантированное восстановление после клика мышью — вызывать `restoreFocus()` вручную из обработчика.
- Достаточно клавиатурного сценария — включить `restoreLostFocus` в `/bitrix/.settings_extra.php`.

## Параметры

- `FocusMonitor.shouldRestoreLostFocus()` — возвращает `true`, если настройка `restoreLostFocus` равна `true`.
- `restoreFocus()` — переносит фокус на элемент из истории или на корневой элемент документа.
- `getRoot(doc?)` — возвращает `HTMLElement`: элемент с `data-focus-root`, первый `main` или `body`.

Настройка `restoreLostFocus` передается в `settings` расширения `ui.a11y`. Чтобы включить автоматическое восстановление, добавьте значение в секцию `ui` конфигурации ядра в `/bitrix/.settings_extra.php`.

```php
return [
    'ui' => [
        'value' => [
            'a11y' => [
                'restoreLostFocus' => true,
            ],
        ],
    ],
];
```

Значение по умолчанию зависит от конфигурации расширения. Для предсказуемого поведения проекта задайте настройку явно.

## Пример

Ручное восстановление фокуса после удаления панели:

```js
import { FocusMonitor } from 'ui.a11y';

const closeButton = document.querySelector('#close-panel-button');
if (!closeButton)
{
    throw new Error('Close button was not found.');
}

closeButton.addEventListener('click', () => {
    const panel = document.querySelector('#details-panel');
    if (panel)
    {
        panel.remove();
    }

    FocusMonitor.Instance.restoreFocus();
});
```

Если в истории нет подходящего элемента, `FocusMonitor` ищет корневую точку восстановления в таком порядке:

1. Элемент с атрибутом `data-focus-root`.

2. Элемент `main`.

3. `body` текущего документа.

```html
<main data-focus-root id="workarea">
    ...
</main>
```

Метод `getRoot(doc?)` возвращает элемент, который монитор использует как корень восстановления для документа из параметра `doc`.

```js
import { FocusMonitor } from 'ui.a11y';

const root = FocusMonitor.Instance.getRoot();
root.classList.add('focus-root-ready');
```

## Антипаттерны

### ❌ Ожидание автоматического восстановления при любом вводе

```js
// ПЛОХО: полагаемся только на настройку restoreLostFocus
panel.remove();
```
**Почему плохо:** автоматическое восстановление работает только для клавиатурного сценария; после клика мышью фокус останется на `body`.
**Как надо:** вызывать `restoreFocus()` явно из обработчика, который закрывает или перерисовывает интерфейс.

### ❌ Восстановление фокуса на `body` без корневой точки

```html
<!-- ПЛОХО: нет data-focus-root -->
<main id="workarea">...</main>
```
**Почему плохо:** фокус уходит в начало документа, и пользователь клавиатуры теряет место в интерфейсе.
**Как надо:** добавить `data-focus-root` основному контейнеру приложения.

## Чек-лист

- [ ] `restoreFocus()` вызывается из обработчика, который удаляет или перерисовывает интерфейс?
- [ ] Основной контейнер имеет `data-focus-root`?
- [ ] Настройка `restoreLostFocus` задана явно, а не оставлена по умолчанию?
- [ ] Код не полагается на авто восстановление после указательного ввода?
- [ ] `getRoot()` используется вместо жестко заданного `body`?

## Связанные разделы

- @docs/ui/a11y/focus-monitor.md — общий экземпляр и методы монитора.
- @docs/ui/a11y/focus-monitor-modality.md — проверка способа ввода перед восстановлением.
- @docs/ui/a11y/focus-navigator-move.md — возврат фокуса на конкретный элемент.
