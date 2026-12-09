---
title: "Готовые кнопки SaveButton и другие"
description: "Готовые классы кнопок ui.buttons: AddButton, SaveButton, CreateButton, CancelButton, ApplyButton, SendButton, CloseButton, SettingsButton и их Split-варианты."
ai_summary: "Расширение экспортирует классы с локализованным текстом и базовым оформлением: AddButton (Добавить, SUCCESS), ApplyButton (Применить, LIGHT_BORDER), CancelButton (Отменить, LINK), SaveButton (Сохранить, SUCCESS), SettingsButton (иконка SETTING). Все принимают параметры Button и переопределяют значения по умолчанию."
tags: [bitrix, ui, buttons, javascript, localization]
---

# Готовые кнопки SaveButton и другие

## Описание

Расширение экспортирует классы с локализованным текстом и базовым оформлением. Все они принимают параметры `Button`, которыми можно переопределить значения по умолчанию. Готовые классы избавляют от ручного выбора текста и цвета для типовых действий.

## Границы

- Покрывает: готовые классы `AddButton`, `SaveButton`, `CreateButton`, `CancelButton`, `ApplyButton`, `SendButton`, `CloseButton`, `SettingsButton` и Split-варианты.
- Не покрывает: базовый класс `Button`, значения `ButtonColor`, ручное создание разделенной кнопки.
- Смежное — `@docs/ui/controls/buttons-colors.md`, `@docs/ui/controls/buttons-split.md`.

## Как выбрать

- Типовое действие с известным текстом — готовый класс; нестандартное — `Button` с явным текстом.

## Параметры

| Класс | Значения по умолчанию |
| --- | --- |
| `AddButton` | Текст «Добавить», цвет `SUCCESS` |
| `ApplyButton` | Текст «Применить», цвет `LIGHT_BORDER` |
| `CancelButton` | Текст «Отменить», цвет `LINK` |
| `CloseButton` | Текст «Закрыть», цвет `LINK` |
| `CreateButton` | Текст «Создать», цвет `SUCCESS` |
| `SaveButton` | Текст «Сохранить», цвет `SUCCESS` |
| `SendButton` | Текст «Отправить», цвет `SUCCESS` |
| `SettingsButton` | Иконка `SETTING`, цвет `LIGHT_BORDER`, без признака выпадающего меню |

Для разделенных кнопок доступны `AddSplitButton`, `ApplySplitButton`, `CancelSplitButton`, `CloseSplitButton`, `CreateSplitButton`, `SaveSplitButton` и `SendSplitButton`. Они используют те же тексты и цвета, что и одноименные одиночные кнопки.

## Пример

```js
import { SaveButton } from 'ui.buttons';

const button = new SaveButton({
    onclick: () => {
        console.log('Сохранение');
    },
});

const container = document.getElementById('actions-container');
if (container)
{
    button.renderTo(container);
}
```

## Антипаттерны

### ❌ Ручной текст вместо готового класса
```js
// ПЛОХО
const button = new Button({ text: 'Сохранить', color: ButtonColor.SUCCESS });
```
**Почему плохо:** текст «Сохранить» зашит в код и не локализуется; при смене языка интерфейса кнопка останется на языке разработчика. Готовый `SaveButton` уже содержит локализованный текст и правильный цвет.
**Как надо:** `new SaveButton({ onclick })` — при необходимости переопределить только обработчик.

### ❌ Переопределение цвета у готового класса без причины
```js
// ПЛОХО
new SaveButton({ color: ButtonColor.DANGER });
```
**Почему плохо:** готовый класс уже задает системный цвет для своего действия; переопределение ломает единообразие и семантику (зеленый «Сохранить» стал красным).
**Как надо:** оставлять значения по умолчанию, а `color` менять только для осознанного сценария вроде опасного действия.

## Чек-лист

- [ ] Для типового действия используется готовый класс вместо ручного текста?
- [ ] Текст кнопки не зашит строкой, а берется из локализованного класса?
- [ ] Цвет по умолчанию не переопределен без причины?
- [ ] Для разделенной кнопки выбран вариант `*SplitButton`?
- [ ] Параметры `Button` переданы только для осознанного переопределения?

## Связанные разделы

- @docs/ui/controls/buttons-overview.md — создание кнопки.
- @docs/ui/controls/buttons-colors.md — значения `ButtonColor`.
- @docs/ui/controls/buttons-split.md — разделенные кнопки.
