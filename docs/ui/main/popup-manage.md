---
title: "Методы Popup, события и PopupManager"
description: "Управление окном main.popup: show, close, toggle, destroy, setContent, adjustPosition, события жизненного цикла, менеджер PopupManager и кнопки ui.buttons."
ai_summary: "Popup управляют методами show, close, toggle, destroy, setContent, setButtons, adjustPosition и setDisableScroll. События onShow, onAfterShow, onClose, onAfterClose и onDestroy передают в параметре events. PopupManager хранит окна по id, но закрывает предыдущее окно при показе нового."
tags: [bitrix, ui, popup, javascript, events]
---

# Методы Popup, события и PopupManager

## Описание

После создания экземпляра `Popup` используйте методы, чтобы менять содержимое, положение и состояние окна. Кнопки добавляйте объектами `Button` из `ui.buttons`: классы кнопок `main.popup` оставлены только для совместимости.

`PopupManager` хранит созданные окна и помогает получать их по идентификатору. Используйте его, если окно должно быть доступно из разных обработчиков.

## Границы

- Покрывает: методы `Popup` — `show`, `close`, `toggle`, `destroy`, `setContent`, `setButtons`, `adjustPosition`, события жизненного цикла и `PopupManager`.
- Не покрывает: создание окна и параметры его оформления.
- Смежное — `@docs/ui/main/popup-create.md` — создание окна; `@docs/ui/main/popup-options.md` — параметры окна.

## Как выбрать

- Окно нужно из разных обработчиков — создавайте через `PopupManager.create()` с `id`.
- Несколько окон одновременно — создавайте напрямую через `new Popup()`.

## Параметры

Методы `Popup`:

- `show()` — показывает окно; `close()` — закрывает; `toggle()` — переключает состояние.
- `destroy()` — удаляет окно, обработчики и служебные элементы.
- `bringToFront()` — поднимает окно поверх других.
- `isShown()` и `isDestroyed()` — состояние окна.
- `setContent(content)`, `setButtons(buttons)` — содержимое и кнопки.
- `getPopupContainer()`, `getContentContainer()` — DOM-контейнеры окна и содержимого.
- `setBindElement(bindElement)`, `adjustPosition(bindOptions)` — привязка и пересчет положения.
- `setWidth()`, `setHeight()`, `setMinWidth()`, `setMaxWidth()`, `setMinHeight()`, `setMaxHeight()` — размеры.
- `setDisableScroll(flag)`, `setAutoHide(enable)`, `setClosingByEsc(enable)`, `removeOverlay()` — поведение.

Методы `PopupManager`: `create(options)`, `getPopupById(id)`, `isPopupExists(id)`, `getCurrentPopup()`, `isAnyPopupShown()`, `getPopups()`.

События: `onInit`, `onAfterInit`, `onFirstShow`, `onBeforeShow`, `onShow`, `onAfterShow`, `onClose`, `onAfterClose`, `onDestroy`, `onBeforeAdjustPosition`, `onDragStart`, `onDrag`, `onDragEnd`, `onResizeStart`, `onResize`, `onResizeEnd`, `onFullscreenEnter`, `onFullscreenLeave`.

## Пример

```js
import { PopupManager } from 'main.popup';

const popup = PopupManager.create({
    id: 'shared-popup',
    content: 'Общее окно',
    closeIcon: true,
});

popup.show();

const samePopup = PopupManager.getPopupById('shared-popup');
samePopup.close();
```

Кнопки из `ui.buttons` и обработчики событий:

```js
import { Popup } from 'main.popup';
import { Button } from 'ui.buttons';

const popup = new Popup({
    id: 'export-popup',
    content: 'Файл готовится.',
    events: {
        onShow: () => {
            console.log('Окно открыто');
        },
        onAfterClose: () => {
            console.log('Окно закрыто');
        },
    },
    buttons: [
        new Button({
            text: 'Отмена',
            onclick: () => {
                popup.close();
            },
        }),
    ],
});

popup.show();
```

## Антипаттерны

### ❌ Несколько одновременных окон через `PopupManager`
```js
// ПЛОХО
PopupManager.create({ id: 'first', content: 'Первое' }).show();
PopupManager.create({ id: 'second', content: 'Второе' }).show();
```
**Почему плохо:** при открытии окна, созданного через `PopupManager.create()`, менеджер закрывает предыдущее окно.
**Как надо:** создавать и показывать несколько окон напрямую через `new Popup()`.

### ❌ `PopupManager.create()` без `id`
```js
// ПЛОХО
PopupManager.create({ content: 'Текст' });
```
**Почему плохо:** при создании через менеджер `id` обязателен, без него окно нельзя получить повторно.
**Как надо:** задавать стабильный `id` вида `deal-actions-popup`.

### ❌ Обращение к DOM после `destroy()`
```js
// ПЛОХО
popup.destroy();
popup.getContentContainer().append(node);
```
**Почему плохо:** после удаления контейнеры окна отвязаны от страницы, изменения не видны пользователю.
**Как надо:** проверять `isDestroyed()` и создавать новый экземпляр при необходимости.

## Исключения и legacy

- Классы кнопок `main.popup` оставлены только для совместимости: новые кнопки создавайте через `ui.buttons`.

## Чек-лист

- [ ] После `destroy()` код не обращается к контейнерам окна?
- [ ] `PopupManager.create()` получает стабильный `id`?
- [ ] Несколько окон создаются через `new Popup()`, а не через менеджер?
- [ ] Кнопки созданы объектами `Button` из `ui.buttons`?
- [ ] Состояние проверяется через `isShown()` и `isDestroyed()`?

## Связанные разделы

- @docs/ui/main/popup-create.md — создание окна.
- @docs/ui/main/popup-options.md — параметры окна.
- @docs/ui/controls/buttons-overview.md — кнопки `ui.buttons`.
