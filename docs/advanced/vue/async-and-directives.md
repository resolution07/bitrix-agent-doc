---
title: "Асинхронные компоненты и директивы"
description: "Отложенная загрузка через BitrixVue.defineAsyncComponent и локальные директивы Vue: регистрация, оформление и ограничения автофокуса."
ai_summary: "defineAsyncComponent подключает тяжелый компонент из JS-расширения по требованию и принимает loadingComponent, errorComponent, delay и timeout. Директивы оформляются как Bitrix Core.js Extension, регистрируются локально и не подходят для элементов с анимацией появления."
tags: [bitrix, vue, async-components, directives, frontend]
---

# Асинхронные компоненты и директивы

## Описание

Чтобы ускорить загрузку приложения, подключайте тяжелые компоненты по необходимости. Используйте метод `BitrixVue.defineAsyncComponent`.

Директивы — это специальные атрибуты Vue, которые позволяют напрямую работать с DOM. Используйте их для простых задач, например для установки фокуса или добавления поведения при наведении. Для сложного переиспользуемого интерфейса лучше подходят компоненты.

Локальную директиву можно определить как обычный объект с хуками жизненного цикла (например, `mounted`).

## Границы

- Покрывает: `BitrixVue.defineAsyncComponent()` с `loadingComponent`, `errorComponent`, `delay`, `timeout` и локальные директивы Vue.
- Не покрывает: обычные синхронные компоненты и мутацию готовых компонентов.
- Смежное — `@docs/advanced/vue/components.md`; создание приложения — `@docs/advanced/vue/create-app-and-controller.md`.

## Как выбрать

- Нужна установка фокуса или простое поведение на элементе — используйте локальную директиву.
- Нужен сложный переиспользуемый интерфейс — делайте компонент, а не директиву.

## Параметры

`BitrixVue.defineAsyncComponent(extension, componentExportName, options?)`:

- `extension` — имя Bitrix JS-расширения, где лежит компонент (обязательный).
- `componentExportName` — имя переменной, которую экспортирует расширение (обязательный).
- `options` — дополнительные опции:
  - `loadingComponent` — компонент-заглушка на время загрузки;
  - `errorComponent` — компонент для показа ошибки;
  - `delay` — задержка перед показом заглушки в миллисекундах, по умолчанию `200`;
  - `timeout` — таймаут загрузки;
  - `delayLoadExtension` — искусственная задержка загрузки для отладки.

## Пример

Асинхронный компонент:

```javascript
import {BitrixVue} from 'ui.vue3';

// Компоненты-заглушки
const Loader = { template: `<div>Загрузка...</div>` };
const Error = { template: `<div>Ошибка!</div>` };

const App = BitrixVue.createApp({
    components: {
        // Компонент загрузится только когда потребуется
        HeavyComponent: BitrixVue.defineAsyncComponent(
            'some.module.heavycomponent', // Расширение
            'HeavyComponent',             // Имя экспорта
            {
                loadingComponent: Loader,
                errorComponent: Error,
                delay: 200,
                timeout: 10000
            }
        )
    },
    data() {
        return { showHeavy: false };
    },
    template: `
        <button @click="showHeavy = true">Загрузить</button>
        <HeavyComponent v-if="showHeavy" />
    `
});
```

Директива фокуса:

```javascript
export const focus = {
    // Элемент получит фокус после вставки в DOM
    mounted: (el) => el.focus()
};
```

```javascript
import {focus} from './directives/focus';

const Component = {
    directives: {
        focus // Регистрируем локальную директиву
    },
    template: `<input v-focus>` // Используем в шаблоне
};
```

Директивы, как и компоненты, нужно оформлять как Bitrix Core.js Extension. Размещайте их в папке `directives`. Файл директивы должен содержать JSDoc-комментарий с примером использования и экспортировать объект директивы.

```javascript
/**
 * Директива для автоматического фокуса на элементе.
 * @example <input v-focus>
 */
export const focus = {
    mounted: (el) => el.focus()
};
```

## Антипаттерны

### ❌ Автофокус на элементе с анимацией появления
```javascript
// ПЛОХО
<Transition><input v-focus></Transition>
```
**Почему плохо:** браузер переместит фокус на невидимый элемент и нарушит анимацию.
**Как надо:** не использовать директивы автофокуса для элементов, которые появляются с анимацией; ставить фокус после завершения перехода.

### ❌ Имя директивы с заглавной буквы
```javascript
// ПЛОХО
directives: { Focus: focus }
```
**Почему плохо:** в шаблоне придется использовать другое имя, а `v-focus` перестанет работать без переименования.
**Как надо:** регистрировать директиву в нижнем регистре: `directives: { focus }`.

## Чек-лист

- [ ] Тяжелый компонент подключен через `defineAsyncComponent()`?
- [ ] Указаны имя расширения и имя экспорта компонента?
- [ ] Директива зарегистрирована в нижнем регистре (`focus`)?
- [ ] Директива оформлена как Bitrix Core.js Extension в папке `directives`?
- [ ] Автофокус не применяется к элементу с анимацией появления?

## Связанные разделы

- @docs/advanced/vue/components.md — компоненты BitrixVue.
- @docs/advanced/vue/create-app-and-controller.md — приложение и контроллер.
