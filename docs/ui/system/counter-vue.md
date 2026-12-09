---
title: "Счетчик во Vue: BCounter"
description: "Vue-компонент счетчика ui.vue3.components.counter: свойства value, maxValue, style, size, border, percent и ограничения по color, isDouble и hideIfZero."
ai_summary: "ui.vue3.components.counter экспортирует компонент Counter с именем BCounter на основе Counter из ui.cnt. Он всегда включает Air Design. Свойства: value, maxValue, style, size, border, percent. Компонент обновляется при изменении value, style, size, maxValue и border; percent читается один раз при создании."
tags: [bitrix, ui, counter, vue, javascript]
---

# Счетчик во Vue: BCounter

## Описание

Расширение `ui.vue3.components.counter` экспортирует Vue-компонент `Counter` с именем `BCounter`. Компонент создает счетчик на основе класса `Counter` из `ui.cnt` и всегда включает Air Design, поэтому использует те же размеры и стили.

Если вы подключаете компонент из PHP, загрузите расширение `ui.vue3.components.counter`.

```php
\Bitrix\Main\UI\Extension::load('ui.vue3.components.counter');
```

В модульном JavaScript импортируйте компонент из этого расширения, а значения для свойств — из `ui.cnt`.

```js
import { Counter } from 'ui.vue3.components.counter';
import { CounterSize, CounterStyle } from 'ui.cnt';
```

## Границы

- Покрывает: Vue-компонент `Counter` с именем `BCounter` из `ui.vue3.components.counter` — свойства `value`, `maxValue`, `style`, `size`, `border`, `percent`.
- Не покрывает: класс `Counter` из `ui.cnt`, его методы и серверный класс счетчика.
- Смежное — `@docs/ui/system/counter.md`; работа с Vue 3 — `@docs/advanced/vue/bitrixvue-overview.md`.

## Как выбрать

- Если достаточно `value`, `maxValue`, `style`, `size`, `border`, `percent` — Vue-компонент.
- Если нужны `color`, `isDouble` или `hideIfZero` — класс `Counter` из `ui.cnt`.

## Параметры

| Свойство | Тип | Описание |
| --- | --- | --- |
| `value` | `Number` | Число счетчика. По умолчанию `0` |
| `maxValue` | `Number` | Предельное число. По умолчанию `99` |
| `style` | `String` | Стиль из `CounterStyle`. По умолчанию `CounterStyle.FILLED_ALERT` |
| `size` | `String` | Размер из `CounterSize`. По умолчанию `CounterSize.MEDIUM` |
| `border` | `Boolean` | Светлая рамка вокруг счетчика |
| `percent` | `Boolean` | Знак процента после числа |

Компонент следит за свойствами `value`, `style`, `size`, `maxValue` и `border` и обновляет счетчик при их изменении. Свойство `percent` компонент читает один раз при создании, поэтому менять его после отрисовки нельзя.

Свойств `color`, `isDouble` и `hideIfZero` у компонента нет. Если они нужны, создавайте счетчик классом `Counter` из `ui.cnt`.

Наборы `CounterStyle` и `CounterSize` — константы, а не данные компонента. Верните их из `setup()`, чтобы обратиться к ним в шаблоне.

## Пример

```js
import { Counter } from 'ui.vue3.components.counter';
import { CounterSize, CounterStyle } from 'ui.cnt';

export const TaskProgress = {
    name: 'TaskProgress',
    components: {
        Counter,
    },
    props: {
        donePercent: {
            type: Number,
            default: 0,
        },
    },
    setup()
    {
        return {
            CounterSize,
            CounterStyle,
        };
    },
    template: `
        <Counter
            :value="donePercent"
            :size="CounterSize.LARGE"
            :style="CounterStyle.FILLED_SUCCESS"
            percent
        />
    `,
};
```

## Антипаттерны

### ❌ Динамический percent
```html
<!-- ПЛОХО: percent изменится, но счетчик не обновится -->
<Counter :value="percentValue" :percent="isPercent"/>
```
**Почему плохо:** `percent` читается один раз при создании, изменение свойства после отрисовки не применяется.
**Как надо:** задавать `percent` при первом рендере или пересоздавать компонент.

### ❌ color и hideIfZero у Vue-компонента
```html
<!-- ПЛОХО: свойств нет в компоненте -->
<Counter :value="0" color="danger" hide-if-zero/>
```
**Почему плохо:** у Vue-компонента нет свойств `color`, `isDouble` и `hideIfZero`, они не окажут эффекта.
**Как надо:** использовать класс `Counter` из `ui.cnt`, если нужны эти параметры.

## Чек-лист

- [ ] Не задается ли `percent` динамически после отрисовки?
- [ ] Не передаются ли Vue-компоненту `color`, `isDouble` и `hideIfZero`?
- [ ] Загружено ли расширение `ui.vue3.components.counter`?
- [ ] Возвращены ли `CounterSize` и `CounterStyle` из `setup()` для шаблона?
- [ ] Учтено ли, что компонент всегда включает Air Design?

## Связанные разделы

- @docs/ui/system/counter.md — класс `Counter` и его параметры.
- @docs/ui/system/counter-colors-sizes.md — стили и размеры.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue в Bitrix Framework.
