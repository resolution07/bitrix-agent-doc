---
title: "Мутация и клонирование компонентов"
description: "BitrixVue.mutateComponent и cloneComponent: плейсхолдер PARENT_TEMPLATE, доступ к parent-методам, parentWatch, префикс replace и совместимость."
ai_summary: "mutateComponent меняет поведение существующего мутабельного компонента, cloneComponent создает отдельный компонент на его основе. Шаблон расширяется через #PARENT_TEMPLATE#, исходные методы доступны с префиксом parent, свойства заменяются префиксом replace."
tags: [bitrix, vue, mutation, clone, components, frontend]
---

# Мутация и клонирование компонентов

## Описание

Поведение существующего мутабельного компонента можно изменить методом `BitrixVue.mutateComponent`.

```javascript
BitrixVue.mutateComponent(source, mutations): boolean
```

- `source` — имя компонента или ссылка на объект компонента. Для названий используйте формат `модуль-компонент` в `kebab-case`, например `ui-hint`, `timeman-schedule`.
- `mutations` — объект с изменениями: новые методы, вычисляемые свойства, шаблон.

Метод возвращает `true`, если мутация зарегистрирована, или `false`, если пытаетесь мутировать обычный Vue-компонент. Мутацию можно зарегистрировать до или после создания компонента, но она применится только перед первым рендерингом.

Клонирование создает новый компонент на основе существующего с внесенными изменениями. В отличие от мутации, клон — отдельный компонент. Клонировать можно и BitrixVue, и обычные Vue-компоненты. В BitrixVue 3 клон всегда создается из оригинального компонента, даже если к оригиналу уже применили мутации.

## Границы

- Покрывает: `BitrixVue.mutateComponent()`, `cloneComponent()`, плейсхолдер `#PARENT_TEMPLATE#`, доступ к `parent<Method>`, `parentWatch<Property>` и префиксы `replace*`.
- Не покрывает: объявление мутабельных компонентов и их внутреннюю структуру.
- Смежное — `@docs/advanced/vue/components.md`; возможности BitrixVue — `@docs/advanced/vue/bitrixvue-overview.md`.

## Как выбрать

- Нужно изменить поведение существующего мутабельного компонента — используйте `mutateComponent()`.
- Нужен отдельный компонент на основе существующего — используйте `cloneComponent()`.

## Параметры

- `BitrixVue.cloneComponent(source, mutations): BitrixVueComponentProxy` — создать клон.
- `#PARENT_TEMPLATE#` — плейсхолдер исходного шаблона.
- `parent<Method>` — вызов оригинального метода или свойства (первая буква после префикса — заглавная).
- `parentWatch<Property>` — вызов оригинального watcher.
- `replaceMixins`, `replaceInject`, `replaceEmits` — полная замена свойства.

## Пример

Мутация шаблона:

```javascript
import {BitrixVue} from 'ui.vue3';

// Мутируем компонент 'ui-alert' - меняем цвет текста на красный
BitrixVue.mutateComponent('ui-alert', {
    template: `
        <div style="color: red; padding: 10px;">
            Внимание: важное сообщение!
        </div>
    `
});
```

Расширение исходного шаблона:

```javascript
// Добавим красную рамку вокруг оригинального содержимого компонента 'ui-digits'
BitrixVue.mutateComponent('ui-digits', {
    template: `
        <div style="border: 1px solid red;">
            #PARENT_TEMPLATE#
        </div>
    `
});
```

Доступ к исходному методу:

```javascript
BitrixVue.mutateComponent('ui-example', {
    methods: {
        // Расширяем оригинальный метод sendText
        sendText(text) {
            const modifiedText = `[${text}]`;
            // Вызываем оригинальный метод с новым текстом
            this.parentSendText(modifiedText);
        }
    }
});
```

Мутация `watch`:

```javascript
watch: {
    counter(current, previous)
    {
        this.parentWatchCounter(current, previous);

        if (current === 10)
        {
            this.watcherText = `Watcher detects change counter ${current}`;
        }
    }
}
```

Полная замена свойства:

```javascript
BitrixVue.mutateComponent('ui-example', {
    replaceMixins: [ newMixin ] // Полностью заменит свойство mixins родителя
});
```

Клонирование:

```javascript
import {BitrixVue} from 'ui.vue3';
import {BaseComponent} from 'ui.original.component';

// Создаем клон с другим шаблоном
const MyClone = BitrixVue.cloneComponent(BaseComponent, {
    template: `<div>Клон! #PARENT_TEMPLATE#</div>`
});

// Используем клон как обычный компонент
BitrixVue.createApp({
    components: { MyClone },
    template: `<MyClone />`
}).mount('#app');
```

## Антипаттерны

### ❌ Использование `parent` для `watch`
```javascript
// ПЛОХО
this.parentCounter(current, previous);
```
**Почему плохо:** возникает путаница между наблюдением за свойством `watch` и другими мутациями, вызов не срабатывает.
**Как надо:** для watcher использовать префикс `parentWatch`: `this.parentWatchCounter(current, previous)`.

### ❌ Расчет на вечную совместимость клонов классических компонентов
**Почему плохо:** BitrixVue старается соблюдать обратную совместимость мутабельных компонентов, но для клонов классических Vue-компонентов она не гарантируется.
**Как надо:** после обновлений продукта проверять работоспособность мутаций и клонов.

## Чек-лист

- [ ] Мутируемый компонент объявлен мутабельным, а не обычным Vue?
- [ ] Имя компонента передано в формате `модуль-компонент` в kebab-case?
- [ ] Исходный шаблон подключен через плейсхолдер `#PARENT_TEMPLATE#`?
- [ ] Для watcher использован префикс `parentWatch`, а не `parent`?
- [ ] Мутации и клоны перепроверены после обновления продукта?

## Связанные разделы

- @docs/advanced/vue/components.md — типы компонентов.
- @docs/advanced/vue/bitrixvue-overview.md — возможности BitrixVue.
