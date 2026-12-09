---
title: "Окно сообщения ui.dialogs.messagebox"
description: "Модальное окно MessageBox: методы alert, confirm и show, параметры message, title, buttons, modal, minWidth, а также наборы MessageBoxButtons."
ai_summary: "ui.dialogs.messagebox экспортирует MessageBox и MessageBoxButtons. alert() показывает окно с OK, confirm() — с OK и Отмена, show(options) создает окно по объекту настроек. Кнопки задают значением MessageBoxButtons или массивом кнопок BX.UI.Button."
tags: [bitrix, ui, dialogs, messagebox, javascript]
---

# Окно сообщения ui.dialogs.messagebox

## Описание

`ui.dialogs.messagebox` — модальное окно для сообщения, подтверждения действия или выбора ответа. Компонент подходит для сценариев, где разработчику нужно показать короткий текст и обработать нажатие на кнопку `OK`, `Отмена`, `Да` или `Нет`.

В расширении доступны класс `MessageBox` и объект `MessageBoxButtons`. `MessageBox` создает окно и задает заголовок, текст, размеры и обработчики кнопок. `MessageBoxButtons` содержит наборы стандартных кнопок для информационного сообщения, подтверждения и выбора ответа.

`MessageBox.alert()` возвращает экземпляр `MessageBox`, а `MessageBox.show(options)` — нет. Создавайте экземпляр, когда после открытия нужно управлять окном из кода.

## Границы

- Покрывает: `MessageBox`, `MessageBoxButtons`, методы `alert()`, `confirm()`, `show()`, параметры `message`, `title`, `buttons`, `modal`, `popupOptions`, `minWidth`.
- Не покрывает: поведение обработчиков кнопок и изменение окна после открытия.
- Смежное — `@docs/ui/dialogs/messagebox-control.md`; всплывающие окна — `@docs/ui/main/popup-options.md`.

## Как выбрать

- После открытия окно нужно менять — `alert()` или `new MessageBox`; разовое сообщение — `show(options)`.

## Параметры

Порядок аргументов `alert()`:

```js
MessageBox.alert(message, onOk, okCaption);
MessageBox.alert(message, title, onOk, okCaption);
```

Порядок аргументов `confirm()`:

```js
MessageBox.confirm(message, onOk, okCaption, onCancel, cancelCaption, useAirDesign);
MessageBox.confirm(message, title, onOk, okCaption, onCancel, cancelCaption, useAirDesign);
```

Параметры объекта `options`:

- `message` — содержимое окна: строка, `Element` или `Node`. По умолчанию `null`.
- `title` — заголовок; при заголовке включается увеличенный размер кнопок и кнопка закрытия, если `popupOptions.closeIcon` не задан.
- `buttons` — набор из `MessageBoxButtons` или массив кнопок `BX.UI.Button`. По умолчанию `[]`.
- `modal` — затемнение страницы. По умолчанию `true`.
- `popupOptions` — дополнительные настройки окна; имеют приоритет над внутренними.
- `minWidth` (`300`), `minHeight` (`130`), `maxWidth` (`400`) — размеры в пикселях; при увеличенных кнопках `400`, `200`, `420`.
- `cacheable` — сохранение разметки между открытиями. По умолчанию `false`.
- `mediumButtonSize` — размер кнопок; без `title` увеличенный размер не включается.
- `useAirDesign` — оформление Air Design.
- `okCaption`, `cancelCaption`, `yesCaption`, `noCaption` — подписи кнопок.

Наборы `MessageBoxButtons`: `OK`, `CANCEL`, `YES`, `NO`, `OK_CANCEL`, `YES_NO`, `YES_CANCEL`, `YES_NO_CANCEL`, `NONE`.

## Пример

```js
import { MessageBox } from 'ui.dialogs.messagebox';

MessageBox.alert('Настройки сохранены.');
```

```js
import { MessageBox } from 'ui.dialogs.messagebox';

MessageBox.confirm(
    'Удалить элемент?',
    (messageBox) => {
        return BX.ajax.runAction('example.Item.delete', {
            data: {
                id: 42,
            },
        });
    },
    'Удалить',
);
```

```js
import { MessageBox } from 'ui.dialogs.messagebox';

MessageBox.show({
    title: 'Заявка отправлена',
    message: 'Ответственный получит уведомление.',
    modal: true,
    buttons: BX.UI.Dialogs.MessageBoxButtons.OK,
});
```

## Антипаттерны

### ❌ Объект вместо сообщения в `alert()`
```js
// ПЛОХО
MessageBox.alert({ text: 'Готово' });
```
**Почему плохо:** первый аргумент — сообщение (строка или DOM-узел), объект не будет показан.
**Как надо:** передавать строку или узел, а настройки — в `MessageBox.show(options)`.

### ❌ `MessageBoxButtons.NONE` с расчетом на `onOk`
```js
// ПЛОХО
MessageBox.show({ message: 'Текст', buttons: MessageBoxButtons.NONE, onOk: save });
```
**Почему плохо:** при `NONE` в окне нет стандартных кнопок, и обработчики `onOk`, `onCancel`, `onYes`, `onNo` не сработают.
**Как надо:** передавать свой массив кнопок `BX.UI.Button` с обработчиками.

## Чек-лист

- [ ] В `alert()` первым аргументом передается сообщение, а не объект?
- [ ] При `MessageBoxButtons.NONE` переданы свои кнопки `BX.UI.Button`?
- [ ] Окно, которым управляют из кода, создается через `new MessageBox()`?
- [ ] `message` задан строкой, `Element` или `Node`?
- [ ] `popupOptions` не конфликтуют с размерами окна без необходимости?

## Связанные разделы

- @docs/ui/dialogs/messagebox-control.md — обработчики кнопок и изменение окна.
- @docs/ui/main/popup-options.md — параметры всплывающего окна.
- @docs/ui/system/dialog.md — модальный диалог в системном оформлении.
