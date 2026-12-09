---
title: "Обработчики и изменение окна MessageBox"
description: "Поведение кнопок MessageBox: возврат true, false и Promise, состояние ожидания, методы setTitle, setMessage, setOkCaption и close после создания окна."
ai_summary: "onOk, onCancel, onYes и onNo получают экземпляр, кнопку и событие. Если обработчик не задан или вернул true, окно закрывается; при false остается открытым; при Promise кнопка переходит в ожидание. После создания окно меняют методами setTitle, setMessage и set-подписями."
tags: [bitrix, ui, dialogs, messagebox, javascript, events]
---

# Обработчики и изменение окна MessageBox

## Описание

Для `new MessageBox` и `MessageBox.show` обработчики задаются в объекте параметров: `onOk`, `onCancel`, `onYes`, `onNo`. По умолчанию значение каждого параметра — `null`.

Обработчик получает три аргумента: экземпляр `MessageBox`, кнопку и событие нажатия.

Поведение кнопки зависит от результата обработчика: если обработчик не задан, окно закрывается; если вернул `true` — тоже закрывается; если `false` — остается открытым; если вернул `Promise` или `BX.Promise` — кнопка переходит в состояние ожидания. При успехе асинхронной операции окно закрывается, при ошибке остается открытым. На время выполнения обработчика кнопка блокируется, что защищает от повторного нажатия.

## Границы

- Покрывает: обработчики `onOk`, `onCancel`, `onYes`, `onNo`, их аргументы и результат, методы `show()`, `close()`, `setTitle()`, `setMessage()`, `set*Caption()`.
- Не покрывает: наборы кнопок `MessageBoxButtons`, создание окна и его параметры.
- Смежное — `@docs/ui/dialogs/messagebox.md`; кнопки — `@docs/ui/controls/buttons-overview.md`.

## Как выбрать

- Окном нужно управлять после открытия — `new MessageBox()` и `show()`; разовое сообщение — `MessageBox.show()`.

## Параметры

Методы экземпляра `MessageBox`:

- `show()` — показывает созданное окно.
- `close()` — закрывает окно.
- `setTitle(title)` — меняет заголовок.
- `setMessage(message)` — меняет сообщение.
- `setOkCaption()`, `setCancelCaption()`, `setYesCaption()`, `setNoCaption()` — меняют подписи стандартных кнопок.

Статические методы: `MessageBox.alert()`, `MessageBox.confirm()`, `MessageBox.show(options)`, `MessageBox.create(options)` — последний создает экземпляр без показа.

## Пример

```js
import { MessageBox } from 'ui.dialogs.messagebox';

const messageBox = new MessageBox({
    message: 'Удалить элемент?',
    buttons: BX.UI.Dialogs.MessageBoxButtons.OK_CANCEL,
    onOk: (box, button, event) => {
        return BX.ajax.runAction('example.Item.delete', {
            data: {
                id: 42,
            },
        });
    },
    onCancel: () => true,
});

messageBox.show();
```

Окно с собственными кнопками:

```js
import { MessageBox } from 'ui.dialogs.messagebox';

const messageBox = new MessageBox({
    message: 'Выберите действие.',
    buttons: [
        new BX.UI.Button({
            text: 'Архивировать',
            color: BX.UI.Button.Color.PRIMARY,
            events: {
                click: () => messageBox.close(),
            },
        }),
    ],
});

messageBox.show();
```

Изменение окна после открытия:

```js
const messageBox = new MessageBox({
    message: 'Идет проверка данных.',
    buttons: BX.UI.Dialogs.MessageBoxButtons.OK,
});

messageBox.show();
messageBox.setTitle('Готово');
messageBox.setMessage('Данные проверены.');
messageBox.setOkCaption('Закрыть');
// Подписи остальных кнопок меняют `setCancelCaption()`, `setYesCaption()` и `setNoCaption()`.
```

## Антипаттерны

### ❌ Возврат `undefined` из асинхронного обработчика
```js
// ПЛОХО
onOk: () => { BX.ajax.runAction('item.delete', { data: { id: 42 } }); }
```
**Почему плохо:** обработчик ничего не возвращает, окно закрывается сразу, а запрос может завершиться ошибкой — пользователь не узнает о ней.
**Как надо:** возвращать `Promise`, чтобы кнопка ждала результата: `onOk: () => BX.ajax.runAction(...)`.

### ❌ Управление окном через `MessageBox.show()`
```js
// ПЛОХО
const box = MessageBox.show({ message: 'Текст' });
box.close();
```
**Почему плохо:** `MessageBox.show(options)` не возвращает экземпляр окна, поэтому закрыть его из кода нельзя.
**Как надо:** создавать `new MessageBox(...)` и вызывать `show()` у экземпляра.

### ❌ Массив кнопок вместе с `onOk`
```js
// ПЛОХО
buttons: [new BX.UI.Button({ text: 'Да' })],
onOk: save,
```
**Почему плохо:** для собственных кнопок стандартные обработчики не вызываются, действие не выполнится.
**Как надо:** вешать обработчик в `events.click` самой кнопки.

## Чек-лист

- [ ] Асинхронный обработчик возвращает `Promise`, а не `undefined`?
- [ ] Для собственных кнопок обработчик задан в `events.click`, а не в `onOk`?
- [ ] Окно, которым управляют из кода, создается через `new MessageBox()`?
- [ ] Возврат `false` из обработчика оставляет окно открытым осознанно?
- [ ] Подписи кнопок меняются методами `set*Caption()` после создания?

## Связанные разделы

- @docs/ui/dialogs/messagebox.md — создание окна и параметры.
- @docs/ui/controls/buttons-overview.md — кнопки `BX.UI.Button` и `ui.buttons`.
