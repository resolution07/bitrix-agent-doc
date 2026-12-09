---
title: "События в BitrixVue"
description: "Три уровня событийной модели BitrixVue: события компонентов, $Bitrix.eventEmitter приложения и глобальный EventEmitter сайта."
ai_summary: "В BitrixVue 3 три уровня событий: локальные события Vue для родителя и потомка, $Bitrix.eventEmitter для компонентов одного приложения и глобальный EventEmitter для разных приложений на странице. Имя события строится как модуль:компонент:действие."
tags: [bitrix, vue, events, eventemitter, frontend]
---

# События в BitrixVue

## Описание

В рамках приложений BitrixVue 3 можно работать с тремя уровнями событийной модели.

1. **Уровень компонентов** — стандартные события Vue. Используйте для связи между родителем и прямым потомком.
2. **Уровень приложения** — класс `$Bitrix.eventEmitter`. Используйте, чтобы не пробрасывать события через несколько уровней дерева компонентов.
3. **Уровень сайта** — глобальный `EventEmitter`. Используйте для связи между разными приложениями на странице.

Формат имени события — `модуль:компонент:действие`, например `ui:button:click`.

## Границы

- Покрывает: три уровня событий BitrixVue — локальные события Vue, `$Bitrix.eventEmitter` приложения и глобальный `EventEmitter`, формат имени `модуль:компонент:действие`.
- Не покрывает: остальные классы `$Bitrix` и устройство компонентов.
- Смежное — `@docs/advanced/vue/components.md`; интеграция `$Bitrix` — `@docs/advanced/vue/bitrix-integration.md`.

## Как выбрать

- Событие передается от родителя прямому потомку — используйте `$emit` и `emits`.
- Событие нужно компонентам одного приложения через несколько уровней — используйте `$Bitrix.eventEmitter`.
- Событие нужно разным приложениям на странице — используйте глобальный `EventEmitter` из `main.core.events`.

## Параметры

- `this.$emit($event, $payload)` — локальное событие компонента.
- `$Bitrix.eventEmitter.emit($event, $data)` — событие приложения.
- `$Bitrix.eventEmitter.subscribe($event, $handler)` — подписка.
- `$Bitrix.eventEmitter.unsubscribe($event, $handler)` — отписка.
- `EventEmitter.emit($event, $data)` — глобальное событие сайта.
- `EventEmitter.subscribe($event, $handler)` — глобальная подписка.

## Пример

Уровень компонентов:

```javascript
// Дочерний компонент
this.$emit('update', data);

// Родительский компонент
<ChildComponent @update="handleUpdate" />
```

Уровень приложения:

```javascript
// Отправка
this.$Bitrix.eventEmitter.emit('module:component:action', data);

// Подписка
this.$Bitrix.eventEmitter.subscribe('module:component:action', handler);
```

Полный пример с отпиской:

```javascript
// Отправка события
this.$Bitrix.eventEmitter.emit('module:component:action', { foo: 'bar' });

// Подписка на событие
created() {
    this.$Bitrix.eventEmitter.subscribe('module:component:action', this.handleAction);
},
beforeUnmount() {
    this.$Bitrix.eventEmitter.unsubscribe('module:component:action', this.handleAction);
},
methods: {
    handleAction(event) {
        const { foo } = event.getData();
        console.log('Получены данные:', foo);
    }
}
```

Уровень сайта:

```javascript
import {EventEmitter} from 'main.core.events';

// Отправка
EventEmitter.emit('global:event', data);

// Подписка
EventEmitter.subscribe('global:event', handler);
```

## Антипаттерны

### ❌ Глобальный `EventEmitter` для событий внутри одного приложения
```javascript
// ПЛОХО
EventEmitter.emit('module:component:action', data);
```
**Почему плохо:** событие выходит на уровень сайта и может быть перехвачено другими приложениями, создавая неявные связи.
**Как надо:** внутри приложения использовать `$Bitrix.eventEmitter`; глобальный `EventEmitter` — только для связи между разными приложениями.

### ❌ Проброс события через цепочку компонентов props/emit
```javascript
// ПЛОХО: событие передается через 4 уровня вложенности
```
**Почему плохо:** код становится хрупким, а промежуточные компоненты зависят от события, которое их не касается.
**Как надо:** использовать `$Bitrix.eventEmitter` для обмена между любыми компонентами одного приложения.

## Чек-лист

- [ ] Имя события построено как `модуль:компонент:действие`?
- [ ] Внутри приложения используется `$Bitrix.eventEmitter`, а не глобальный `EventEmitter`?
- [ ] От подписки на события приложения отписываются в `beforeUnmount`?
- [ ] Событие не пробрасывается через цепочку `props`/`emit` глубже одного уровня?
- [ ] Данные события получены через `event.getData()`?

## Связанные разделы

- @docs/advanced/vue/components.md — компоненты и локальные события.
- @docs/advanced/vue/bitrix-integration.md — классы `$Bitrix`.
