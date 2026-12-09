---
title: "Методы, события и Vue-версии поля ввода"
description: "Методы Input: setValue, getValue, setError, addChip, removeChip, события onClick, onFocus, onInput, onCopy, а также BInput и PasswordField для Vue."
ai_summary: "Input меняют методами setValue, setLabel, setPlaceholder, setType, setError, setSize, setDesign и set-методами служебных элементов. Чипы добавляют addChip и удаляют removeChip. Vue-компонент BInput работает с v-model и генерирует update:modelValue."
tags: [bitrix, ui, input, javascript, vue]
---

# Методы, события и Vue-версии поля ввода

## Описание

Используйте методы `Input`, чтобы читать и менять состояние после вызова `render()`. Методы изменения применяются к уже созданному DOM-узлу.

Для Vue доступны компоненты из пространства `Vue` расширения `ui.system.input` и из отдельного расширения `ui.system.input.vue`. Vue-версия `BInput` генерирует событие `update:modelValue`, когда пользователь меняет значение, — это нужно для работы директивы `v-model`.

## Границы

- Покрывает: методы и события `Input` — `setValue`, `getValue`, `setError`, `addChip`, `removeChip`, `focus`, `destroy`, а также `BInput` и `PasswordField`.
- Не покрывает: параметры конструктора, сценарии очистки и пароля, класс `Input` в отрыве от Vue.
- Смежное — `@docs/ui/system/input.md`; работа с Vue 3 — `@docs/advanced/vue/bitrixvue-overview.md`.

## Как выбрать

- Если нужен полный набор методов и событий — класс `Input`.
- Если интерфейс на Vue с `v-model` — `BInput`, для пароля — `PasswordField`.

## Параметры

Основные методы:

- `render()` — корневой DOM-узел; повторный вызов возвращает тот же узел.
- `destroy()` — удаляет поле со страницы.
- `focus()`, `blur()` — фокус; `focus()` не работает в режиме `clickable`.
- `setValue(value)` и `getValue()` — значение.
- `setLabel(value)`, `setPlaceholder(value)`, `setType(value)` — подпись, подсказка, тип.
- `setError(value)` и `getError()` — текст ошибки.
- `setSize(value)`, `setDesign(value)`, `setIcon(value)` — размер, оформление, левая иконка.
- `setLabelInline(value)`, `setRequired(value)` — встроенная подпись и маркер обязательности.
- `setWithSearch(value)`, `setWithClear(value)`, `setDropdown(value)`, `setCopyable(value)` — служебные элементы.
- `addChip(chipOptions)`, `removeChip(chipOptions)`, `removeChips()` — чипы.

События: `onClick`, `onFocus`, `onBlur`, `onInput`, `onClear`, `onCopy`, `onChipClick`, `onChipClear`.

У `BInput` события `copy` нет: при `copyable` компонент сам копирует значение. Очистка генерирует только событие `clear`, поэтому `modelValue` нужно очищать в обработчике. Через `ref` доступен только метод `focus()`.

## Пример

```js
import { Input, InputDesign } from 'ui.system.input';

const input = new Input({ value: 'Новая сделка' });
document.getElementById('input-container').append(input.render());

input.setError('Укажите название короче 100 символов');
input.setDesign(InputDesign.Primary);
```

```js
import { BInput, InputSize, InputDesign } from 'ui.system.input.vue';

export const ExampleComponent = {
    components: {
        BInput,
    },
    setup() {
        return {
            InputSize,
            InputDesign,
        };
    },
    data() {
        return {
            value: '',
        };
    },
    template: `
        <BInput
            v-model="value"
            label="Название"
            placeholder="Введите название"
            :size="InputSize.Lg"
            :design="InputDesign.Grey"
            withClear
            @clear="value = ''"
        />
    `,
};
```

```js
import { PasswordField } from 'ui.system.input.vue';

export const ExampleComponent = {
    components: {
        PasswordField,
    },
    data()
    {
        return {
            password: '',
        };
    },
    template: `
        <PasswordField
            v-model="password"
            label="Пароль приложения"
            :copyable="true"
        />
    `,
};
```

## Антипаттерны

### ❌ Вызов методов до `render()`
```js
// ПЛОХО
const input = new Input({ value: 'Текст' });
input.setError('Ошибка');
input.getWrapper().classList.add('custom');
```
**Почему плохо:** до отрисовки у экземпляра нет DOM-узла, поэтому методы изменения и `getWrapper()` бесполезны.
**Как надо:** сначала вызывать `render()`, затем менять состояние.

### ❌ Очистка значения без обновления `modelValue` во Vue
```js
// ПЛОХО
<BInput v-model="value" withClear />
```
**Почему плохо:** клик по иконке генерирует только событие `clear`, а связанная переменная остается прежней.
**Как надо:** очищать значение в обработчике: `@clear="value = ''"`.

### ❌ `removeChip()` с новым объектом
```js
// ПЛОХО
input.removeChip({ text: 'Design' });
```
**Почему плохо:** метод ищет чип по тому же объекту настроек, который был добавлен, и новый объект не совпадет.
**Как надо:** сохранять переданный объект параметров чипа и передавать его же в `removeChip()`.

## Чек-лист

- [ ] Вызываются ли сеттеры после `render()`?
- [ ] Очищается ли `modelValue` в обработчике `@clear` у `BInput`?
- [ ] Передается ли в `removeChip()` тот же объект, который был добавлен?
- [ ] Не вызывается ли `focus()` в режиме `clickable`?
- [ ] Не ожидается ли от `BInput` события `copy`?

## Связанные разделы

- @docs/ui/system/input.md — параметры поля.
- @docs/ui/system/input-actions.md — очистка, селектор, чипы и пароль.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue 3.
