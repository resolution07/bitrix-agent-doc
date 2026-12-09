---
title: "Отдельный экземпляр InputModalityTracker"
description: "Отдельный InputModalityTracker создают для изолированного документа: attach и detach подключают обработчики, enableDebug включает лог."
ai_summary: "attach(doc) подключает документ к отслеживанию клавиатуры и указателя, detach(doc) отключает обработчики. Отдельный экземпляр нужен для изолированного сценария, где нельзя использовать общий трекер FocusMonitor. После завершения сценария вызывайте detach, чтобы не держать обработчики."
tags: [bitrix, ui, a11y, input-modality, attach, javascript]
---

# Отдельный экземпляр InputModalityTracker

## Описание

Метод `attach(doc)` подключает документ к отслеживанию клавиатуры и указателя. Метод `detach(doc)` отключает обработчики от этого документа.

Создавайте отдельный экземпляр только для изолированного сценария, где нельзя использовать общий трекер `FocusMonitor`. Например, отдельный трекер может понадобиться для документа, жизненный цикл которого контролирует ваш компонент. В интерфейсе страницы обычно достаточно `FocusMonitor.Instance.getModalityTracker()`.

## Границы

- Покрывает: `attach(doc)`, `detach(doc)`, `enableDebug()` и `disableDebug()` отдельного `InputModalityTracker`.
- Не покрывает: общий трекер `FocusMonitor`, методы проверок способа ввода.
- Смежное — `@docs/ui/a11y/input-modality-tracker.md`, `@docs/ui/a11y/input-modality-tracker-checks.md`.

## Как выбрать

- Компонент работает на странице с `ui.a11y` — брать общий трекер через `getModalityTracker()`.
- Документ имеет собственный жизненный цикл — создать отдельный экземпляр и вызвать `attach()`.

## Параметры

- `attach(doc)` — `doc`: объект `Document`. Ничего не возвращает. Подключает документ к отслеживанию клавиатуры и указателя.
- `detach(doc)` — `doc`: объект `Document`. Ничего не возвращает. Отключает обработчики от документа.
- `InputModalityTracker.enableDebug()` — включает отладочный вывод трекера.
- `InputModalityTracker.disableDebug()` — отключает отладочный вывод.

Вызывайте `detach(doc)` после завершения сценария, если документ больше не нужно отслеживать.

## Пример

```js
import { InputModalityTracker } from 'ui.a11y';

const tracker = new InputModalityTracker();
tracker.attach(document);

// После удаления документа или завершения сценария
tracker.detach(document);
```

Отладочный вывод:

```js
import { InputModalityTracker } from 'ui.a11y';

InputModalityTracker.enableDebug();
InputModalityTracker.disableDebug();
```

## Антипаттерны

### ❌ Отдельный трекер без `detach()`
```js
// ПЛОХО: обработчики остаются после удаления документа
const tracker = new InputModalityTracker();
tracker.attach(document);
```
**Почему плохо:** обработчики продолжают работать после завершения сценария, а ссылки на документ не освобождаются.
**Как надо:** вызывать `tracker.detach(document)` при завершении сценария.

### ❌ Повторный `attach()` одного документа

```js
tracker.attach(document);
tracker.attach(document);
```
**Почему плохо:** обработчики подключаются повторно, и одно действие пользователя учитывается несколько раз.
**Как надо:** подключать документ один раз и хранить экземпляр трекера.

### ❌ Отладочный вывод в production

```js
InputModalityTracker.enableDebug();
```
**Почему плохо:** `enableDebug()` пишет события в консоль и создает лишнюю нагрузку.
**Как надо:** включать логирование только на время проверки и отключать `disableDebug()`.

## Чек-лист

- [ ] `detach(doc)` вызывается после завершения сценария?
- [ ] `attach()` не вызывается для одного документа повторно?
- [ ] Отдельный экземпляр создан только для изолированного документа?
- [ ] Отладочный вывод отключен вне проверки?
- [ ] Экземпляр трекера сохранен, а не создается при каждом действии?

## Связанные разделы

- @docs/ui/a11y/input-modality-tracker.md — общий трекер и API.
- @docs/ui/a11y/input-modality-tracker-checks.md — проверки способа ввода.
- @docs/ui/a11y/focus-monitor-iframe.md — отслеживание фокуса во фреймах.
