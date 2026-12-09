---
title: "Системное поле ввода ui.system.input"
description: "Компонент Input расширения ui.system.input: параметры value, label, placeholder, error, required, размеры InputSize и оформление InputDesign."
ai_summary: "Input показывает подпись, поле input или textarea, состояние ошибки и служебные элементы. Размеры задает InputSize (Lg, Md, Sm), оформление — InputDesign (Primary, Grey, LightGrey, Disabled, Naked). При rowsQuantity больше 1 создается textarea."
tags: [bitrix, ui, input, javascript, forms]
---

# Системное поле ввода ui.system.input

## Описание

Системное поле ввода — компонент для текстового значения. Он показывает подпись, поле `<input>` или `<textarea>` и состояние ошибки. Компонент поддерживает служебные элементы справа: поиск, очистку, раскрытие списка, копирование и переключатель видимости пароля.

Компонент используют, когда поле нужно оформить по правилам дизайн-системы и поддержать типовые состояния: активное, отключенное, с ошибкой, с выбранными значениями в виде чипов или в режиме кликабельного селектора.

В Bitrix Framework за системное поле ввода отвечает расширение `ui.system.input`. Оно экспортирует классы `Input` и `PasswordInput`, объекты `InputSize` и `InputDesign`, а также Vue-компоненты.

## Границы

- Покрывает: `Input` и `PasswordInput` из `ui.system.input` — `value`, `label`, `placeholder`, `error`, `required`, `InputSize`, `InputDesign`, `rowsQuantity`.
- Не покрывает: очистку, режим селектора, чипы и пароль, методы изменения поля.
- Смежное — `@docs/ui/system/input-actions.md`; методы — `@docs/ui/system/input-methods.md`.

## Как выбрать

- Если нужна одна строка ввода — `rowsQuantity` по умолчанию.
- Если нужен многострочный ввод — `rowsQuantity` больше 1 и подходящий `resize`.
- Если нужен выбор из списка — режим `clickable` вместе с `dropdown`.

## Параметры

Значение и текст:

- `value` — начальное значение поля.
- `label` — подпись над полем.
- `placeholder` — подсказка внутри пустого поля.
- `labelInline` — встроенная подпись на границе поля.
- `type` — тип HTML-поля, по умолчанию `text`; при `password` добавляется кнопка показа и скрытия пароля.
- `error` — текст ошибки; при непустой строке рамка переходит в состояние ошибки.
- `required` — маркер обязательного поля; валидацию компонент не выполняет.

Размер и оформление:

- `size` — размер, по умолчанию `InputSize.Lg` (`l`, `m`, `s`).
- `design` — оформление, по умолчанию `InputDesign.Grey`.
- `center` — выравнивание текста и подписи по центру.
- `stretched` — растягивание в flex-контейнере через `flex: 1`.
- `active` — активная рамка; в режиме не `clickable` компонент также ставит фокус после `render()`.

Иконки и действия:

- `icon` — иконка слева из `ui.icon-set.api.core`.
- `withSearch`, `withClear` — иконки поиска и очистки.
- `dropdown` — стрелка раскрытия списка; меню открывает ваш обработчик.
- `copyable` — кнопка копирования значения.
- `clickable` — режим контейнера-селектора: поле не принимает фокус и вызывает `onClick`.

Многострочный режим: `rowsQuantity` (по умолчанию `1`) и `resize` (`none`, `both`, `horizontal`, `vertical`).

## Пример

```js
import { Input, InputSize, InputDesign } from 'ui.system.input';

const input = new Input({
    label: 'Название',
    placeholder: 'Введите название',
    value: 'Новая сделка',
    onInput: () => {
        console.log(input.getValue());
    },
});

document.getElementById('input-container').append(input.render());
```

```js
import { Input } from 'ui.system.input';

const comment = new Input({
    label: 'Комментарий',
    placeholder: 'Добавьте комментарий',
    rowsQuantity: 5,
    resize: 'vertical',
});

document.getElementById('comment-container').append(comment.render());
```

## Антипаттерны

### ❌ Расчет на валидацию по `required`
```js
// ПЛОХО
new Input({ label: 'Название', required: true });
```
**Почему плохо:** параметр только показывает звездочку, проверку значения компонент не выполняет.
**Как надо:** валидировать значение своим кодом или на сервере, а текст ошибки передавать в `error`.

### ❌ `InputDesign.Disabled` вместо `disabled` в логике
```js
// ПЛОХО
new Input({ value: id, design: InputDesign.Disabled });
```
**Почему плохо:** оформление отключает вид и атрибут `disabled`, но значение все равно нужно проверять на сервере.
**Как надо:** не доверять значению из отключенного поля и валидировать его при обработке формы.

## Чек-лист

- [ ] Не рассчитывает ли код на валидацию по `required`?
- [ ] Задается ли `error` текстом ошибки, а не только оформлением?
- [ ] Проверяется ли значение отключенного поля на сервере?
- [ ] Выбран ли размер из `InputSize` и оформление из `InputDesign`?
- [ ] Задается ли `resize` вместе с `rowsQuantity` больше 1?

## Связанные разделы

- @docs/ui/system/input-actions.md — очистка, селектор, чипы и пароль.
- @docs/ui/system/input-methods.md — методы, события и Vue-компоненты.
- @docs/ui/system/chip.md — чипы внутри поля.
