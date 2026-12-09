---
title: "Типографика во Vue: Headline и Text"
description: "Vue-компоненты типографики ui.system.typography.vue: готовые HeadlineXl, TextSm, базовые Headline и Text, свойства size, tag, accent, align, wrap."
ai_summary: "ui.system.typography.vue содержит готовые компоненты с фиксированным размером: HeadlineXl...HeadlineXs и Text2Xl...Text4Xs, а также базовые Headline и Text с обязательным size. Параметры: tag, accent, align, transform, wrap, className. Расширение загружается из PHP или импортируется в модульном JS."
tags: [bitrix, ui, typography, vue, javascript]
---

# Типографика во Vue: Headline и Text

## Описание

Vue-компоненты типографики доступны в расширении `ui.system.typography.vue`. Базовые компоненты `Headline` и `Text` принимают параметры `size`, `tag`, `accent`, `align`, `transform`, `wrap` и `className`. Для базовых Vue-компонентов параметр `size` обязателен.

Если Vue-компоненты используются на странице, загрузите расширение из PHP.

```php
\Bitrix\Main\UI\Extension::load('ui.system.typography.vue');
```

В модульном JavaScript импортируйте нужные компоненты из `ui.system.typography.vue`.

```js
import { HeadlineLg, TextSm } from 'ui.system.typography.vue';

export const TaskSummary = {
    components: {
        HeadlineLg,
        TextSm,
    },
    template: `
        <section>
            <HeadlineLg tag="h2">Новые задачи</HeadlineLg>
            <TextSm tag="p" :accent="true">Проверьте задачи без ответственного.</TextSm>
        </section>
    `,
};
```

## Границы

- Покрывает: компоненты `ui.system.typography.vue` — готовые `HeadlineXl`…`Text4Xs`, базовые `Headline` и `Text`, свойства `size`, `tag`, `accent`, `align`, `wrap`.
- Не покрывает: классы `Headline` и `Text` для обычного JavaScript, подключение расширений.
- Смежное — `@docs/ui/system/typography.md`; работа с Vue 3 — `@docs/advanced/vue/bitrixvue-overview.md`.

## Как выбрать

- Если размер известен заранее — готовый `HeadlineLg` или `TextSm`.
- Если размер выбирается динамически — базовый `Headline` или `Text` с `:size`.

## Параметры

Готовые Vue-компоненты уже содержат размер:

- для заголовков — `HeadlineXl`, `HeadlineLg`, `HeadlineMd`, `HeadlineSm`, `HeadlineXs`;
- для текста — `Text2Xl`, `TextXl`, `TextLg`, `TextMd`, `TextSm`, `TextXs`, `Text2Xs`, `Text3Xs`, `Text4Xs`.

Общие свойства компонентов: `tag`, `accent`, `align`, `transform`, `wrap`, `className`. У базовых `Headline` и `Text` дополнительно задается `size`.

## Пример

Если размер нужно выбирать динамически, используйте базовые компоненты `Headline` и `Text` и передайте свойство `size`.

```js
import { Text } from 'ui.system.typography.vue';

export const TaskStatus = {
    components: {
        Text,
    },
    props: {
        size: {
            type: String,
            default: 'xs',
        },
    },
    template: `
        <Text :size="size" transform="uppercase">в работе</Text>
    `,
};
```

## Антипаттерны

### ❌ Готовый компонент с динамическим размером
```html
<!-- ПЛОХО: размер зашит в имени компонента -->
<HeadlineLg :size="dynamicSize" tag="h2">Заголовок</HeadlineLg>
```
**Почему плохо:** в готовых компонентах размер уже содержится в имени, свойство `size` их не переопределяет — динамический размер не сработает.
**Как надо:** брать базовый `Headline` или `Text` и передавать `:size`.

### ❌ Базовый компонент без size
```html
<!-- ПЛОХО -->
<Text tag="p">Описание</Text>
```
**Почему плохо:** для базовых Vue-компонентов параметр `size` обязателен, без него компонент не выберет размер из шкалы.
**Как надо:** указать `:size` или использовать готовый `TextMd`/`TextSm`.

### ❌ Загрузка PHP-расширения вместо Vue-расширения
```php
// ПЛОХО
\Bitrix\Main\UI\Extension::load('ui.system.typography');
```
**Почему плохо:** базовое расширение не содержит Vue-компонентов, теги останутся неразрешенными.
**Как надо:** загружать `ui.system.typography.vue`.

## Чек-лист

- [ ] Не передается ли `size` готовому компоненту с размером в имени?
- [ ] Указан ли `size` у базовых `Headline` и `Text`?
- [ ] Загружено ли `ui.system.typography.vue`, а не базовое расширение?
- [ ] Задан ли `tag` для семантического заголовка?
- [ ] Передаются ли размеры через привязку, а не строковыми атрибутами?

## Связанные разделы

- @docs/ui/system/typography.md — классы `Headline` и `Text` для обычного JS.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue в Bitrix Framework.
- @docs/framework/extensions/extension-usage.md — подключение расширений.
