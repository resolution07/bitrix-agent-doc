---
title: "Поле ввода: очистка, селектор, чипы и пароль"
description: "Сценарии ui.system.input: очистка withClear, режим clickable для селектора, чипы chips с onChipClick и onChipClear, пароль через PasswordInput."
ai_summary: "withClear показывает иконку очистки, компонент сам вызывает setValue('') и не будит onInput. Режим clickable снимает фокус и вызывает onClick — так поле работает как селектор. Массив chips выводит значения чипами, PasswordInput добавляет кнопку показа пароля."
tags: [bitrix, ui, input, chips, javascript, forms]
---

# Поле ввода: очистка, селектор, чипы и пароль

## Описание

Помимо ввода текста `Input` закрывает типовые сценарии форм: очистку значения, выбор из внешнего списка, показ выбранных значений чипами и ввод пароля.

Передайте `withClear: true`, чтобы показать иконку очистки. В JS-классе компонент сам очищает поле и затем вызывает обработчик `onClear`. Обработчик `onInput` при очистке через иконку не вызывается: компонент вызывает `setValue('')`, а не событие пользовательского ввода.

Режим `clickable` подходит для поля, которое открывает меню, диалог или другой внешний выбор значения. При попытке сфокусировать поле компонент снимает фокус и вызывает `onClick`. Стрелка `dropdown` не открывает список сама — она только показывает, что у поля есть связанный сценарий выбора.

## Границы

- Покрывает: сценарии `Input` — `withClear` и `onClear`, режим `clickable`, `chips` с `onChipClick` и `onChipClear`, `PasswordInput`, `copyable`.
- Не покрывает: общие параметры поля, методы и Vue-компоненты, параметры чипов.
- Смежное — `@docs/ui/system/input.md`; параметры чипов — `@docs/ui/system/chip.md`.

## Как выбрать

- Если поле открывает внешний список или диалог — `clickable: true` вместе с `dropdown`.
- Если поле только вводит текст — обычный режим без `clickable`.
- Если нужно показать выбранные значения — `chips` с `onChipClear`.
- Если нужен ввод пароля — `type: 'password'` или `PasswordInput`.

## Параметры

- `withClear` — иконка очистки справа.
- `onClear` — обработчик клика по иконке очистки.
- `clickable` — режим контейнера-селектора без фокуса.
- `dropdown` — стрелка раскрытия списка.
- `onClick` — клик по контейнеру поля.
- `chips` — массив параметров чипов из `ui.system.chip`.
- `onChipClick` — клик по чипу; получает настройки чипа и событие.
- `onChipClear` — клик по очистке чипа.
- `type: 'password'` — тип поля пароля с кнопкой показа.
- `copyable` — кнопка копирования значения.
- `onCopy` — клик по кнопке копирования.

Размер чипов подбирается автоматически по размеру поля, а в отключенном поле чипы отображаются как недоступные.

## Пример

Очистка:

```js
import { Input } from 'ui.system.input';

const input = new Input({
    value: 'CRM',
    withClear: true,
    onClear: () => {
        console.log('Значение очищено');
    },
});
```

Поле-селектор:

```js
import { Input } from 'ui.system.input';

const selector = new Input({
    label: 'Ответственный',
    value: 'Иван Иванов',
    clickable: true,
    dropdown: true,
    onClick: () => {
        // Откройте список пользователей.
    },
});

document.getElementById('selector-container').append(selector.render());
```

Чипы и пароль:

```js
import { Input, InputSize } from 'ui.system.input';

const input = new Input({
    size: InputSize.Md,
    label: 'Теги',
    placeholder: 'Добавить тег',
    chips: [
        { text: 'Design', withClear: true },
        { text: 'System', withClear: true },
        { text: 'Chip' },
    ],
    onChipClick: (chipOptions) => {
        console.log('Клик по чипу', chipOptions.text);
    },
    onChipClear: (chipOptions) => {
        console.log('Очистить чип', chipOptions.text);
    },
});

document.getElementById('tags-container').append(input.render());
```

```js
import { PasswordInput, InputSize } from 'ui.system.input';

const password = new PasswordInput({
    label: 'Пароль приложения',
    placeholder: 'Введите пароль',
    size: InputSize.Md,
    copyable: true,
});
```

## Антипаттерны

### ❌ Реакция на очистку через `onInput`
```js
// ПЛОХО
new Input({ withClear: true, onInput: () => validate() });
```
**Почему плохо:** при клике по иконке `onInput` не вызывается, поэтому проверка не выполнится.
**Как надо:** обрабатывать очистку в `onClear`.

### ❌ Открытие списка по клику на стрелку без `clickable`
```js
// ПЛОХО
new Input({ dropdown: true, onClick: openList });
```
**Почему плохо:** поле получает фокус и ведет себя как обычный ввод, клик по контейнеру не срабатывает как селектор.
**Как надо:** включать `clickable: true` вместе с `dropdown`.

### ❌ Ожидание, что `PasswordInput` скроет значение от кода
```js
// ПЛОХО
const value = document.querySelector('input[type=password]').value;
```
**Почему плохо:** кнопка показа лишь переключает тип поля, значение остается доступным в DOM.
**Как надо:** не передавать секреты в открытом виде в разметку и не хранить их в data-атрибутах.

## Чек-лист

- [ ] Обрабатывается ли очистка в `onClear`, а не в `onInput`?
- [ ] Включен ли `clickable`, если клик по полю открывает список?
- [ ] Не попадает ли пароль в разметку или data-атрибуты?
- [ ] Передаются ли чипы массивом параметров `ui.system.chip`, а не готовыми узлами?
- [ ] Задается ли `copyable` только там, где значение нужно копировать?

## Связанные разделы

- @docs/ui/system/input.md — параметры поля ввода.
- @docs/ui/system/input-methods.md — методы и Vue-компоненты.
- @docs/ui/system/chip.md — параметры чипов.
