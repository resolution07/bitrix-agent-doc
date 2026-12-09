---
title: "Закрытие, методы и Vue-версия системного алерта"
description: "Управление Alert из ui.system.alert: hasCloseButton, closeButtonClick, методы render и destroy, свойства content и design, Vue-компонент Alert."
ai_summary: "Компонент не удаляет алерт сам: чтобы убрать блок, вызывают destroy() в closeButtonClick или onClose. Метод render() возвращает корневой узел повторно, destroy() отвязывает обработчики. Vue-версия принимает design, hasCloseButton и leftImage."
tags: [bitrix, ui, alert, javascript, vue]
---

# Закрытие, методы и Vue-версия системного алерта

## Описание

Компонент сам не удаляет алерт по клику, а только вызывает обработчик закрытия. Чтобы удалить алерт при закрытии, вызовите `destroy()` в `events.closeButtonClick` или в обработчике, заданном через `onClose`.

Публичные свойства и методы `Alert` позволяют управлять состоянием компонента после создания: прочитать или заменить содержимое, оформление, изображение и кнопку закрытия.

## Границы

- Покрывает: `Alert` — `render()`, `destroy()`, свойства `content`, `design`, `leftImage`, `hasCloseButton`, `onClose`, `container` и Vue-компонент.
- Не покрывает: создание алерта, значения `AlertDesign`, варианты оформления и подключение расширения.
- Смежное — `@docs/ui/system/alert.md`; работа с Vue 3 — `@docs/advanced/vue/bitrixvue-overview.md`.

## Как выбрать

- Если интерфейс на обычном JavaScript — класс `Alert` из `ui.system.alert`.
- Если интерфейс на Vue — компонент из `ui.system.alert.vue` с событием `closeButtonClick`.

## Параметры

Методы и свойства `Alert`:

- `render()` — возвращает корневой DOM-узел алерта. Повторный вызов возвращает тот же узел.
- `destroy()` — удаляет DOM-узел алерта и отвязывает обработчик кнопки закрытия.
- `content` — чтение и замена содержимого.
- `design` — чтение и замена варианта оформления.
- `leftImage` — чтение и замена URL изображения слева.
- `hasCloseButton` — показать или скрыть кнопку закрытия.
- `onClose` — чтение и замена обработчика кнопки закрытия.
- `container` — корневой DOM-узел или `null`, если компонент еще не отрисован.

Vue-версия доступна через пространство `Vue` расширения `ui.system.alert` и через `ui.system.alert.vue`. Компонент принимает `design`, `hasCloseButton`, `leftImage` и генерирует событие `closeButtonClick`.

## Пример

```js
import { Alert, AlertDesign } from 'ui.system.alert';

const alert = new Alert({
    design: AlertDesign.tintedAlert,
    content: 'Не удалось сохранить изменения.',
    hasCloseButton: true,
    events: {
        closeButtonClick: () => {
            alert.destroy();
        },
    },
});

document.getElementById('alert-container').append(alert.render());
```

Vue-компонент:

```js
import { AlertDesign } from 'ui.system.alert';
import { Alert } from 'ui.system.alert.vue';

export const ExampleComponent = {
    components: {
        Alert,
    },
    data()
    {
        return {
            AlertDesign,
        };
    },
    methods: {
        handleClose()
        {
            // Обработайте закрытие алерта.
        },
    },
    template: `
        <Alert
            :design="AlertDesign.tintedWarning"
            :hasCloseButton="true"
            @closeButtonClick="handleClose"
        >
            Проверьте обязательные поля.
        </Alert>
    `,
};
```

## Антипаттерны

### ❌ Ожидание автозакрытия алерта
```js
// ПЛОХО
new Alert({ content: 'Ошибка', hasCloseButton: true });
```
**Почему плохо:** компонент только вызывает обработчик, поэтому кнопка визуально закрывает блок, а сам узел остается в DOM.
**Как надо:** вызывать `alert.destroy()` в `events.closeButtonClick`.

### ❌ Обращение к `container` до `render()`
```js
// ПЛОХО
alert.container.classList.add('is-visible');
```
**Почему плохо:** до отрисовки `container` равен `null`, и код упадет с ошибкой.
**Как надо:** сначала вызывать `render()`, а затем работать с `container`.

### ❌ Повторное использование уничтоженного алерта
```js
// ПЛОХО
alert.destroy();
container.append(alert.render());
```
**Почему плохо:** `destroy()` отвязывает обработчики, поэтому восстановленный узел не реагирует на кнопку закрытия.
**Как надо:** создавать новый экземпляр `Alert` вместо восстановления старого.

## Чек-лист

- [ ] Вызывается ли `alert.destroy()` в `closeButtonClick`, если алерт должен исчезнуть?
- [ ] Обращается ли код к `container` только после `render()`?
- [ ] Создается ли новый экземпляр `Alert` вместо повторного `render()` после `destroy()`?
- [ ] Передается ли пользовательский текст в `content` DOM-узлом с `textContent`?
- [ ] Подключено ли расширение `ui.system.alert` до создания алерта?

## Связанные разделы

- @docs/ui/system/alert.md — создание алерта и оформление.
- @docs/ui/system/dialog.md — модальный диалог с кнопками.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue 3 в Bitrix Framework.
