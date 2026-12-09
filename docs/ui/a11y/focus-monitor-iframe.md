---
title: "Отслеживание фокуса в iframe"
description: "FocusMonitor подключает документы same-origin iframe через attachIframe и detachIframe, чтобы история фокуса оставалась общей для страницы и фреймов."
ai_summary: "FocusMonitor автоматически подключает iframe, когда фрейм получает фокус и его документ доступен. attachIframe(iframe) нужен для динамически созданного фрейма, detachIframe(iframe) отключает документ перед удалением. Методы работают только с same-origin документами; при cross-origin или неверном типе аргумента они завершаются без действия."
tags: [bitrix, ui, a11y, focus, iframe, javascript]
---

# Отслеживание фокуса в iframe

## Описание

Монитор `FocusMonitor` автоматически подключает `iframe`, когда сам `iframe` получает фокус и его документ доступен. История фокуса при этом остается общей для страницы и фрейма.

Метод `attachIframe()` подключает `iframe` к отслеживанию фокуса. Используйте его для динамически созданного `iframe`, когда отслеживание нужно начать до получения фокуса. Метод `detachIframe()` отключает `iframe` от отслеживания. Вызывайте его перед удалением `iframe` или когда монитор больше не должен учитывать этот `iframe`.

`attachIframe()` работает только с `iframe`, к документу которого есть доступ из текущей страницы. Если передан не `HTMLIFrameElement`, документ недоступен или `iframe` cross-origin, метод завершится без действия.

## Границы

- Покрывает: `FocusMonitor.attachIframe()` и `detachIframe()` — подключение same-origin `iframe` к общей истории фокуса.
- Не покрывает: cross-origin фреймы, выбор корневого элемента восстановления, проверку фокусируемости.
- Смежное — `@docs/ui/a11y/focus-monitor.md`, `@docs/ui/a11y/focus-navigator-options.md`.

## Как выбрать

- Фрейм создан динамически до получения фокуса — подключить его через `attachIframe()`.
- Фрейм получает фокус сам — автоматическое подключение, явный вызов не нужен.

## Параметры

- `attachIframe(iframe)` — `iframe`: объект `HTMLIFrameElement`. Ничего не возвращает. Подключает документ `iframe` к отслеживанию фокуса.
- `detachIframe(iframe)` — `iframe`: объект `HTMLIFrameElement`. Ничего не возвращает. Отключает документ от отслеживания.

Ограничения:

- работает только с доступным same-origin документом;
- неверный тип аргумента, недоступный документ и cross-origin `iframe` не приводят к исключению — метод просто ничего не делает;
- `detachIframe()` для неподключенного `iframe` также завершается без действия.

## Пример

Подключение динамически созданного фрейма:

```js
import { FocusMonitor } from 'ui.a11y';

const frame = document.querySelector('#editor-frame');
if (!(frame instanceof HTMLIFrameElement))
{
    throw new Error('Editor iframe was not found.');
}

FocusMonitor.Instance.attachIframe(frame);
```

Отключение перед удалением фрейма:

```js
FocusMonitor.Instance.detachIframe(frame);
```

Проверяйте результат `querySelector()` и тип узла до вызова метода: cross-origin `iframe` не подключается, а код без проверки продолжит работу с недоступным документом.

## Антипаттерны

### ❌ Подключение cross-origin iframe
```js
// ПЛОХО: документ чужого origin недоступен
FocusMonitor.Instance.attachIframe(document.querySelector('#payment-frame'));
```
**Почему плохо:** метод работает только с same-origin документами; для чужого origin он завершится без действия, и история фокуса не будет учитывать фрейм.
**Как надо:** подключать только фреймы своего origin и проверять `frame instanceof HTMLIFrameElement`.

### ❌ Удаление iframe без `detachIframe()`

```js
frame.remove();
```
**Почему плохо:** монитор продолжает хранить ссылку на документ, который удален из страницы.
**Как надо:** вызывать `detachIframe(frame)` перед удалением фрейма.

## Чек-лист

- [ ] `attachIframe()` вызывается только для same-origin `iframe`?
- [ ] Тип узла проверяется через `instanceof HTMLIFrameElement` до вызова метода?
- [ ] `detachIframe()` вызывается перед удалением фрейма из DOM?
- [ ] Код не ожидает исключения при cross-origin фрейме?
- [ ] Результат `querySelector()` проверяется на `null`?

## Связанные разделы

- @docs/ui/a11y/focus-monitor.md — общий экземпляр и методы монитора.
- @docs/ui/a11y/focus-navigator-options.md — `getActiveElement()` и работа с фокусом внутри `iframe`.
- @docs/ui/a11y/interactivity-checker.md — проверки перед управлением фокусом.
