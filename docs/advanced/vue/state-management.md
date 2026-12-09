---
title: "Централизованное хранение данных: Pinia и Vuex"
description: "Управление состоянием BitrixVue: Pinia через ui.vue3.pinia с createPinia и defineStore, Vuex через ui.vue3.vuex с модулями и namespaced."
ai_summary: "Для общего состояния BitrixVue поддерживает Pinia и Vuex. Pinia подключается через ui.vue3.pinia, хранилище создается defineStore, а состояние читается через mapState и mapActions. Vuex использует createStore, this.$store и модули с namespaced: true."
tags: [bitrix, vue, pinia, vuex, state-management]
---

# Централизованное хранение данных: Pinia и Vuex

## Описание

В небольших приложениях данные можно хранить внутри компонентов. Когда приложение разрастается, управлять состоянием становится сложнее: данные дублируются, синхронизация требует передачи событий через цепочку компонентов.

Централизованное хранилище решает эту задачу. Компоненты получают доступ к общему состоянию и обновляются при его изменении. BitrixVue поддерживает два решения: Pinia и Vuex. Pinia — рекомендуемое хранилище с версии Vue 3.

Для работы с Pinia подключите расширение `ui.vue3.pinia`. Создайте экземпляр хранилища через `createPinia`, затем определите хранилище через `defineStore`, задав уникальное имя и описав состояние, геттеры и действия.

## Границы

- Покрывает: централизованное состояние в BitrixVue — Pinia (`createPinia`, `defineStore`, `mapState`, `mapActions`) и Vuex (`createStore`, модули, `namespaced`).
- Не покрывает: событийную модель и роутинг SPA.
- Смежное — `@docs/advanced/vue/create-app-and-controller.md`; роутинг — `@docs/advanced/vue/routing.md`.

## Как выбрать

- Новое приложение на Vue 3 — используйте Pinia через `ui.vue3.pinia`.
- В проекте уже есть хранилище Vuex — оставайтесь на `ui.vue3.vuex` с `createStore()`.

## Параметры

Pinia:

- `createPinia()` — экземпляр хранилища.
- `defineStore($name, { state, getters, actions })` — описание хранилища.
- `app.use($pinia)` — подключение к приложению.
- `mapState($store, $keys)` — состояние в computed.
- `mapActions($store, $keys)` — действия в methods.

Vuex:

- `createStore({ state, mutations, actions, modules })` — хранилище.
- `this.$store.state` — состояние.
- `this.$store.dispatch($action)` — действие.
- `namespaced: true` — изоляция модуля.

## Пример

Pinia:

```javascript
import {BitrixVue} from 'ui.vue3';
import {createPinia, defineStore} from 'ui.vue3.pinia';

const pinia = createPinia();
const useCounterStore = defineStore('counter', {
    state: () => ({ count: 0 }),
    getters: { double: (state) => state.count * 2 },
    actions: { increment() { this.count++; } }
});
```

```javascript
import {useCounterStore} from './stores/counter';
import {mapState, mapActions} from 'ui.vue3.pinia';

export default {
    computed: {
        ...mapState(useCounterStore, ['count', 'double'])
    },
    methods: {
        ...mapActions(useCounterStore, ['increment'])
    },
    template: `
        <div>{{ count }} x 2 = {{ double }}</div>
        <button @click="increment">+1</button>
    `
};
```

Vuex:

```javascript
import {BitrixVue} from 'ui.vue3';
import {createStore} from 'ui.vue3.vuex';

const store = createStore({
    state: { count: 0 },
    mutations: { increment(state) { state.count++; } },
    actions: { increment(context) { context.commit('increment'); } }
});
```

```javascript
export default {
    computed: {
        count() { return this.$store.state.count; }
    },
    methods: {
        increment() { this.$store.dispatch('increment'); }
    },
    template: `
        <div>{{ count }}</div>
        <button @click="increment">+1</button>
    `
};
```

Модули Vuex:

```javascript
const moduleA = {
    namespaced: true,
    state: { ... },
    mutations: { ... }
};

const store = createStore({
    modules: { moduleA }
});
```

```javascript
methods: {
    update() {
        this.$store.dispatch('moduleA/someAction');
    }
}
```

## Антипаттерны

### ❌ Неуникальное имя хранилища Pinia
```javascript
// ПЛОХО: в двух приложениях одинаковое имя
defineStore('counter', { /* ... */ });
```
**Почему плохо:** несколько приложений с одинаковым именем работают с общими данными, и состояние одного влияет на другое.
**Как надо:** задавать уникальное имя хранилища, например с префиксом модуля: `defineStore('mymodule-counter', ...)`.

### ❌ Модуль Vuex без `namespaced: true`
```javascript
// ПЛОХО
const moduleA = { state: {}, mutations: {} };
```
**Почему плохо:** действия и мутации модуля смешиваются с глобальными, возникают конфликты имен.
**Как надо:** указывать `namespaced: true` и вызывать действия с именем модуля: `moduleA/someAction`.

## Чек-лист

- [ ] Имя хранилища Pinia уникально и содержит префикс модуля?
- [ ] Хранилище Pinia подключено через `app.use($pinia)`?
- [ ] Модули Vuex объявлены с `namespaced: true`?
- [ ] Действия модулей Vuex вызываются с именем модуля (`moduleA/someAction`)?
- [ ] Состояние читается через `mapState` или `this.$store.state`, а не дублируется?

## Связанные разделы

- @docs/advanced/vue/create-app-and-controller.md — приложение и контроллер.
- @docs/advanced/vue/routing.md — VueRouter для SPA.
