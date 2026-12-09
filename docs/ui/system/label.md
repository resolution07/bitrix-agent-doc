---
title: "Системная метка ui.system.label"
description: "Метка Label расширения ui.system.label: параметры value, size, style, border, icon, размеры LabelSize и стили LabelStyle для статусов и категорий."
ai_summary: "Label выводит короткий статус в скругленном контейнере. Параметры: value, size из LabelSize (MD, SM, XS), style из LabelStyle, border и icon. Стили делятся на заполненные, инвертированные, тонированные, дополнительные и Bitrix GPT."
tags: [bitrix, ui, label, javascript, system]
---

# Системная метка ui.system.label

## Описание

Системная метка — компактный компонент для короткого статуса, признака или категории. Метка выводит текст в скругленном контейнере и поддерживает три размера, цветовые стили, рамку и режим иконки.

Компонент используют, где нужно показать состояние объекта рядом с названием, строкой списка, карточкой или элементом формы. Если метка должна запускать действие по клику, обработчик добавляют на внешний контейнер или выбирают другой интерактивный компонент.

В Bitrix Framework за системную метку отвечает расширение `ui.system.label`. Оно экспортирует класс `Label`, объекты `LabelSize`, `LabelStyle`, `LabelIcon` и Vue-компонент. Разметку метки можно собрать и на сервере PHP-классом.

Короткий статус выводит и второе расширение — `ui.label`: его выбирают, когда нужен цвет из `LabelColor`, метка-ссылка или индикатор загрузки.

## Границы

- Покрывает: `Label` из `ui.system.label` — `value`, `size` из `LabelSize`, `style` из `LabelStyle`, `border`, `icon`.
- Не покрывает: методы изменения метки, серверную сборку, метку `ui.label` с `LabelColor`.
- Смежное — `@docs/ui/system/label-icons-and-methods.md`; Vue-компонент — `@docs/ui/system/label-vue.md`.

## Как выбрать

- Если нужен статус в актуальном системном оформлении — `ui.system.label`.
- Если нужен цвет из `LabelColor`, метка-ссылка или индикатор — `ui.label`.
- Если нужна серверная разметка — PHP-класс `Label` из `ui.system.label`.

## Параметры

- `value` — строка с текстом метки; по умолчанию пустая строка.
- `size` — размер из `LabelSize`. По умолчанию `LabelSize.MD`.
- `style` — цветовой стиль из `LabelStyle`. По умолчанию `LabelStyle.FILLED`.
- `border` — внутренняя рамка.
- `icon` — иконка из `LabelIcon`; в этом режиме метка показывает только иконку.

Размеры:

- `LabelSize.MD` — значение `md`.
- `LabelSize.SM` — значение `sm`.
- `LabelSize.XS` — значение `xs`.

Заполненные стили: `FILLED_EXTRA`, `FILLED`, `FILLED_ALERT`, `FILLED_WARNING`, `FILLED_SUCCESS`, `FILLED_NO_ACCENT`.

Инвертированные: `FILLED_INVERTED`, `FILLED_ALERT_INVERTED`, `FILLED_WARNING_INVERTED`, `FILLED_SUCCESS_INVERTED`, `FILLED_NO_ACCENT_INVERTED`.

Тонированные: `TINTED`, `TINTED_SUCCESS`, `TINTED_WARNING`, `TINTED_ALERT`, `TINTED_VIOLET`, `TINTED_NO_ACCENT`.

Дополнительные: `COLLAB`, `OUTLINE_NO_ACCENT`. Стили Bitrix GPT: `FILLED_BITRIX_GPT`, `TINTED_BITRIX_GPT`, `OUTLINE_BITRIX_GPT`.

## Пример

```js
import { Label, LabelSize, LabelStyle } from 'ui.system.label';

const label = new Label({
    value: 'Новый',
    size: LabelSize.MD,
    style: LabelStyle.TINTED_SUCCESS,
});

document.getElementById('label-container').append(label.render());
```

```php
\Bitrix\Main\UI\Extension::load('ui.system.label');
```

## Антипаттерны

### ❌ Строковые значения стиля и размера
```js
// ПЛОХО
new Label({ value: 'CRM', size: 'sm', style: 'tinted-success' });
```
**Почему плохо:** компонент поддерживает только значения из `LabelSize` и `LabelStyle`, строки не применяются.
**Как надо:** передавать константы: `LabelSize.SM` и `LabelStyle.TINTED_SUCCESS`.

### ❌ Метка как кнопка
```js
// ПЛОХО
new Label({ value: 'Удалить' }).render().addEventListener('click', remove);
```
**Почему плохо:** метка не интерактивный компонент: нет состояний наведения и фокуса, недоступна с клавиатуры.
**Как надо:** использовать кнопку или чип с `onClick`, а метку оставить для статуса.

## Чек-лист

- [ ] Передаются ли `size` и `style` константами `LabelSize` и `LabelStyle`?
- [ ] Не используется ли метка как кнопка с обработчиком клика?
- [ ] Не передан ли `icon` вместе с `value`?
- [ ] Выбран ли `ui.system.label`, если не нужны `LabelColor`, ссылка или статус?
- [ ] Задается ли `border`, только если метку нужно отделить от фона?

## Связанные разделы

- @docs/ui/system/label-icons-and-methods.md — иконки, рамка и методы.
- @docs/ui/system/label-php.md — сборка метки на сервере.
- @docs/ui/system/label-vue.md — Vue-компонент метки.
