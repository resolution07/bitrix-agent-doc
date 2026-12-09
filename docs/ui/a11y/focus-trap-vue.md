---
title: "Директива FocusTrapDirective для Vue"
description: "FocusTrapDirective регистрируется как v-focus-trap, принимает boolean или объект active и options и управляет ловушкой по жизненному циклу."
ai_summary: "Для Vue расширение ui.a11y экспортирует FocusTrapDirective. Директиву регистрируют через app.directive('focus-trap', FocusTrapDirective) и используют как v-focus-trap. Она принимает boolean или объект с полями active и options, создает FocusTrap при монтировании, активирует по значению и вызывает destroy() при размонтировании."
tags: [bitrix, ui, a11y, focus, focus-trap, vue, javascript]
---

# Директива FocusTrapDirective для Vue

## Описание

Для Vue-компонентов расширение экспортирует директиву `FocusTrapDirective`. Зарегистрируйте ее в приложении и используйте как `v-focus-trap`.

Директива создает `FocusTrap` при монтировании, активирует или деактивирует при обновлении значения и вызывает `destroy()` при размонтировании. Если объект `options` изменился, директива уничтожает старую ловушку и создает новую.

## Границы

- Покрывает: директиву `FocusTrapDirective`, регистрацию `v-focus-trap` и формат значения `active` и `options`.
- Не покрывает: параметры `FocusTrapOptions`, ручной жизненный цикл ловушки.
- Смежное — `@docs/ui/a11y/focus-trap.md`, `@docs/ui/a11y/focus-trap-options.md`.

## Как выбрать

- Ловушка нужна без настроек — передать `v-focus-trap="true"`.
- Нужны параметры и управление из состояния — объект с полями `active` и `options`.
- Ловушка создается вне Vue-шаблона — использовать `new FocusTrap()` вместо директивы.

## Параметры

Директива принимает:

- `boolean` — включает или выключает ловушку без дополнительных настроек;
- объект с полями `active` (`boolean`) и `options` (`FocusTrapOptions`).

Значение `options` соответствует параметрам конструктора `FocusTrap`. При изменении объекта ловушка пересоздается, поэтому не собирайте новый объект на каждом рендере без необходимости.

## Пример

Регистрация директивы:

```js
import { createApp } from 'ui.vue3';
import { FocusTrapDirective } from 'ui.a11y';

const app = createApp(MyComponent);
app.directive('focus-trap', FocusTrapDirective);
app.mount('#app');
```

Активация ловушки:

```html
<!-- Активировать ловушку: -->
<div v-focus-trap="true">...</div>

<!-- Передать параметры: -->
<div v-focus-trap="{ active: isModalOpen, options: { isolateOutside: true } }">...</div>
```

## Антипаттерны

### ❌ Новый объект `options` на каждом рендере
```html
<!-- ПЛОХО: объект создается заново при каждом обновлении -->
<div v-focus-trap="{ active: isOpen, options: { looped: true } }">...</div>
```
**Почему плохо:** директива уничтожает старую ловушку и создает новую при каждом изменении объекта. Фокус и служебные элементы пересоздаются, сценарий клавиатуры сбивается.
**Как надо:** хранить объект параметров в состоянии компонента и менять только `active`.

### ❌ `destroy()` вручную вместе с директивой

```js
const trap = new FocusTrap(modal);
trap.destroy();
```
**Почему плохо:** директивой управляет Vue, и ручное уничтожение ловушки нарушает ее жизненный цикл.
**Как надо:** менять значение `v-focus-trap`, а удаление ловушки оставить директиве.

### ❌ Ловушка на компоненте без фокусируемых элементов

```html
<div v-focus-trap="true"><span>Текст</span></div>
```
**Почему плохо:** фокус перейдет на контейнер, а `Tab` не сможет выйти за его пределы осмысленно.
**Как надо:** убедиться, что внутри есть хотя бы один элемент, доступный для перехода по `Tab`.

## Чек-лист

- [ ] Директива зарегистрирована через `app.directive('focus-trap', FocusTrapDirective)`?
- [ ] Объект `options` хранится в состоянии, а не создается на каждом рендере?
- [ ] `destroy()` не вызывается вручную вместе с директивой?
- [ ] Внутри контейнера есть хотя бы один элемент для перехода по `Tab`?
- [ ] Активность ловушки управляется значением `active`, а не пересозданием?

## Связанные разделы

- @docs/ui/a11y/focus-trap.md — жизненный цикл ловушки.
- @docs/ui/a11y/focus-trap-options.md — параметры `FocusTrapOptions`.
- @docs/advanced/vue/bitrixvue-overview.md — использование Vue в Bitrix Framework.
