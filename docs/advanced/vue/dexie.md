---
title: "Интеграция с Dexie (IndexedDB)"
description: "Работа с локальной базой IndexedDB в BitrixVue: расширение ui.dexie, liveQuery и useObservable для реактивных запросов."
ai_summary: "Расширение ui.dexie интегрирует BitrixVue с библиотекой Dexie. База создается через new Dexie(), схема задается version().stores(), а liveQuery вместе с useObservable превращает запрос в реактивные данные, которые Vue обновляет автоматически."
tags: [bitrix, vue, dexie, indexeddb, frontend, reactivity]
---

# Интеграция с Dexie (IndexedDB)

## Описание

Для работы с локальной базой данных IndexedDB в BitrixVue используйте расширение `ui.dexie`. Оно предоставляет интеграцию с библиотекой Dexie начиная с версии модуля ui 22.500.0.

Подключите расширения `ui.dexie` и `ui.vue3`. Для реактивной работы с данными импортируйте `liveQuery` из `ui.dexie` и `useObservable` из `ui.vue3`.

Сначала создайте базу данных и определите схему. Затем используйте `liveQuery` для создания реактивного запроса. Функция `useObservable` превращает результат запроса в реактивные данные, которые Vue сможет автоматически обновлять.

## Границы

- Покрывает: расширение `ui.dexie`, создание базы `new Dexie()`, схему `version().stores()`, `liveQuery()` и `useObservable()` для реактивных запросов к IndexedDB.
- Не покрывает: общее создание приложения и остальные возможности BitrixVue.
- Смежное — `@docs/advanced/vue/create-app-and-controller.md`; возможности BitrixVue — `@docs/advanced/vue/bitrixvue-overview.md`.

## Параметры

- `new Dexie($name)` — создать базу данных.
- `db.version($n).stores($schema)` — задать схему; `++id` — автоинкрементный ключ, имя поля — индекс.
- `liveQuery($query)` — реактивный запрос к IndexedDB.
- `useObservable($observable)` — превратить результат в реактивные данные.
- `BX.Dexie3` и `BX.Vue3` — глобальные пространства имен для скриптов без транспиляции.

## Пример

```javascript
import {BitrixVue, useObservable} from 'ui.vue3';
import {Dexie, liveQuery} from 'ui.dexie';

// Создание и настройка базы данных
const db = new Dexie('vuedbsample');
db.version(1).stores({
    items: '++id, name' // Поле id автоинкрементное, поле name индексируется
});

const DBItems = {
    data() {
        return {
            db,
            // Реактивный запрос: выбираем элементы, имена которых начинаются на 'A'
            items: useObservable(
                liveQuery(() =>
                    db.items
                        .where('name')
                        .startsWithAnyOf('A', 'a')
                        .sortBy('id')
                )
            ),
        };
    },
    methods: {
        addItem() {
            const name = prompt('Укажите элемент, название которого начинается на букву "A":');
            if (name) {
                this.db.items.add({ name });
            }
        },
        clearItems() {
            this.db.items.clear();
        }
    },
    template: `
        <h2>Интеграция с Dexie (IndexedDB)</h2>
        <button @click="addItem">Добавить элемент</button>
        <button @click="clearItems">Очистить список</button>
        <ul>
            <li v-for="item in items" :key="item.id">
                {{ item.id }}, {{ item.name }}
            </li>
        </ul>
    `
};

const application = BitrixVue.createApp({
    components: { DBItems },
    template: `<DBItems/>`
});
application.mount('#application');
```

В этом примере список `items` реактивно связан с результатом запроса к IndexedDB. При добавлении или удалении элементов из базы данных интерфейс автоматически обновится.

Для работы в скриптах без транспиляции используйте `BX.Dexie3` для доступа к Dexie и `BX.Vue3` для функций Vue.

## Антипаттерны

### ❌ Чтение IndexedDB без `liveQuery`
```javascript
// ПЛОХО
data() {
    return { items: [] };
},
async created() {
    this.items = await db.items.toArray();
}
```
**Почему плохо:** данные загружаются один раз, и интерфейс не обновляется после добавления или удаления записей.
**Как надо:** оборачивать запрос в `liveQuery()` и передавать результат в `useObservable()`, чтобы Vue отслеживал изменения.

## Чек-лист

- [ ] Подключены расширения `ui.dexie` и `ui.vue3`?
- [ ] Схема задана через `db.version($n).stores()` с автоинкрементным `++id`?
- [ ] Запрос обернут в `liveQuery()` и передан в `useObservable()`?
- [ ] В скриптах без транспиляции используются `BX.Dexie3` и `BX.Vue3`?
- [ ] Версия модуля ui не ниже 22.500.0?

## Связанные разделы

- @docs/advanced/vue/create-app-and-controller.md — создание приложения.
- @docs/advanced/vue/bitrixvue-overview.md — возможности BitrixVue.
