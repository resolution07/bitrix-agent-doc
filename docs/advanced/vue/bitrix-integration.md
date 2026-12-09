---
title: "Интеграция с Bitrix Framework через $Bitrix"
description: "Глобальная переменная $Bitrix: Loc, eventEmitter, Application, Data, RestClient и PullClient, доступ в компонентах и beforeCreate."
ai_summary: "Все интеграционные методы Bitrix доступны в компонентах через $Bitrix: локализация, события, контроллер, общие данные и REST/Pull-клиенты. В шаблоне и хуках используется this.$Bitrix, в beforeCreate — this.$bitrix. $Bitrix.Data не заменяет props и data."
tags: [bitrix, vue, bitrix-integration, rest, pull, frontend]
---

# Интеграция с Bitrix Framework через $Bitrix

## Описание

Все интеграционные методы Bitrix Framework доступны в компонентах через глобальную переменную `$Bitrix`. Это единая точка доступа к локализациям, событиям, данным и системным клиентам.

- В шаблоне, computed, методах и хуках используйте `this.$Bitrix`.
- В хуке `beforeCreate` используйте название переменной с маленькой буквы `this.$bitrix`. Это особенность внутренней реализации.

Основные классы:

- `$Bitrix.Loc` — работа с языковыми фразами.
- `$Bitrix.eventEmitter` — события внутри приложения.
- `$Bitrix.Application` — связь с контроллером.
- `$Bitrix.Data` — общие данные приложения.
- `$Bitrix.RestClient` — REST-клиент.
- `$Bitrix.PullClient` — Pull-клиент.

## Границы

- Покрывает: глобальную переменную `$Bitrix` — `Loc`, `eventEmitter`, `Application`, `Data`, `RestClient`, `PullClient` и различие `$Bitrix`/`$bitrix` в `beforeCreate`.
- Не покрывает: событийную модель целиком и контроллер приложения.
- Смежное — `@docs/advanced/vue/create-app-and-controller.md`; события — `@docs/advanced/vue/events.md`.

## Как выбрать

- Код работает во внешнем виджете — используйте `$Bitrix.RestClient` и `$Bitrix.PullClient`.
- Код находится внутри модулей Bitrix — импортируйте `rest.client` и `pull.client` напрямую.

## Параметры

`$Bitrix.Loc`:

- `getMessage($code, $replacements)` — фраза по коду с реактивными заменами.
- `BitrixVue.getFilteredPhrases($prefix)` — набор фраз с префиксом.

`$Bitrix.Application`:

- `set($controller)` — сохранить контекст в `beforeCreate`.
- `get()` — получить контроллер в компоненте.

`$Bitrix.Data`:

- `set($key, $value)` — сохранить данные.
- `get($key, $default)` — получить данные из любого уровня вложенности.

`$Bitrix.RestClient` и `$Bitrix.PullClient`:

- `.get()` — текущий клиент.
- `.set($instance)` — установить кастомный клиент.
- `.isCustom()` — `true`, если установлен кастомный клиент.

## Пример

Локализация:

```javascript
// В шаблоне
template: `<div>{{ $Bitrix.Loc.getMessage('GREETING') }}</div>`

// С заменой плейсхолдеров (реактивно)
template: `<div>{{ $Bitrix.Loc.getMessage('USER_COUNT', {'#COUNT#': userCount}) }}</div>`

// В компоненте
methods: {
    showMessage() {
        const text = this.$Bitrix.Loc.getMessage('SUCCESS');
        alert(text);
    }
}
```

Фильтрация фраз:

```javascript
computed: {
    phrases() {
        return BitrixVue.getFilteredPhrases('MYMODULE_');
    }
},
template: `<div>{{ phrases.MYMODULE_HELLO }}</div>`
```

Контроллер и общие данные:

```javascript
beforeCreate() {
    this.$bitrix.Application.set(myController);
}
```

```javascript
methods: {
    close() {
        this.$Bitrix.Application.get().closeApp();
    }
}
```

```javascript
// Сохранить данные
this.$Bitrix.Data.set('currentUser', { id: 1, name: 'Alex' });

// Получить данные
const user = this.$Bitrix.Data.get('currentUser');
const items = this.$Bitrix.Data.get('items', []); // Значение по умолчанию
```

REST и Push для внешних виджетов:

```javascript
beforeCreate() {
    this.$bitrix.RestClient.set(myRestClient);
    this.$bitrix.PullClient.set(myPullClient);
}
```

```javascript
created() {
    const rest = this.$Bitrix.RestClient.get();
    rest.callMethod('user.get', { ID: 1 }).then(response => {
        console.log(response.data());
    });

    const pull = this.$Bitrix.PullClient.get();
    pull.subscribe({
        moduleId: 'im',
        command: 'message',
        callback: (params) => {
            console.log('Новое сообщение:', params.text);
        }
    });
}
```

Во всех остальных случаях используйте стандартные импорты:

```javascript
import {rest as Rest} from 'rest.client';
import {PULL as Pull} from 'pull.client';
```

## Антипаттерны

### ❌ `$Bitrix.Data` вместо `props` и `data`
```javascript
// ПЛОХО
this.$Bitrix.Data.set('items', this.items); // дублирование состояния
```
**Почему плохо:** `$Bitrix.Data` не является заменой реактивным переменным из `props` и `data`; дублирование ломает реактивность и синхронизацию.
**Как надо:** хранить состояние в `data`/`props`, а `$Bitrix.Data` использовать для передачи общих данных между компонентами без сложной синхронизации.

### ❌ `$Bitrix.RestClient` для внутренних модулей
**Почему плохо:** классы `$Bitrix.RestClient` и `$Bitrix.PullClient` предназначены для внешних виджетов; внутри продуктов Bitrix используются стандартные импорты.
**Как надо:** импортировать `rest.client` и `pull.client` напрямую в коде модулей.

## Чек-лист

- [ ] В шаблоне, хуках и методах используется `this.$Bitrix`, в `beforeCreate` — `this.$bitrix`?
- [ ] Состояние хранится в `data`/`props`, а не дублируется в `$Bitrix.Data`?
- [ ] `RestClient` и `PullClient` используются только во внешних виджетах?
- [ ] Фразы получены через `$Bitrix.Loc.getMessage()` с заменами плейсхолдеров?
- [ ] Контроллер получен через `$Bitrix.Application.get()`?

## Связанные разделы

- @docs/advanced/vue/create-app-and-controller.md — контроллер приложения.
- @docs/advanced/vue/events.md — событийная модель.
- @docs/advanced/localization/js-and-vue.md — локализация.
