---
title: "Слоты и состояние каталога объектов"
description: "Слоты ui.entity-catalog: SLOT_GROUP, SLOT_MAIN_CONTENT_ITEM и заглушки, customComponents, переменные groupSlotProps и itemSlotProps, Stubs и States."
ai_summary: "Слоты заменяют части каталога шаблонами Vue: ключ — константа EntityCatalog.SLOT_*, значение — строка шаблона. Слот карточки получает itemSlotProps, слот группы — groupSlotProps с handleClick. Свои компоненты регистрируют в customComponents. States.useGlobalState отдает currentGroup, searchQuery, searchApplied, filtersApplied."
tags: [bitrix, ui, entity-catalog, vue, slots, javascript]
---

# Слоты и состояние каталога объектов

## Описание

Каталог собран на Vue 3. Почти любую его часть можно заменить своей разметкой, а своему компоненту — дать доступ к состоянию каталога. Части заменяют через слоты: параметр `slots` принимает объект, где ключ — константа класса `EntityCatalog`, а значение — строка с шаблоном Vue.

## Границы

- Покрывает: константы `EntityCatalog.SLOT_*`, `slots`, `itemSlotProps`, `groupSlotProps`, `customComponents`, `Hint`, директиву `v-feedback`, `Stubs` и `States`.
- Не покрывает: окно каталога и обновление данных, структуру групп.
- Смежное — `@docs/ui/data/entity-catalog.md`; окно — `@docs/ui/data/entity-catalog-popup.md`.

## Как выбрать

- Нужно заменить часть каталога — слот из `slots`; нужен свой компонент внутри слота — регистрировать его в `customComponents`.
- Нужно состояние каталога в своем компоненте — `States.useGlobalState`, а не переданные данные.

## Параметры

| Константа | Какую часть заменяет |
| --- | --- |
| `SLOT_GROUP_LIST_HEADER` | Область над списком групп |
| `SLOT_GROUP` | Группу в списке целиком |
| `SLOT_GROUP_LIST_FOOTER` | Область под списком групп |
| `SLOT_MAIN_CONTENT_HEADER` | Область над списком элементов |
| `SLOT_MAIN_CONTENT_FOOTER` | Область под списком элементов |
| `SLOT_MAIN_CONTENT_ITEM` | Карточку элемента целиком |
| `SLOT_MAIN_CONTENT_WELCOME_STUB` | Приветственную заглушку до первого выбора группы |
| `SLOT_MAIN_CONTENT_NO_SELECTED_GROUP_STUB` | Заглушку, когда группа не выбрана |
| `SLOT_MAIN_CONTENT_EMPTY_GROUP_STUB` | Заглушку пустой группы |
| `SLOT_MAIN_CONTENT_EMPTY_GROUP_STUB_TITLE` | Только текст заглушки пустой группы |
| `SLOT_MAIN_CONTENT_SEARCH_STUB` | Заглушку, когда поиск ничего не нашел |
| `SLOT_MAIN_CONTENT_SEARCH_NOT_FOUND` | Только текст заглушки поиска |
| `SLOT_MAIN_CONTENT_FILTERS_STUB` | Заглушку, когда фильтры скрыли все элементы |
| `SLOT_MAIN_CONTENT_FILTERS_STUB_TITLE` | Только текст заглушки фильтров |

Слот карточки получает данные элемента в `itemSlotProps`, слот группы — данные группы и обработчик нажатия в `groupSlotProps`. Если заменяете группу целиком, повесьте на разметку `groupSlotProps.handleClick`, иначе выбор группы работать не будет.

Свои компоненты регистрируют параметром `customComponents`. В шаблонах слотов доступны `Hint` (свойства `text` и `position`) и директива `v-feedback`, открывающая форму обратной связи.

Состояние читают из `States.useGlobalState`: `currentGroup`, `searchQuery` (в нижнем регистре), `searchApplied`, `filtersApplied`, `shouldShowWelcomeStub`.

## Пример

```js
slots: {
    [EntityCatalog.SLOT_GROUP]: `
        <li class="document-catalog__group" @click="groupSlotProps.handleClick">
            {{ groupSlotProps.groupData.name }}
        </li>
    `,
},
```

```js
const catalog = new EntityCatalog({
    groups: documentGroups,
    items: documentTemplates,
    customComponents: {
        TemplatePreview,
    },
    slots: {
        [EntityCatalog.SLOT_MAIN_CONTENT_ITEM]: '<TemplatePreview :item="itemSlotProps.itemData" />',
        [EntityCatalog.SLOT_MAIN_CONTENT_HEADER]: '<div class="document-catalog__hint">Выберите шаблон документа</div>',
    },
});
```

```js
import { Stubs, States } from 'ui.entity-catalog';
import { mapState } from 'ui.vue3.pinia';

export const EmptyTemplatesStub = {
    name: 'empty-templates-stub',
    components: {
        EmptyContent: Stubs.EmptyContent,
    },
    computed: {
        isRecentGroup()
        {
            return this.currentGroup?.id === 'recent';
        },
        ...mapState(States.useGlobalState, ['currentGroup']),
    },
    template: `
        <EmptyContent>
            <span v-if="isRecentGroup">Вы еще не выбирали шаблоны</span>
            <span v-else>Шаблонов этого типа пока нет</span>
        </EmptyContent>
    `,
};
```

## Антипаттерны

### ❌ Слот из пользовательских данных
```js
// ПЛОХО: строка слота выполняется как шаблон
slots: { [EntityCatalog.SLOT_MAIN_CONTENT_HEADER]: userHtml }
```
**Почему плохо:** значение слота подставляется в шаблон как разметка и выполняется; экранирования в этом месте нет, поэтому данные пользователя или сервера дают XSS.
**Как надо:** передавать такие данные через `customData` элемента и выводить внутри своего компонента.

### ❌ Своя разметка группы без handleClick
```js
// ПЛОХО: выбор группы не работает
slots: {
    [EntityCatalog.SLOT_GROUP]: '<li>{{ groupSlotProps.groupData.name }}</li>',
}
```
**Почему плохо:** обработчик выбора группы приходит в `groupSlotProps.handleClick`; без него нажатие на свою разметку ничего не делает.
**Как надо:** добавлять `@click="groupSlotProps.handleClick"` на свою разметку.

### ❌ Свой компонент без customComponents
```js
// ПЛОХО: компонент не разрешится в шаблоне
slots: { [EntityCatalog.SLOT_MAIN_CONTENT_ITEM]: '<TemplatePreview />' }
```
**Почему плохо:** каталог регистрирует в приложении только компоненты из `customComponents`, остальные теги в шаблоне слота не найдутся.
**Как надо:** передавать компонент в `customComponents` вместе со слотом.

## Чек-лист

- [ ] Своя разметка группы вызывает `groupSlotProps.handleClick`?
- [ ] Все компоненты из шаблонов слотов переданы в `customComponents`?
- [ ] В слоты не попадают данные пользователя или сервера без экранирования?
- [ ] Состояние читается из `States.useGlobalState`, а не дублируется в своих переменных?
- [ ] Ключи слотов заданы константами `EntityCatalog.SLOT_*`?

## Связанные разделы

- @docs/ui/data/entity-catalog.md — создание каталога.
- @docs/ui/data/entity-catalog-popup.md — окно и обновление данных.
- @docs/ui/forms/feedback-form.md — форма обратной связи для директивы `v-feedback`.
