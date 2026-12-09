---
title: "Создание Vue-приложения и контроллер"
description: "BitrixVue.createApp, монтирование через mount, передача rootProps и структура приложения с контроллером и компонентами."
ai_summary: "BitrixVue.createApp(rootComponent, rootProps) создает приложение, которое монтируется методом mount(). Начальные данные из PHP передаются через rootProps. В реальном проекте контроллер хранит бизнес-логику и жизненный цикл, а компоненты отвечают за отображение."
tags: [bitrix, vue, createapp, controller, frontend]
---

# Создание Vue-приложения и контроллер

## Описание

Метод `BitrixVue.createApp(rootComponent, rootProps?)` создает экземпляр Vue-приложения.

- `rootComponent` — объект, обязательный. Конфигурация корневого компонента: `data`, `methods`, `template` и так далее.
- `rootProps` — объект. Входные данные `props` для корневого компонента. Доступен с версии модуля UI 22.300.0.

Метод возвращает экземпляр приложения. Смонтируйте его в DOM-элемент с помощью `.mount()`.

В реальном проекте используйте контроллер — специальный класс для управления Vue-приложением. Он связывает страницу с компонентами, хранит бизнес-логику и управляет жизненным циклом приложения. Компоненты отвечают только за отображение данных и обработку пользовательских действий.

1. Контроллер создает, монтирует и демонтирует Vue-приложение.
2. Компонент вызывает методы контроллера через `$Bitrix.Application`.

## Границы

- Покрывает: `BitrixVue.createApp(rootComponent, rootProps)`, `mount()`, `unmount()`, передачу начальных данных из PHP, контроллер и `$bitrix.Application`.
- Не покрывает: типы компонентов, мутацию, события и роутинг.
- Смежное — `@docs/advanced/vue/bitrixvue-overview.md`; компоненты — `@docs/advanced/vue/components.md`.

## Параметры

- `rootComponent` — конфигурация корневого компонента.
- `rootProps` — начальные `props` корневого компонента.
- `app.mount($selector)` — монтирование в DOM.
- `app.unmount()` — демонтирование приложения.
- `this.$bitrix.Application.set($controller)` — сохранить контроллер в `beforeCreate`.
- `this.$Bitrix.Application.get()` — получить контроллер в компоненте.

## Пример

Создание и монтирование приложения:

```html
<div id="my-app"></div>
```

```javascript
import {BitrixVue} from 'ui.vue3';

const app = BitrixVue.createApp({
    name: 'MyApp', // Имя для отладки в Vue DevTools
    data() {
        return { message: 'Hello from BitrixVue!' };
    },
    template: `
        <div>{{ message }}</div>
    `
});

app.mount('#my-app');
```

Передача начальных данных из PHP:

```javascript
import {BitrixVue} from 'ui.vue3';

const app = BitrixVue.createApp({
    name: 'GreetingApp',
    props: ['userName'], // Объявляем входной параметр
    template: `<h1>Hello, {{ userName }}!</h1>`
}, {
    userName: 'Alex' // Передаем значение параметра
});

app.mount('#app');
```

Контроллер:

```javascript
import {BitrixVue} from 'ui.vue3';
import {Dom, Loc} from 'main.core';
import {TaskManagerComponent} from './component/task-manager';

export class TaskManager {
    #application; // Приватное поле для экземпляра Vue

    constructor(rootNode) {
        this.rootNode = document.querySelector(rootNode);
    }

    // Запускает кнопку для активации Vue-приложения
    start() {
        const button = Dom.create('button', {
            text: Loc.getMessage('TASK_MANAGER_OPEN'),
            events: {
                click: () => this.attachTemplate()
            },
        });
        Dom.append(button, this.rootNode);
    }

    // Создает и монтирует Vue-приложение
    attachTemplate() {
        const context = this;

        this.#application = BitrixVue.createApp({
            name: 'TaskManager',
            components: {
                TaskManagerComponent
            },
            // В хуке beforeCreate используем $bitrix с маленькой b
            beforeCreate() {
                this.$bitrix.Application.set(context);
            },
            template: '<TaskManagerComponent/>'
        });

        this.#application.mount(this.rootNode);
    }

    // Демонтирует приложение
    detachTemplate() {
        if (this.#application) {
            this.#application.unmount();
        }
        this.start();
    }
}
```

Вызов методов контроллера в компоненте:

```javascript
export const TaskManagerComponent = {
    methods: {
        close() {
            // Получаем контроллер и вызываем его метод
            this.$Bitrix.Application.get().detachTemplate();
        }
    },
    template: `
        <div>
            <!-- ... интерфейс компонента ... -->
            <button @click="close">Close</button>
        </div>
    `
};
```

Подключение на PHP-странице:

```php
<?php
\Bitrix\Main\UI\Extension::load("local.taskmanager");
?>
<div id="app-container"></div>
<script>
    const manager = new BX.TaskManager('#app-container');
    manager.start();
</script>
```

В хуке `beforeCreate` для доступа к интеграционным методам используется `this.$bitrix`, а не `this.$Bitrix`. Это особенность внутренней реализации.

## Антипаттерны

### ❌ Бизнес-логика в компоненте без контроллера
**Почему плохо:** компонент становится трудно переиспользовать, а жизненный цикл приложения и состояние размазываются по шаблону.
**Как надо:** выносить бизнес-логику и управление приложением в контроллер, оставляя компоненту отображение и пользовательские действия.

## Чек-лист

- [ ] Приложение создано через `BitrixVue.createApp()` и смонтировано методом `mount()`?
- [ ] Начальные данные из PHP переданы вторым аргументом `createApp()`, а не продублированы в `data`?
- [ ] В `beforeCreate` контроллер сохранен через `this.$bitrix.Application.set()`?
- [ ] В компоненте контроллер получен через `this.$Bitrix.Application.get()`?
- [ ] При закрытии приложения вызван `unmount()`?

## Связанные разделы

- @docs/advanced/vue/bitrixvue-overview.md — возможности и подключение BitrixVue.
- @docs/advanced/vue/components.md — классические и мутабельные компоненты.
