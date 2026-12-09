---
title: "Компоненты BitrixVue"
description: "Классические и мутабельные компоненты BitrixVue, порядок свойств, локальные и глобальные события, локализация в шаблоне."
ai_summary: "BitrixVue поддерживает классические компоненты Vue и мутабельные компоненты для кастомизации продукта. Мутабельные объявляются через BitrixVue.mutableComponent('модуль-компонент'). В компоненте соблюдают порядок props, data, computed, methods, хуков."
tags: [bitrix, vue, components, mutable, events, frontend]
---

# Компоненты BitrixVue

## Описание

BitrixVue поддерживает два типа компонентов.

1. **Классические компоненты Vue** — на основе простых объектов без специальной обработки.
2. **Мутабельные компоненты BitrixVue** — специальный тип для кастомизации стандартных компонентов продукта без изменения исходного кода. Это позволяет партнерам адаптировать поведение и внешний вид встроенных компонентов.

Выбор типа зависит от того, будете ли вы предоставлять доступ к мутации компонентов другим разработчикам. Если нет — выбирайте классические компоненты, если да — мутабельные.

В сообществе Vue используют единый порядок свойств в компонентах. Следуйте ему и в компонентах для BitrixVue 3: сначала объявляйте `props`, затем `data`, `computed`, методы и хуки. Так любой разработчик с первого взгляда поймет, какие данные принимает компонент и как работает.

## Границы

- Покрывает: классические и мутабельные компоненты BitrixVue, `mutableComponent()` с именем `модуль-компонент`, порядок свойств, локальные и глобальные события, `$Bitrix.Loc`.
- Не покрывает: мутацию и клонирование готовых компонентов, создание приложения.
- Смежное — `@docs/advanced/vue/component-mutation.md`; приложение и контроллер — `@docs/advanced/vue/create-app-and-controller.md`.

## Как выбрать

- Доступ к мутации компонента другим разработчикам не нужен — делайте классический компонент Vue.
- Компонент должен кастомизироваться без правки исходного кода — объявляйте мутабельный через `BitrixVue.mutableComponent()`.

## Параметры

- `BitrixVue.mutableComponent($name, $options)` — создать мутабельный компонент; имя в формате `модуль-компонент`.
- `emits` — локальные события Vue.
- `this.$emit($event, $payload)` — отправить локальное событие.
- `this.$Bitrix.eventEmitter` — глобальные события приложения.
- `this.$Bitrix.Loc.getMessage($code)` — локализация.

## Пример

Классический компонент:

```javascript
export const MyComponent = {
    template: '<div>Classic</div>'
};
```

Мутабельный компонент:

```javascript
import {BitrixVue} from 'ui.vue3';

// Имя компонента должно быть в формате 'модуль-компонент'
export const MyWidget = BitrixVue.mutableComponent('mymodule-widget', {
    name: 'MyWidget',
    data() {
        return { visible: true };
    },
    template: `<div v-if="visible">Стандартный виджет</div>`
});
```

Компонент с событиями и локализацией:

```javascript
import {BitrixVue} from 'ui.vue3';

export const MyComponent = {

    emits: ['buttonClicked'], // Локальные события Vue

    props: {
        title: String
    },

    data() {
        return {
            count: 0
        };
    },

    created() {
        // Подписка на глобальное событие Bitrix
        this.$Bitrix.eventEmitter.subscribe('mymodule:mycomponent:action', this.handleGlobalAction);
    },

    beforeUnmount() {
        // Важно отписаться при удалении компонента
        this.$Bitrix.eventEmitter.unsubscribe('mymodule:mycomponent:action', this.handleGlobalAction);
    },

    methods: {
        handleGlobalAction(event) {
            const data = event.getData();
            console.log('Global action:', data);
        },
        onClick() {
            this.count++;
            this.$emit('buttonClicked', this.count);
        }
    },

    // language=Vue — директива для подсветки синтаксиса в PhpStorm
    template: `
        <div>
            <h3>{{ title }}</h3>
            <p>Локальная фраза: {{ $Bitrix.Loc.getMessage('MYMODULE_HELLO') }}</p>
            <p>Значение счетчика: {{ count }}</p>
            <button @click="onClick">Нажать</button>
        </div>
    `
};
```

## Антипаттерны

### ❌ Подписка на глобальные события без отписки
```javascript
// ПЛОХО
created() {
    this.$Bitrix.eventEmitter.subscribe('mymodule:action', this.handleAction);
}
```
**Почему плохо:** после удаления компонента обработчик остается и ссылается на уничтоженный экземпляр, что приводит к утечкам памяти и ошибкам.
**Как надо:** отписываться в `beforeUnmount` тем же обработчиком: `unsubscribe('mymodule:action', this.handleAction)`.

### ❌ Мутабельное имя не в формате `модуль-компонент`
```javascript
// ПЛОХО
BitrixVue.mutableComponent('widget', { /* ... */ });
```
**Почему плохо:** без префикса модуля имя конфликтует с компонентами других модулей, и мутация применяется не к тому объекту.
**Как надо:** использовать `kebab-case` с префиксом модуля: `mymodule-widget`.

## Чек-лист

- [ ] Имя мутабельного компонента в формате `модуль-компонент` и kebab-case?
- [ ] Свойства объявлены в порядке `props`, `data`, `computed`, методы, хуки?
- [ ] От подписки на глобальные события отписываются в `beforeUnmount`?
- [ ] Локальные события объявлены в `emits`?
- [ ] Языковые фразы получены через `$Bitrix.Loc.getMessage()`?

## Связанные разделы

- @docs/advanced/vue/component-mutation.md — мутация и клонирование.
- @docs/advanced/vue/create-app-and-controller.md — структура приложения.
- @docs/advanced/localization/js-and-vue.md — локализация фраз.
