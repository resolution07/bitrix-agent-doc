---
title: "Роутинг VueRouter в BitrixVue"
description: "Создание SPA с Vue Router: расширение ui.vue3.router, createRouter, createWebHashHistory, router-link и router-view."
ai_summary: "Для SPA подключите расширение ui.vue3.router и создайте маршрутизатор через createRouter. Хеш-режим createWebHashHistory подходит для простых приложений. Маршруты подключаются к приложению через application.use(router), а без транспиляции доступен BX.Vue3.VueRouter."
tags: [bitrix, vue, router, spa, frontend]
---

# Роутинг VueRouter в BitrixVue

## Описание

Для создания одностраничных приложений (SPA) с маршрутизацией используйте официальную библиотеку Vue Router. Подключите расширение `ui.vue3.router`.

Маршрутизатор создается методом `createRouter`, которому передаются история и список маршрутов. Для простых приложений используйте хеш-режим `createWebHashHistory` — он не требует настройки сервера. Если приложение встроено в существующую страницу Bitrix, хеш-режим помогает избежать конфликтов с серверной маршрутизацией и ЧПУ. Для вложенных экранов описывайте дочерние маршруты через `children` и вкладывайте `<router-view>`; так один маршрут может отображать общий каркас и вложенную страницу.

## Границы

- Покрывает: расширение `ui.vue3.router`, `createRouter()`, `createWebHashHistory()`, `router-link`, `router-view` и вложенные маршруты через `children`.
- Не покрывает: управление состоянием и создание приложения с контроллером.
- Смежное — `@docs/advanced/vue/create-app-and-controller.md`; хранилища — `@docs/advanced/vue/state-management.md`.

## Как выбрать

- Приложение встроено в существующую страницу Bitrix — используйте `createWebHashHistory()`.
- Нужен полноценный SPA с чистыми URL — history-режим с настройкой сервера.

## Параметры

- `ui.vue3.router` — расширение Vue Router.
- `createRouter({ history, routes })` — создать маршрутизатор.
- `createWebHashHistory()` — хеш-режим истории.
- `routes` — массив `{ path, component }`.
- `application.use($router)` — подключить роутер к приложению.
- `<router-link to="...">` — ссылка на маршрут.
- `<router-view>` — место отображения компонента маршрута.

## Пример

```javascript
import {BitrixVue} from 'ui.vue3';
import {createRouter, createWebHashHistory} from 'ui.vue3.router';

// 1. Определяем компоненты для маршрутов.
// В реальном проекте они будут импортированы из отдельных файлов.
const Foo = { template: '<div>Страница 1</div>' };
const Bar = { template: '<div>Страница 2</div>' };

// 2. Определяем маршруты.
const routes = [
  { path: '/foo', component: Foo },
  { path: '/bar', component: Bar }
];

// 3. Создаём экземпляр маршрутизатора.
const router = createRouter({
    history: createWebHashHistory(), // Используем хеш-режим для простоты
    routes,
});

// 4. Создаём корневой компонент приложения и подключаем роутер.
const application = BitrixVue.createApp({
    template: `
        <div>
            <h3>Моё SPA на Vue Router</h3>
            <div>
                <router-link to="/foo">Страница 1</router-link> |
                <router-link to="/bar">Страница 2</router-link>
            </div>
            <hr>
            <!-- Здесь будет отображаться компонент текущего маршрута -->
            <router-view></router-view>
        </div>
    `
});

application.use(router);
application.mount('#application');
```

Для кода без транспиляции используйте глобальный объект `BX.Vue3.VueRouter`.

## Антипаттерны

### ❌ Хеш-режим без учета структуры URL
```javascript
// ПЛОХО для вложенных разделов без проверки base
createRouter({ history: createWebHashHistory(), routes });
```
**Почему плохо:** хеш-адреса вида `#/foo` могут конфликтовать с якорями и внешними ссылками, если приложение встроено в существующую страницу.
**Как надо:** для простых встроенных приложений использовать хеш-режим осознанно, а для полноценных SPA — history-режим с настройкой сервера.

## Чек-лист

- [ ] Подключено расширение `ui.vue3.router`?
- [ ] Маршрутизатор подключен к приложению через `application.use($router)`?
- [ ] Режим истории соответствует встроенности приложения в страницу?
- [ ] Вложенные экраны описаны через `children` и вложенный `<router-view>`?
- [ ] Для кода без транспиляции используется `BX.Vue3.VueRouter`?

## Связанные разделы

- @docs/advanced/vue/create-app-and-controller.md — создание приложения.
- @docs/advanced/vue/state-management.md — Pinia и Vuex.
