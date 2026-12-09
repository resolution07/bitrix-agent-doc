---
title: "Методы чипа и Vue-компонент Chip"
description: "Управление чипом ui.system.chip после создания: setText, setDesign, setSize, setWithClear, setDropdown, getByNode, а также Vue-компонент из ui.system.chip.vue."
ai_summary: "Chip меняют методами setText, setDesign, setSize, setIcon, setImage, setWithClear, setDropdown и get-методами, не пересоздавая чип. Chip.getByNode(node) находит экземпляр по DOM-узлу. Vue-компонент принимает те же параметры, кроме dropdownActive."
tags: [bitrix, ui, chip, javascript, vue]
---

# Методы чипа и Vue-компонент Chip

## Описание

После создания чипа используйте методы, чтобы изменить состояние или получить текущие значения. В методы передают значения тех же типов, что и в одноименные параметры конструктора.

Метод `Chip.getByNode(node)` возвращает экземпляр `Chip` по DOM-узлу чипа или вложенному узлу. Если узел не относится к чипу или передан не DOM-узел, метод возвращает `null`.

Vue-компонент доступен в расширении `ui.system.chip.vue`. Он принимает те же параметры, что и JS-компонент, кроме `dropdownActive`. Обработчики передаются через события `click` и `clear`.

## Границы

- Покрывает: методы `Chip` — `setText`, `setDesign`, `setSize`, `setIcon`, `setWithClear`, `setDropdown`, геттеры, состояния и `Chip.getByNode()`.
- Не покрывает: параметры конструктора, значения `ChipDesign`, поле ввода с чипами.
- Смежное — `@docs/ui/system/chip.md`; чипы в поле — `@docs/ui/system/input.md`.

## Как выбрать

- Если нужен поворот стрелки по состоянию — JS-компонент с `setDropdownActive()`.
- Если интерфейс на Vue — компонент из `ui.system.chip.vue`, где `dropdownActive` нет.

## Параметры

- `render()` — корневой DOM-узел; повторный вызов возвращает тот же узел.
- `destroy()` — удаляет узел и отвязывает обработчики.
- `getWrapper()` — корневой DOM-узел или `null`, если чип не отрисован.
- `setSize(size)`, `setDesign(design)` — размер и оформление.
- `setText(text)` — текст без пересоздания чипа.
- `setIcon(icon)`, `setIconColor(color)`, `setIconBackground(background)` — иконка и ее цвета.
- `setImage(image)` — изображение слева.
- `setRounded(rounded)`, `setCollapsed(collapsed)` — форма и свернутый режим.
- `setCompact(compact)`, `setTrimmable(trimmable)` — ширина по содержимому и обрезка.
- `setWithClear(withClear)`, `setLock(lock)` — очистка и блокировка.
- `setDropdown(dropdown)`, `setDropdownActive(active)` — стрелка и ее состояние.
- `setOnClick(callback)`, `setOnClear(callback)` — обработчики.
- `getSize()`, `getDesign()`, `getImage()`, `getText()`, `getIcon()`, `getIconColor()`, `getIconBackground()` — чтение параметров.
- `isRounded()`, `isCollapsed()`, `isCompact()`, `isTrimmable()`, `isWithClear()`, `isDropdown()`, `isDropdownActive()`, `isLock()` — состояния режимов.

## Пример

```js
import { Chip, ChipDesign } from 'ui.system.chip';

const chip = new Chip({
    text: 'В работе',
});

chip.setText('Готово');
chip.setDesign(ChipDesign.TintedSuccess);
chip.setWithClear(true);
```

```js
import { Chip } from 'ui.system.chip';

document.addEventListener('click', (event) => {
    if (!(event.target instanceof HTMLElement))
    {
        return;
    }

    const chip = Chip.getByNode(event.target);

    if (chip)
    {
        console.log(chip.getText());
    }
});
```

Vue-компонент:

```js
import { Chip, ChipDesign, ChipSize } from 'ui.system.chip.vue';

export const ExampleComponent = {
    components: {
        Chip,
    },
    data()
    {
        return {
            ChipDesign,
            ChipSize,
            selected: true,
        };
    },
    methods: {
        handleClear()
        {
            this.selected = false;
        },
    },
    template: `
        <Chip
            v-if="selected"
            :size="ChipSize.Md"
            :design="ChipDesign.Outline"
            text="Клиент: ООО Ромашка"
            :withClear="true"
            @clear="handleClear"
        />
    `,
};
```

## Антипаттерны

### ❌ Пересоздание чипа ради смены текста
```js
// ПЛОХО
chip.destroy();
const newChip = new Chip({ text: 'Готово' });
container.append(newChip.render());
```
**Почему плохо:** теряются обработчики, позиция в DOM и состояние выпадающего списка.
**Как надо:** вызывать `chip.setText('Готово')`.

### ❌ Ожидание поворота стрелки во Vue
```js
// ПЛОХО
<Chip :dropdown="true" :dropdownActive="true" />
```
**Почему плохо:** Vue-компонент не принимает `dropdownActive` и не поворачивает стрелку по состоянию.
**Как надо:** добавлять внешний класс и CSS либо использовать JS-компонент с `setDropdownActive()`.

### ❌ `getByNode()` на текстовом узле
```js
// ПЛОХО
Chip.getByNode(event.target.firstChild);
```
**Почему плохо:** метод принимает DOM-узел элемента и возвращает `null` для текстовых узлов.
**Как надо:** передавать `event.target` после проверки `instanceof HTMLElement`.

## Чек-лист

- [ ] Меняется ли текст через `chip.setText()`, а не пересозданием чипа?
- [ ] Передается ли в `Chip.getByNode()` DOM-элемент после проверки `instanceof HTMLElement`?
- [ ] Вызываются ли сеттеры после `render()`, когда узел уже создан?
- [ ] Не ожидается ли во Vue поворот стрелки через `dropdownActive`?
- [ ] Обрабатывается ли `null` от `getWrapper()` до отрисовки чипа?

## Связанные разделы

- @docs/ui/system/chip.md — создание чипа.
- @docs/ui/system/chip-design.md — варианты оформления.
- @docs/ui/system/input.md — поле ввода с чипами.
