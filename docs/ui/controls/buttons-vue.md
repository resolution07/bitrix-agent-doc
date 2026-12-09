---
title: "Кнопка во Vue: ui.vue3.components.button"
description: "Vue-компонент Button из ui.vue3.components.button: свойства text, size, style, state, loading, leftIcon, счетчики, события и обновление при изменении props."
ai_summary: "ui.vue3.components.button экспортирует Vue-компонент Button на основе Air-кнопки. Свойства: text, link, size, state, style, disabled, loading, type, leftIcon, leftCounterValue, rightCounterValue, dropdown, wide, collapsed, noCaps, shimmer. Компонент всегда включает Air Design, поэтому style задается AirButtonStyle, а не ButtonColor."
tags: [bitrix, ui, buttons, vue, javascript, air-design]
---

# Кнопка во Vue: ui.vue3.components.button

## Описание

Расширение `ui.vue3.components.button` экспортирует Vue-компонент `Button`. Компонент создает Air-кнопку на основе класса `Button` из `ui.buttons`, поэтому использует те же размеры, состояния, стили Air-кнопки и наборы иконок.

Если вы подключаете Vue-компонент из PHP, загрузите расширение `ui.vue3.components.button`.

```php
\Bitrix\Main\UI\Extension::load('ui.vue3.components.button');
```

## Границы

- Покрывает: Vue-компонент `Button` из `ui.vue3.components.button`, его свойства, событие `click` и обновление при изменении props.
- Не покрывает: JavaScript-класс `Button`, Vue-директивы подсказок, PHP-рендер кнопки.
- Смежное — `@docs/ui/controls/buttons-air-design.md`, `@docs/advanced/vue/bitrixvue-overview.md`.

## Как выбрать

- Кнопка в Vue 3 — компонент `ui.vue3.components.button`; в остальном коде — `Button` из `ui.buttons`.
- Нужно меню — создавайте его отдельно, свойство `dropdown` только рисует признак.

## Параметры

| Свойство | Тип | Описание |
| --- | --- | --- |
| `id` | `string` | HTML-атрибут `id`. Если `idKey` не передан, становится внутренним идентификатором `Button` |
| `idKey` | `string` | Внутренний идентификатор объекта `Button` отдельно от HTML-атрибута |
| `class` | `string` | CSS-классы кнопки при создании компонента |
| `text` | `string` | Текст кнопки |
| `link` | `string` | Создает кнопку-ссылку |
| `size` | `ButtonSize` | Размер кнопки |
| `state` | `ButtonState` | Состояние кнопки |
| `style` | `AirButtonStyle` | Стиль Air-кнопки. По умолчанию `null`, при этом используется `FILLED` |
| `disabled` | `boolean` | Отключает кнопку |
| `loading` | `boolean` | Показывает ожидание и блокирует кнопку |
| `type` | `string` | HTML-атрибут `type`: `button`, `submit`, `reset`. По умолчанию `button` |
| `leftIcon` | `ButtonIcon` или строка | Иконка слева из `ButtonIcon` или наборов `Set` и `Outline` |
| `collapsedIcon` | `ButtonIcon` | Иконка свернутой кнопки |
| `leftCounterValue`, `rightCounterValue` | `number` | Значения счетчиков; `0` удаляет счетчик |
| `dropdown` | `boolean` | Визуальный признак меню. Компонент не создает меню |
| `wide`, `collapsed`, `shimmer` | `boolean` | Растягивание, сворачивание и эффект перелива |
| `noCaps` | `boolean` | Преобразование текста в верхний регистр. По умолчанию `true` |
| `removeLeftCorners`, `removeRightCorners` | `boolean` | Убирают скругления с стороны |
| `dataset` | `object` | `data-*`-атрибуты |

Компонент генерирует событие `click` без аргументов. При изменении свойств он обновляет содержимое и состояние (`text`, `state`, `disabled`, `loading`, `leftIcon`, `collapsedIcon`, счетчики) и оформление (`size`, `style`, `dropdown`, `wide`, `collapsed`, `noCaps`, `removeLeftCorners`, `removeRightCorners`, `shimmer`, `type`). Свойства `id`, `idKey`, `class`, `link` и `dataset` применяются только при создании.

## Пример

```js
import {
    Button,
    AirButtonStyle,
    ButtonSize,
} from 'ui.vue3.components.button';

export const SaveButton = {
    components: {
        Button,
    },
    setup(): Object
    {
        return {
            AirButtonStyle,
            ButtonSize,
        };
    },
    data(): Object
    {
        return {
            isLoading: false,
        };
    },
    methods: {
        handleClick()
        {
            this.isLoading = true;
        },
    },
    template: `
        <Button
            text="Сохранить"
            :style="AirButtonStyle.FILLED"
            :size="ButtonSize.MEDIUM"
            :loading="isLoading"
            :rightCounterValue="3"
            @click="handleClick"
        />
    `,
};
```

После завершения асинхронной операции присвойте `isLoading` значение `false`, чтобы выключить состояние ожидания.

## Антипаттерны

### ❌ ButtonColor вместо AirButtonStyle
```html
<!-- ПЛОХО -->
<Button text="Сохранить" :color="ButtonColor.SUCCESS"/>
```
**Почему плохо:** Vue-компонент всегда включает Air Design и для основного оформления использует `AirButtonStyle`; `ButtonColor` не даст нужного стиля.
**Как надо:** передавать `:style="AirButtonStyle.FILLED_SUCCESS"`.

### ❌ Ожидание меню от свойства dropdown
```html
<!-- ПЛОХО: меню не появится -->
<Button text="Действия" dropdown/>
```
**Почему плохо:** `dropdown` добавляет только визуальный признак выпадающего меню, сам компонент меню не создает.
**Как надо:** создавать меню отдельно (например, кнопкой `Button` из `ui.buttons` с параметром `menu`) и управлять показом самостоятельно.

### ❌ Изменение link после создания
**Почему плохо:** `link`, `id`, `idKey`, `class` и `dataset` применяются только при создании кнопки — последующие изменения этих свойств не обновят DOM.
**Как надо:** задавать ссылку и атрибуты при первом рендере или пересоздавать компонент с новым ключом.

## Чек-лист

- [ ] Стиль задан `AirButtonStyle`, а не `ButtonColor`?
- [ ] Ссылка и атрибуты заданы при создании, а не позже?
- [ ] Меню создается отдельно, без ожидания от свойства `dropdown`?
- [ ] Состояние ожидания снимается после асинхронной операции?
- [ ] Изменяемые свойства не входят в `id`, `idKey`, `class`, `link`, `dataset`?

## Связанные разделы

- @docs/ui/controls/buttons-overview.md — создание кнопки в JavaScript.
- @docs/ui/controls/buttons-air-design.md — стили Air-кнопки.
- @docs/advanced/vue/bitrixvue-overview.md — регистрация и запуск Vue-приложения.
