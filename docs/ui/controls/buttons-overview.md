---
title: "Кнопки: обзор и создание Button"
description: "Расширение ui.buttons: выбор API для JavaScript, Vue и PHP, подключение, создание кнопки классом Button, методы render и renderTo."
ai_summary: "ui.buttons создает кнопки Button и SplitButton в браузере, Bitrix\\UI\\Buttons формирует HTML на сервере, ui.vue3.components.button дает Vue-компонент. Кнопка создается через new Button({text, color, onclick}) и вставляется методом renderTo(container). render() возвращает DOM-элемент. Кнопки можно передавать в системный диалог, messagebox и main.popup."
tags: [bitrix, ui, buttons, javascript, php, vue]
---

# Кнопки: обзор и создание Button

## Описание

`ui.buttons` — JavaScript-расширение Bitrix Framework для кнопок в интерфейсе. Оно создает одиночные кнопки `Button`, разделенные кнопки `SplitButton`, кнопки с меню, счетчиками, иконками и состояниями.

Используйте `ui.buttons`, когда нужно добавить действие в клиентский интерфейс или создать кнопку для другого UI-компонента. JavaScript API создает и меняет кнопку в браузере. PHP-классы `Bitrix\UI\Buttons` формируют HTML-кнопку на сервере и добавляют данные для инициализации JavaScript-объекта.

Выбор API зависит от места формирования кнопки:

- `Button` и `SplitButton` из `ui.buttons` — для модульного JavaScript, когда кнопку создает код в браузере;
- `ui.vue3.components.button` — для Vue-приложений на `ui.vue3`;
- `Bitrix\UI\Buttons` — для PHP-кода, когда HTML формирует сервер.

Кнопки `ui.buttons` можно передавать в системный диалог, окно сообщения и всплывающее окно или меню `main.popup`.

## Границы

- Покрывает: `ui.buttons`, создание `Button` и `SplitButton`, методы `render()` и `renderTo()`, выбор между JavaScript, Vue и PHP.
- Не покрывает: полный список параметров, методы управления, PHP-классы `Bitrix\UI\Buttons`.
- Смежное — `@docs/ui/controls/buttons-parameters.md`, `@docs/ui/controls/buttons-php.md`.

## Как выбрать

- Кнопку создает код в браузере — `Button` или `SplitButton` из `ui.buttons`.
- Кнопка в Vue-приложении — `ui.vue3.components.button`.
- HTML формирует сервер — PHP-классы `Bitrix\UI\Buttons`.

## Параметры

- `text` — текст кнопки.
- `color` — цветовой вариант из `ButtonColor`.
- `onclick` — обработчик клика, получает объект кнопки и событие.
- `menu` — параметры меню из `main.popup`; при наличии пунктов кнопка открывает меню по клику.
- `render()` — возвращает DOM-элемент кнопки.
- `renderTo(node)` — добавляет кнопку в контейнер и возвращает элемент.
- `getContainer()` — возвращает DOM-элемент кнопки.

## Пример

```php
\Bitrix\Main\UI\Extension::load('ui.buttons');
```

```js
import {
    Button,
    SplitButton,
    ButtonColor,
    ButtonIcon,
    ButtonSize,
    ButtonState,
    ButtonTag,
    AirButtonStyle,
} from 'ui.buttons';
```

```js
import { Button, ButtonColor } from 'ui.buttons';

const container = document.getElementById('actions-container');

if (container)
{
    const saveButton = new Button({
        text: 'Сохранить',
        color: ButtonColor.PRIMARY,
        onclick: () => {
            console.log('Сохранение');
        },
    });

    saveButton.renderTo(container);
}
```

В JavaScript метод `render()` возвращает DOM-элемент кнопки. Используйте его, если компонент принимает готовый элемент.

```js
const buttonNode = saveButton.render();
```

## Антипаттерны

### ❌ Создание кнопки вручную вместо Button
```js
// ПЛОХО
const button = document.createElement('button');
button.className = 'ui-btn ui-btn-primary';
button.textContent = 'Сохранить';
```
**Почему плохо:** ручная разметка не дает состояний `ButtonState`, счетчиков, меню, Air Design и методов управления — оформление разойдется с системным.
**Как надо:** создавать `new Button({...})` из `ui.buttons`.

### ❌ renderTo без проверки контейнера
```js
// ПЛОХО
const container = document.getElementById('actions-container');
const button = new Button({ text: 'Сохранить' });
button.renderTo(container);
```
**Почему плохо:** если элемента на странице нет, `getElementById` вернет `null` и вставка завершится ошибкой.
**Как надо:** проверять контейнер перед отрисовкой: `if (container) { button.renderTo(container); }`.

## Чек-лист

- [ ] Контейнер проверен перед вызовом `renderTo()`?
- [ ] Для Vue-приложения выбран `ui.vue3.components.button`, а не `Button` из `ui.buttons`?
- [ ] Расширение `ui.buttons` подключено до создания кнопки?
- [ ] Кнопка создана классом, а не ручной разметкой через `document.createElement()`?
- [ ] Для серверного рендера используется `Bitrix\UI\Buttons`, а не ручной HTML?

## Связанные разделы

- @docs/ui/controls/buttons-parameters.md — все параметры `Button`.
- @docs/ui/controls/buttons-methods.md — методы управления кнопкой.
- @docs/ui/controls/buttons-split.md — разделенная кнопка `SplitButton`.
- @docs/ui/controls/buttons-php.md — PHP-классы `Bitrix\UI\Buttons`.
