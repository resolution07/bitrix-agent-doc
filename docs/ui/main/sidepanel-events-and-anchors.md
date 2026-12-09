---
title: "События слайдера и автопривязка ссылок"
description: "События main.sidepanel от onOpen до onCloseComplete, запрет действий через denyAction, метод bindAnchors и правила открытия обычных ссылок в боковой панели."
ai_summary: "Обработчики слайдера передают в параметре events; объект SliderEvent дает getSlider() и denyAction(). bindAnchors({rules}) открывает подходящие ссылки в панели, stopParameters исключает query-параметры, disableAnchorBinding() временно отключает правила."
tags: [bitrix, ui, sidepanel, events, javascript]
---

# События слайдера и автопривязка ссылок

## Описание

Передайте обработчики в параметре `events`, если нужно синхронизировать состояние страницы с жизненным циклом панели. Обработчик получает объект `SliderEvent`: `event.getSlider()` возвращает текущий слайдер, `event.denyAction()` запрещает открытие или закрытие.

Событие `onClose` вызывается до начала закрытия и может запретить действие. Для кода после фактического закрытия используйте `onCloseComplete`.

Клавиша `Esc` закрывает слайдер только когда текущий слайдер находится поверх всплывающих окон и обработчики не запретили закрытие.

Метод `bindAnchors({rules})` добавляет правила, по которым обычные ссылки открываются в боковой панели.

## Границы

- Покрывает: события `main.sidepanel` от `onOpen` до `onCloseComplete`, `denyAction()`, `bindAnchors({rules})`, `stopParameters` и `disableAnchorBinding()`.
- Не покрывает: открытие панели и параметры слайдера, управление стеком.
- Смежное — `@docs/ui/main/sidepanel-open.md`; `@docs/ui/main/sidepanel-options.md`.

## Как выбрать

- Нужно запретить закрытие при несохраненных данных — вызывайте `denyAction()` в `onClose`.
- Нужен код после фактического закрытия — подписывайтесь на `onCloseComplete`.

## Параметры

Основные события:

- `onOpen`, `onOpenStart`, `onOpening` — этапы открытия; `onOpen` может вызвать `denyAction()`.
- `onLoad` — после загрузки iframe или содержимого из `contentCallback`.
- `onReload` — после повторной загрузки iframe.
- `onBeforeOpenComplete`, `onOpenComplete` — завершение открытия.
- `onClose`, `onCloseStart`, `onClosing`, `onBeforeCloseComplete`, `onCloseComplete` — закрытие.
- `onDestroy`, `onDestroyComplete` — уничтожение слайдера.
- `onEscapePress`, `onFrameFocus`, `onMaximizeStart`, `onMinimizeStart`, `onLayout`, `onFullScreenEnter`, `onFullScreenExit`.

Правило автопривязки:

- `condition` — массив условий; строки преобразуются в регулярные выражения без учета регистра.
- `options` — параметры `open()`.
- `stopParameters` — query-параметры, исключающие ссылку.
- `allowCrossDomain`, `mobileFriendly`, `forceAnchorBinding`, `validate(link)` — дополнительные ограничения.

## Пример

```js
BX.SidePanel.Instance.open('/crm/deal/details/15/', {
    width: 900,
    events: {
        onLoad: (event) => {
            const slider = event.getSlider();
            console.log(slider.getUrl());
        },
        onClose: (event) => {
            if (window.hasUnsavedChanges === true)
            {
                event.denyAction();
            }
        },
        onCloseComplete: () => {
            window.hasUnsavedChanges = false;
        },
    },
});
```

```js
BX.SidePanel.Instance.bindAnchors({
    rules: [
        {
            condition: [
                '/tasks/task/view/[0-9]+/',
            ],
            stopParameters: [
                'IFRAME',
                'print',
            ],
            options: {
                width: 820,
            },
        },
    ],
});
```

## Антипаттерны

### ❌ Проверка несохраненных данных в `onCloseComplete`
```js
// ПЛОХО
events: { onCloseComplete: (event) => event.denyAction() }
```
**Почему плохо:** событие наступает после закрытия, `denyAction()` уже ничего не отменит.
**Как надо:** запрещать закрытие в `onClose`, а в `onCloseComplete` только сбрасывать состояние.

### ❌ Правило автопривязки без `stopParameters`
```js
// ПЛОХО
BX.SidePanel.Instance.bindAnchors({ rules: [{ condition: ['/tasks/'], options: {} }] });
```
**Почему плохо:** ссылки с `IFRAME` или `print` тоже откроются в панели, что ломает печать и вложенные слайдеры.
**Как надо:** перечислять служебные параметры в `stopParameters`.

### ❌ Глобальное отключение автопривязки
```js
// ПЛОХО
BX.SidePanel.Instance.disableAnchorBinding();
```
**Почему плохо:** без парного `enableAnchorBinding()` все ссылки страницы перестают открываться в панели.
**Как надо:** отключать привязку точечно и включать обратно в том же сценарии.

## Чек-лист

- [ ] Запрет закрытия сделан в `onClose`, а не в `onCloseComplete`?
- [ ] `stopParameters` перечисляет `IFRAME` и `print`?
- [ ] `disableAnchorBinding()` парный с `enableAnchorBinding()`?
- [ ] Обработчик получает слайдер через `event.getSlider()`?
- [ ] Правило автопривязки ограничено массивом `condition`?

## Связанные разделы

- @docs/ui/main/sidepanel-open.md — открытие панели.
- @docs/ui/main/sidepanel-options.md — параметры слайдера.
- @docs/ui/main/sidepanel-manage.md — стек открытых панелей.
