---
title: "Системный диалог ui.system.dialog: создание"
description: "Модальный диалог Dialog расширения ui.system.dialog: параметры content, title, subtitle, width, hasOverlay, кнопки в нижней панели и статический show()."
ai_summary: "Dialog создает модальное окно по правилам дизайн-системы. content обязателен, title и subtitle формируют шапку, кнопки передают в leftButtons, centerButtons и rightButtons как объекты с render(). Dialog.show(options) создает и сразу открывает окно."
tags: [bitrix, ui, dialog, javascript, system]
---

# Системный диалог ui.system.dialog: создание

## Описание

Системный диалог — модальное окно для сценариев, где нужно показать пользователю отдельный шаг работы: подтверждение действия, форму, настройки или результат операции.

Компонент задает структуру диалога по правилам дизайн-системы: заголовок и подзаголовок, область содержимого, нижнюю панель с кнопками, фон, затемнение страницы и поведение закрытия.

В Bitrix Framework за системный диалог отвечает расширение `ui.system.dialog`. Оно экспортирует класс `Dialog` и объект `DialogBackground`.

Чтобы открыть диалог, создайте экземпляр `Dialog`, передайте DOM-узел в `content` и вызовите `show()`.

## Границы

- Покрывает: `Dialog` из `ui.system.dialog` — `content`, `title`, `subtitle`, `width`, `hasOverlay`, `leftButtons`/`centerButtons`/`rightButtons` и `Dialog.show()`.
- Не покрывает: методы управления открытым диалогом, события, базовое всплывающее окно.
- Смежное — `@docs/ui/system/dialog-control.md`; кнопки — `@docs/ui/controls/buttons-overview.md`.

## Как выбрать

- Если диалогом нужно управлять после открытия — экземпляр `new Dialog(...)` и `show()`.
- Если достаточно показать окно — статический `Dialog.show(options)`.
- Если нужны кнопки в нижней панели — `rightButtons` с объектами, у которых есть `render()`.

## Параметры

- `content` — DOM-узел с содержимым диалога. Обязательный параметр.
- `title` — заголовок. Если не передать `title` и `subtitle`, шапка скрывается.
- `subtitle` — подзаголовок под `title` для короткого уточнения контекста.
- `width` — фиксированная ширина окна в пикселях.
- `hasCloseButton` — кнопка закрытия в шапке; клик закрывает диалог.
- `leftButtons`, `centerButtons`, `rightButtons` — массивы кнопок для нижней панели.
- `hasHorizontalPadding` — горизонтальные отступы области содержимого.
- `hasVerticalPadding` — вертикальные отступы области содержимого.
- `hasOverlay` — затемнение страницы под диалогом.
- `disableScrolling` — блокировка прокрутки страницы на время показа.
- `closeByEsc` — закрытие по клавише `Esc`.
- `closeByClickOutside` — закрытие по клику вне диалога.
- `background` — фон диалога, значения в `DialogBackground`.
- `events` — обработчики событий.

По умолчанию `hasCloseButton`, `hasHorizontalPadding`, `hasVerticalPadding`, `closeByEsc` и `closeByClickOutside` равны `true`, а `hasOverlay` и `disableScrolling` — `false`.

## Пример

```js
import { Dialog } from 'ui.system.dialog';

const content = document.createElement('div');
content.textContent = 'Изменения будут применены ко всем выбранным элементам.';

const dialog = new Dialog({
    title: 'Подтвердите действие',
    subtitle: 'Проверьте параметры перед продолжением',
    content,
    width: 420,
    hasOverlay: true,
});

dialog.show();
```

Статический вызов, когда не нужно управлять диалогом после открытия:

```js
import { Dialog } from 'ui.system.dialog';

const content = document.createElement('div');
content.textContent = 'Настройки сохранены.';

Dialog.show({
    title: 'Готово',
    content,
});
```

Кнопки в нижней панели:

```js
import { Dialog } from 'ui.system.dialog';
import { Button, AirButtonStyle } from 'ui.buttons';

// Создайте DOM-узел для основной области диалога.
const content = document.createElement('div');
content.textContent = 'Отменить действие будет нельзя.';

// Подготовьте кнопки, которые нужно вывести в нижней панели.
const cancelButton = new Button({
    text: 'Отмена',
    useAirDesign: true,
    onclick: () => dialog.hide(),
});

const deleteButton = new Button({
    text: 'Удалить',
    style: AirButtonStyle.FILLED_ALERT,
    useAirDesign: true,
    onclick: () => {
        // Выполните удаление и закройте диалог.
        dialog.hide();
    },
});

const dialog = new Dialog({
    title: 'Удалить элемент',
    content,
    width: 420,
    hasOverlay: true,
    // Передайте кнопки в правую зону нижней панели.
    rightButtons: [
        {
            render: () => deleteButton.render(),
        },
        {
            render: () => cancelButton.render(),
        },
    ],
});

dialog.show();
```

## Антипаттерны

### ❌ Строка в `content`
```js
// ПЛОХО
new Dialog({ title: 'Ошибка', content: 'Текст сообщения' });
```
**Почему плохо:** параметр `content` принимает DOM-узел, строка не будет выведена в области содержимого.
**Как надо:** создавать узел: `const content = document.createElement('div')` и записывать текст в `textContent`.

### ❌ Самодельная нижняя панель внутри `content`
```js
// ПЛОХО
content.append(myFooterWithButtons);
```
**Почему плохо:** теряются отступы, порядок кнопок и поведение нижней панели дизайн-системы.
**Как надо:** передавать кнопки в `leftButtons`, `centerButtons` или `rightButtons`.

## Чек-лист

- [ ] Передается ли DOM-узел в `content`, а не строка?
- [ ] Передаются ли кнопки в `leftButtons`, `centerButtons` или `rightButtons`, а не в `content`?
- [ ] Задается ли `title` или `subtitle`, если шапка нужна?
- [ ] Включен ли `hasOverlay`, если диалог должен выделяться на странице?
- [ ] Используется ли `ui.system.dialog`, а не самодельная разметка модального окна?

## Связанные разделы

- @docs/ui/system/dialog-control.md — закрытие, фон, события и методы.
- @docs/ui/controls/buttons-overview.md — кнопки `ui.buttons`.
- @docs/ui/main/popup-create.md — базовое всплывающее окно.
