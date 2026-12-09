---
title: "Управление системным диалогом и его события"
description: "Методы Dialog: show, hide, setTitle, setContent, setRightButtons, события onShow и onAfterHide, фон DialogBackground и настройка сценариев закрытия."
ai_summary: "Диалог закрывают методами hide() и настраивают флагами hasCloseButton, closeByEsc, closeByClickOutside. setTitle, setSubtitle, setContent и set-методы кнопок обновляют открытый диалог. Фон задает DialogBackground.default или DialogBackground.vibrant."
tags: [bitrix, ui, dialog, javascript, events]
---

# Управление системным диалогом и его события

## Описание

После создания экземпляра используйте методы `Dialog`, чтобы открыть, закрыть или обновить уже созданный диалог. Если диалог открыт, изменения заголовка и содержимого применяются сразу.

По умолчанию диалог закрывается по кнопке в шапке, клавише `Esc` и клику вне окна. Эти сценарии можно отключить отдельно: например, когда в форме есть несохраненные данные.

Фон задается параметром `background`: `DialogBackground.default` — основной фон, `DialogBackground.vibrant` — вариант с размытием для диалога поверх затемненной страницы.

## Границы

- Покрывает: методы `Dialog` — `show`, `hide`, `setTitle`, `setSubtitle`, `setContent`, `setRightButtons`, события `onShow` и `onAfterHide`, фон `DialogBackground`.
- Не покрывает: параметры конструктора, кнопки нижней панели, базовое всплывающее окно.
- Смежное — `@docs/ui/system/dialog.md`; события попапа — `@docs/ui/main/popup-manage.md`.

## Как выбрать

- Если в форме есть несохраненные данные — отключить `hasCloseButton`, `closeByEsc`, `closeByClickOutside` и оставить свою кнопку.
- Если диалог показывается поверх затемненной страницы — `background: DialogBackground.vibrant`.
- Если нужно обновить открытый диалог — `setTitle()` и `setContent()` без пересоздания.

## Параметры

Методы `Dialog`:

- `show()` — открывает диалог.
- `hide()` — закрывает диалог.
- `setTitle(title)` — меняет заголовок.
- `setSubtitle(subtitle)` — меняет подзаголовок.
- `setContent(content)` — заменяет DOM-узел в области содержимого.
- `setLeftButtons(buttons)`, `setCenterButtons(buttons)`, `setRightButtons(buttons)` — заменяют кнопки в зонах нижней панели.

События в параметре `events`:

- `onShow` — вызывается при показе диалога.
- `onAfterShow` — вызывается после показа.
- `onHide` — вызывается при закрытии.
- `onAfterHide` — вызывается после закрытия.

## Пример

Отключение сценариев закрытия:

```js
import { Dialog } from 'ui.system.dialog';

const content = document.createElement('div');
content.textContent = 'Форма содержит несохраненные данные.';

const dialog = new Dialog({
    title: 'Заполните обязательные поля',
    content,
    hasCloseButton: false,
    closeByEsc: false,
    closeByClickOutside: false,
    hasOverlay: true,
});

dialog.show();
```

Фон с размытием и события:

```js
import { Dialog, DialogBackground } from 'ui.system.dialog';

const content = document.createElement('div');
content.textContent = 'Выберите формат файла.';

const dialog = new Dialog({
    title: 'Экспорт',
    content,
    background: DialogBackground.vibrant,
    hasOverlay: true,
    events: {
        onShow: () => {
            console.log('Диалог открыт');
        },
        onAfterHide: () => {
            console.log('Диалог закрыт');
        },
    },
});

dialog.show();
```

Обновление открытого диалога:

```js
dialog.show();

const result = document.createElement('div');
result.textContent = 'Данные подготовлены.';

dialog.setTitle('Готово');
dialog.setContent(result);
```

## Антипаттерны

### ❌ `setContent()` со строкой
```js
// ПЛОХО
dialog.setContent('Данные подготовлены.');
```
**Почему плохо:** метод заменяет DOM-узел содержимого, строка не отобразится.
**Как надо:** создавать элемент и передавать его: `dialog.setContent(result)`.

### ❌ Запрет закрытия без альтернативного выхода
```js
// ПЛОХО
new Dialog({ content, hasCloseButton: false, closeByEsc: false, closeByClickOutside: false });
```
**Почему плохо:** если в нижней панели нет кнопки, пользователь не сможет закрыть диалог.
**Как надо:** оставлять хотя бы одну кнопку с `dialog.hide()`.

### ❌ Удаление узла диалога из DOM вручную
```js
// ПЛОХО
document.querySelector('.ui-system-dialog').remove();
```
**Почему плохо:** компонент хранит ссылки на узлы и обработчики, прямое удаление ломает его состояние.
**Как надо:** закрывать диалог через `hide()`, а затемнения и прокрутку возвращает сам компонент.

## Чек-лист

- [ ] Закрывается ли диалог через `hide()`, а не удалением узла из DOM?
- [ ] Передается ли в `setContent()` DOM-узел, а не строка?
- [ ] Остается ли у пользователя способ закрыть диалог при отключенных сценариях?
- [ ] Подписаны ли обработчики через `events` с именами `onShow`, `onAfterHide`?
- [ ] Задается ли `background` значением из `DialogBackground`?

## Связанные разделы

- @docs/ui/system/dialog.md — создание диалога и кнопки.
- @docs/ui/system/alert.md — встроенный блок уведомления.
- @docs/ui/main/popup-manage.md — события всплывающего окна.
