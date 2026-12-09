---
title: "Методы системного меню и Vue-компонент BMenu"
description: "Методы Menu ui.system.menu: show, close, destroy, updateItems, а также Vue-компонент BMenu из ui.system.menu.vue с параметром options и событием close."
ai_summary: "Menu поддерживает show(bindElement), close, destroy и updateItems(itemsOptions). После destroy() нужно создавать новый экземпляр. Vue-компонент BMenu принимает options с теми же параметрами, что класс Menu, и вызывает событие close."
tags: [bitrix, ui, menu, javascript, vue]
---

# Методы системного меню и Vue-компонент BMenu

## Описание

Используйте методы `Menu`, чтобы обновлять пункты и закрывать уже созданное меню. Метод `updateItems(itemsOptions)` заменяет список пунктов в уже созданном меню — это основной способ обновить меню без пересоздания.

Метод `destroy()` удаляет меню и вложенные меню. Чтобы снова показать меню после `destroy()`, создайте новый экземпляр `Menu`.

В расширении `ui.system.menu.vue` доступен Vue-компонент `BMenu`. Он принимает `options` с теми же параметрами, что и класс `Menu`. Когда меню закрывается, `BMenu` вызывает событие `close`.

## Границы

- Покрывает: методы `Menu` — `show(bindElement)`, `close()`, `destroy()`, `updateItems()`, а также Vue-компонент `BMenu`.
- Не покрывает: создание меню, оформление пунктов и секций, вложенные меню.
- Смежное — `@docs/ui/system/menu.md`; вложенные меню — `@docs/ui/system/menu-extras.md`.

## Как выбрать

- Если нужно обновить пункты — `updateItems()`, а не правка `options.items`.
- Если меню больше не нужно — `destroy()`, для повторного показа — новый экземпляр.

## Параметры

- `show(bindElement)` — показывает меню рядом с переданным элементом или рядом с `bindElement` из параметров.
- `close()` — закрывает текущее меню.
- `destroy()` — удаляет меню и вложенные меню.
- `updateItems(itemsOptions)` — заменяет список пунктов.

Vue-компонент `BMenu`:

- `options` — объект с параметрами `Menu`.
- `close` — событие закрытия меню.

Если Vue-компонент используется на странице, загрузите расширение `ui.system.menu.vue` из PHP.

## Пример

```js
import { Menu } from 'ui.system.menu';

const menu = new Menu({
    closeOnItemClick: false,
    items: [
        {
            id: 'draft',
            title: 'Черновик',
            isSelected: true,
            onClick: () => {},
        },
    ],
});

menu.show(document.getElementById('status-button'));

menu.updateItems([
    {
        id: 'published',
        title: 'Опубликовано',
        isSelected: true,
        onClick: () => {},
    },
]);
```

```php
\Bitrix\Main\UI\Extension::load('ui.system.menu.vue');
```

```js
import { BMenu } from 'ui.system.menu.vue';

export const ActionsMenu = {
    components: { BMenu },
    data()
    {
        return {
            isMenuShown: false,
        };
    },
    computed: {
        menuOptions()
        {
            return {
                bindElement: this.$refs.actionsButton,
                items: [
                    {
                        id: 'edit',
                        title: 'Редактировать',
                        onClick: () => {},
                    },
                ],
            };
        },
    },
    template: `
        <button ref="actionsButton" @click="isMenuShown = true">
            Действия
        </button>
        <BMenu
            v-if="isMenuShown"
            :options="menuOptions"
            @close="isMenuShown = false"
        />
    `,
};
```

## Антипаттерны

### ❌ Повторный `show()` после `destroy()`
```js
// ПЛОХО
menu.destroy();
menu.show(button);
```
**Почему плохо:** `destroy()` удаляет меню и вложенные меню, поэтому показывать уже нечего.
**Как надо:** создавать новый экземпляр `Menu` после `destroy()`.

### ❌ Ручная перестройка `items` вместо `updateItems()`
```js
// ПЛОХО
menu.options.items = newItems;
```
**Почему плохо:** прямое изменение параметров не перерисовывает меню: DOM остается прежним.
**Как надо:** вызывать `menu.updateItems(newItems)`.

### ❌ `v-if` без обработки `close`
```js
// ПЛОХО
<BMenu v-if="isMenuShown" :options="menuOptions" />
```
**Почему плохо:** при закрытии меню флаг `isMenuShown` не сбрасывается, и следующее открытие может не сработать.
**Как надо:** подписываться на `@close` и сбрасывать состояние.

## Чек-лист

- [ ] Создается ли новый экземпляр `Menu` после `destroy()`?
- [ ] Обновляется ли список через `updateItems()`?
- [ ] Сбрасывается ли флаг показа в обработчике `@close` у `BMenu`?
- [ ] Передается ли в `show()` существующий элемент привязки?
- [ ] Загружено ли расширение `ui.system.menu.vue` для Vue-страницы?

## Связанные разделы

- @docs/ui/system/menu.md — создание меню.
- @docs/ui/system/menu-design.md — оформление.
- @docs/ui/system/menu-extras.md — вложенные меню и кнопки.
