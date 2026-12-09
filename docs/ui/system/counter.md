---
title: "Счетчик Counter: создание"
description: "Расширение ui.cnt и класс Counter: выбор API, подключение, создание счетчика, параметры value, maxValue, node, id, двойной счетчик и hideIfZero."
ai_summary: "ui.counter подключает расширение ui.cnt с классом Counter. Счетчик создают через new Counter({value, color, size}) и размещают методом renderTo(node). value по умолчанию 0, maxValue 99 показывает 99+, usePercentSymbol снимает ограничение. Параметры isDouble и secondaryColor дают вторую подложку, hideIfZero скрывает ноль только с Air Design."
tags: [bitrix, ui, counter, javascript, ui-cnt]
---

# Счетчик Counter: создание

## Описание

`ui.counter` — расширение Bitrix Framework для счетчика: небольшой овальной метки с числом. Счетчик показывает количество непрочитанных сообщений, новых задач или незакрытых дел. Разместите его рядом с пунктом меню, вкладкой, кнопкой или названием группы.

JavaScript-класс `Counter` создает и меняет счетчик в браузере. PHP-класс `Bitrix\UI\Counter\Counter` формирует готовый HTML на сервере.

API выбирают по месту формирования счетчика: `Counter` из `ui.cnt` — для модульного JavaScript, `ui.vue3.components.counter` — для Vue, `Bitrix\UI\Counter\Counter` — для PHP. У кнопки свой счетчик: его задают параметры самой кнопки.

```php
\Bitrix\Main\UI\Extension::load('ui.counter');
```

Расширение `ui.counter` не содержит своего кода: оно подключает расширение `ui.cnt`. Короткое имя `ui.cnt` защищает файлы от блокировки браузерными расширениями, а имя `ui.counter` остается для совместимости.

```js
import { Counter, CounterColor, CounterSize, CounterStyle } from 'ui.cnt';
```

После загрузки расширения те же имена доступны глобально: `BX.UI.Counter`, `BX.UI.CounterColor`, `BX.UI.CounterSize` и `BX.UI.CounterStyle`. Наборы значений доступны и как свойства класса: `Counter.Color`, `Counter.Size` и `Counter.Style`.

## Границы

- Покрывает: расширение `ui.counter` и класс `Counter` из `ui.cnt` — `value`, `maxValue`, `color`, `size`, `useAirDesign`, `isDouble`, `node`, `renderTo()`.
- Не покрывает: методы изменения, серверный класс, Vue-компонент счетчика.
- Смежное — `@docs/ui/system/counter-methods.md`; счетчик внутри кнопки — `@docs/ui/controls/buttons-counters.md`.

## Как выбрать

- Если счетчик создается в модульном JavaScript — `Counter` из `ui.cnt`.
- Если счетчик нужен во Vue — `ui.vue3.components.counter`.
- Если готовый HTML формируется на сервере — `Bitrix\UI\Counter\Counter`.
- Если счетчик нужен у кнопки — параметры самой кнопки.

## Параметры

- `value` — число счетчика. Неотрицательное; отрицательное конструктор выводит как есть, к нулю его приводят только `update()` и `setValue()`. По умолчанию `0`.
- `maxValue` — предельное число. Если `value` больше, счетчик показывает `maxValue` со знаком `+`, например `99+`. По умолчанию `99`.
- `usePercentSymbol` — знак процента после числа. При `true` счетчик выводит `value` целиком и не ограничивает по `maxValue`.
- `color` — цвет из `CounterColor`, по умолчанию `PRIMARY`. Действует без Air Design.
- `size` — размер из `CounterSize`, по умолчанию `MEDIUM`.
- `useAirDesign` — оформление Air Design, по умолчанию `false`.
- `style` — стиль Air Design из `CounterStyle`, по умолчанию `FILLED`.
- `border` — светлая рамка вокруг счетчика, по умолчанию `false`.
- `isDouble` — вторая подложка, сдвинутая вправо за основным счетчиком.
- `secondaryColor` — цвет второй подложки из `CounterColor`, только с `isDouble: true`.
- `animate` — анимация при смене числа.
- `hideIfZero` — скрытие при нуле, только с `useAirDesign: true`.
- `node` — готовый DOM-узел под счетчик: класс очищает его и размещает содержимое.
- `id` — значение атрибута `id` у узла счетчика.

## Пример

```js
import { Counter, CounterColor, CounterSize } from 'ui.cnt';

const counter = new Counter({
    value: 12,
    color: CounterColor.DANGER,
    size: CounterSize.MEDIUM,
});

counter.renderTo(document.getElementById('counter-container'));
```

`renderTo()` добавляет счетчик в конец переданного узла и возвращает DOM-узел. Если аргумент не DOM-узел, метод возвращает `null` и ничего не размещает. `render()` возвращает узел, но не размещает его. Повторные вызовы `render()`, `renderTo()` и `getContainer()` возвращают один и тот же узел.

## Антипаттерны

### ❌ Отрицательное значение в конструкторе
```js
// ПЛОХО
const counter = new Counter({ value: -1 });
```
**Почему плохо:** конструктор выводит отрицательное значение как есть, и пользователь увидит счетчик `-1`.
**Как надо:** передавать неотрицательное число, а к нулю приводить через `update()` или `setValue()`.

### ❌ hideIfZero без Air Design
```js
// ПЛОХО
const counter = new Counter({ value: 0, hideIfZero: true });
```
**Почему плохо:** `hideIfZero` работает только с `useAirDesign: true`, поэтому нулевой счетчик останется видимым.
**Как надо:** включать `useAirDesign: true` вместе с `hideIfZero`.

## Чек-лист

- [ ] Не передается ли отрицательное значение в конструктор?
- [ ] Включен ли `useAirDesign`, если используется `hideIfZero`?
- [ ] Передается ли в `value` и `maxValue` только число?
- [ ] Размещается ли счетчик через `renderTo()` с проверкой результата на `null`?
- [ ] Подключено ли расширение `ui.counter` или `ui.cnt`?

## Связанные разделы

- @docs/ui/system/counter-colors-sizes.md — цвета, размеры и стили.
- @docs/ui/system/counter-methods.md — обновление, анимация и удаление.
- @docs/ui/controls/buttons-counters.md — счетчик внутри кнопки.
