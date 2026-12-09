---
title: "Подсказка во Vue 3: директива hint и компонент Hint"
description: "Два расширения подсказок для Vue 3: директива v-hint для готового элемента и компонент Hint со стандартной иконкой, их параметры и обработка HTML."
ai_summary: "Директива hint из ui.vue3.directives.hint вешается на существующий элемент и принимает text, html, position, popupOptions, timeout и interactivity. Компонент Hint из ui.vue3.components.hint выводит стандартную иконку и принимает text, size, outline, icon, iconName."
tags: [bitrix, ui, hint, vue, javascript]
---

# Подсказка во Vue 3: директива hint и компонент Hint

## Описание

Для Vue 3 доступны два отдельных расширения. Директива `hint` из `ui.vue3.directives.hint` подходит для существующего элемента. Компонент `Hint` из `ui.vue3.components.hint` выводит стандартную иконку подсказки.

Директиву выбирают, когда нужны задержка перед показом, интерактивность или подсказка на готовом элементе интерфейса. Компонент выбирают, когда нужна стандартная иконка подсказки рядом с текстом.

В директиву можно передать строку, объект с параметрами или функцию, которая возвращает параметры подсказки.

## Границы

- Покрывает: директиву `hint` из `ui.vue3.directives.hint` и компонент `Hint` из `ui.vue3.components.hint`.
- Не покрывает: подсказки в обычной HTML-разметке, отдельный менеджер `BX.UI.Hint`.
- Смежное — `@docs/ui/controls/hint-markup.md`, `@docs/ui/controls/hint-manager.md`.

## Как выбрать

- Подсказка на готовом элементе, с задержкой или интерактивностью — директива `v-hint`.
- Нужна стандартная иконка рядом с текстом — компонент `Hint`.

## Параметры

Параметры директивы `v-hint`:

- `text` (`string`) — текст подсказки, HTML-символы экранируются.
- `html` (`string`) — HTML-разметка подсказки. Только для доверенного содержимого.
- `position` (`string`) — положение подсказки; `top` показывает ее над элементом, по умолчанию — под элементом.
- `popupOptions` (`object`) — дополнительные параметры `main.popup`.
- `timeout` (`number`) — задержка перед показом в миллисекундах. По умолчанию `0`.
- `interactivity` (`boolean`) — разрешает перевести курсор внутрь подсказки. По умолчанию `false`.

Компонент `Hint` принимает `text`, `html`, `position`, `size`, `outline`, `icon`, `iconName` и `popupOptions`. По умолчанию `text` и `html` — пустые строки, `position` — `bottom`, `size` и `iconName` — `null`, `outline` — `false`, `icon` — `true`.

## Пример

Директива на готовом элементе:

```js
import { hint } from 'ui.vue3.directives.hint';

export const ExampleComponent = {
    directives: {
        hint,
    },
    template: `
        <span v-hint="{ text: 'Настройка применяется после сохранения.' }">
            Наведите курсор
        </span>
    `,
};
```

Интерактивная подсказка с HTML:

```js
import { hint } from 'ui.vue3.directives.hint';

export const ExampleComponent = {
    directives: {
        hint,
    },
    template: `
        <span
            v-hint="{
                html: 'Подробнее в <a href=&quot;/help/&quot;>справке</a>.',
                position: 'top',
                timeout: 300,
                interactivity: true,
            }"
        >
            Подробнее
        </span>
    `,
};
```

Компонент со стандартной иконкой:

```js
import { Hint } from 'ui.vue3.components.hint';

export const ExampleComponent = {
    components: {
        Hint,
    },
    template: `
        <Hint
            text="Настройка применяется после сохранения."
            position="top"
        />
    `,
};
```

## Антипаттерны

### ❌ Пользовательские данные в параметре `html`
```js
// ПЛОХО
v-hint="{ html: `<b>${userComment}</b>` }"
```
**Почему плохо:** значение вставляется в подсказку как разметка, поэтому комментарий пользователя может выполнить скрипт.
**Как надо:** передавать такие данные в `text`, где HTML экранируется, либо предварительно экранировать строку на сервере.

### ❌ Директива без регистрации в компоненте
```js
// ПЛОХО
export const ExampleComponent = {
    template: `<span v-hint="'Текст'"></span>`,
};
```
**Почему плохо:** без `directives: { hint }` Vue не знает директиву, и подсказка не появится.
**Как надо:** импортировать `hint` из `ui.vue3.directives.hint` и зарегистрировать ее в компоненте.

## Чек-лист

- [ ] Директива зарегистрирована в `directives` компонента?
- [ ] Пользовательские данные переданы в `text`, а не в `html`?
- [ ] Для параметра `html` используется только доверенная разметка?
- [ ] Задержка задана в миллисекундах через `timeout`?
- [ ] Для интерактивной подсказки включен `interactivity`?

## Связанные разделы

- @docs/ui/controls/hint-markup.md — подсказки в обычной HTML-разметке.
- @docs/ui/controls/hint-manager.md — динамическая разметка и отдельный менеджер.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue 3 в Bitrix Framework.
