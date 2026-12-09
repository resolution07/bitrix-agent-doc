---
title: "Метки: иконки, рамка и методы Label"
description: "Режим иконки LabelIcon, внутренняя рамка border, методы Label setValue, setSize, setStyle, setBordered, setIcon и правила их применения после render()."
ai_summary: "Параметр icon переводит метку в квадратный режим иконки: доступны CHECK, ATTENTION, CROSS, QUESTION и контурные варианты. border добавляет внутреннюю рамку. Сеттеры setSize и setStyle принимают только константы, setIcon вызывают после render()."
tags: [bitrix, ui, label, icons, javascript]
---

# Метки: иконки, рамка и методы Label

## Описание

Передайте `icon`, чтобы вывести метку как квадратную иконку: в этом режиме метка показывает только иконку без текста. Чтобы вернуться к текстовому режиму, передайте `LabelIcon.NONE` или пустое значение.

Передайте `border: true`, чтобы добавить внутреннюю рамку. Рамку показывают для тонированных и контурных стилей, когда метку нужно визуально отделить от фона.

Методы `setSize()` и `setStyle()` применяют только значения из `LabelSize` и `LabelStyle`: при другом значении текущее оформление не изменится. Вызывайте `setIcon()` после `render()` — метод меняет отображение уже созданной метки.

## Границы

- Покрывает: `LabelIcon`, параметр `border` и методы `Label` — `setValue`, `setSize`, `setStyle`, `setBordered`, `setIcon`.
- Не покрывает: стили `LabelStyle`, серверную сборку и Vue-компонент метки.
- Смежное — `@docs/ui/system/label.md`; серверная сборка — `@docs/ui/system/label-php.md`.

## Как выбрать

- Если нужен текстовый статус — обычная метка с `value`.
- Если нужен квадратный значок — `icon` из `LabelIcon` без `value`.
- Если метку нужно отделить от фона — `border: true` у тонированных и контурных стилей.

## Параметры

Значения `LabelIcon`:

- `LabelIcon.NONE` — без иконки, пустое значение.
- `LabelIcon.CHECK` — галочка, значение `check`.
- `LabelIcon.ATTENTION` — предупреждение, значение `attention`.
- `LabelIcon.CROSS` — крестик, значение `cross`.
- `LabelIcon.QUESTION` — вопрос, значение `question`.
- `LabelIcon.CHECK_STROKE` — контурная галочка, значение `checkStroke`.
- `LabelIcon.CROSS_STROKE` — контурный крестик, значение `crossStroke`.
- `LabelIcon.PROCESS_STROKE` — контурный индикатор процесса, значение `processStroke`.

Методы:

- `render()` — создает и возвращает корневой DOM-узел.
- `destroy()` — удаляет DOM-узел метки.
- `setValue(value)` и `getValue()` — текст.
- `setSize(size)` и `getSize()` — размер.
- `setStyle(style)` и `getStyle()` — стиль.
- `setBordered(flag)` — рамка; по умолчанию `flag` равен `true`.
- `setIcon(icon)` — иконка, `LabelIcon.NONE` возвращает текстовый режим.

## Пример

```js
import { Label, LabelIcon, LabelStyle } from 'ui.system.label';

const label = new Label({
    style: LabelStyle.FILLED_SUCCESS,
    icon: LabelIcon.CHECK,
});
```

```js
import { Label, LabelStyle, LabelIcon } from 'ui.system.label';

const label = new Label({
    value: 'В обработке',
});

document.getElementById('label-container').append(label.render());

label.setStyle(LabelStyle.TINTED_WARNING);
label.setIcon(LabelIcon.PROCESS_STROKE);
label.setValue('Проверяется');
```

```js
import { Label, LabelStyle } from 'ui.system.label';

const label = new Label({
    value: 'Черновик',
    style: LabelStyle.TINTED_NO_ACCENT,
    border: true,
});
```

## Антипаттерны

### ❌ `setIcon()` до `render()`
```js
// ПЛОХО
const label = new Label({ value: 'Готово' });
label.setIcon(LabelIcon.CHECK);
container.append(label.render());
```
**Почему плохо:** метод меняет отображение уже созданной метки, а до отрисовки узла нет — иконка не появится.
**Как надо:** передавать иконку в конструкторе или вызывать `setIcon()` после `render()`.

### ❌ Неверное значение в сеттере
```js
// ПЛОХО
label.setStyle({ color: 'green' });
```
**Почему плохо:** сеттер принимает только значения `LabelStyle`, объект игнорируется и оформление не меняется.
**Как надо:** передавать `LabelStyle.TINTED_SUCCESS`.

### ❌ Текст вместе с иконкой
```js
// ПЛОХО
new Label({ value: 'Готово', icon: LabelIcon.CHECK });
```
**Почему плохо:** в режиме иконки метка показывает только иконку, текст будет скрыт.
**Как надо:** выбирать один режим: текстовая метка или квадратная иконка.

## Чек-лист

- [ ] Вызывается ли `setIcon()` после `render()`?
- [ ] Передаются ли в `setSize()` и `setStyle()` только константы?
- [ ] Не передаются ли `value` и `icon` одновременно?
- [ ] Возвращается ли метка в текстовый режим через `LabelIcon.NONE`?
- [ ] Добавляется ли `border` только к стилям, где рамка предусмотрена?

## Связанные разделы

- @docs/ui/system/label.md — создание метки и стили.
- @docs/ui/system/label-php.md — серверная сборка разметки.
- @docs/ui/system/label-vue.md — Vue-компонент метки.
