---
title: "Счетчик в PHP и обновление из JavaScript"
description: "PHP-класс Bitrix\\UI\\Counter\\Counter: параметры конструктора, рендер HTML, Counter.updateCounterNodeValue и initFromCounterNode для серверных счетчиков."
ai_summary: "Bitrix\\UI\\Counter\\Counter формирует HTML счетчика; параметры передаются именованными аргументами и доступны только для чтения. render() возвращает разметку, поэтому ui.counter нужно подключать отдельно. updateCounterNodeValue(node, value) меняет число серверного счетчика, initFromCounterNode(node) создает объект Counter по узлу."
tags: [bitrix, ui, counter, php, javascript]
---

# Счетчик в PHP и обновление из JavaScript

## Описание

PHP-класс `Bitrix\UI\Counter\Counter` формирует HTML счетчика на сервере. Параметры передайте в конструктор именованными аргументами. После создания они не меняются: все свойства класса объявлены как `readonly`. Метод `render()` возвращает готовую HTML-строку.

Значения для параметров дают перечисления `CounterColor`, `CounterSize` и `CounterStyle` из пространства имен `Bitrix\UI\Counter`. Наборы значений совпадают с JavaScript.

## Границы

- Покрывает: `Bitrix\UI\Counter\Counter` — параметры конструктора, `render()`, `updateCounterNodeValue()`, `initFromCounterNode()`.
- Не покрывает: JavaScript-класс `Counter`, его методы и Vue-компонент счетчика.
- Смежное — `@docs/ui/system/counter.md`; Vue-компонент — `@docs/ui/system/counter-vue.md`.

## Как выбрать

- Если счетчик выводится вместе с HTML на сервере — `Bitrix\UI\Counter\Counter`.
- Если счетчик создается или меняется в браузере — класс `Counter` из `ui.cnt`.
- Если нужны `animate` или готовый узел — только JavaScript-класс.

## Параметры

| Параметр | Тип | Описание |
| --- | --- | --- |
| `useAirDesign` | `bool` | Включает Air Design. По умолчанию `false` |
| `style` | `CounterStyle` | Стиль Air Design. По умолчанию `CounterStyle::FILLED_ALERT` |
| `value` | `int` | Число счетчика. Отрицательное выводится как есть |
| `maxValue` | `int` | Предельное число, дальше показывается `maxValue+`. По умолчанию `99` |
| `color` | `CounterColor` | Цвет. По умолчанию `CounterColor::PRIMARY` |
| `secondaryColor` | `CounterColor` | Цвет второй подложки, только с `isDouble: true` |
| `border` | `bool` | Светлая рамка вокруг счетчика |
| `size` | `CounterSize` | Размер. По умолчанию `CounterSize::MEDIUM` |
| `isDouble` | `bool` | Вторая подложка за основным счетчиком |
| `usePercentSymbol` | `bool` | Знак процента и снятие ограничения по `maxValue` |
| `id` | `string` | Атрибут `id` узла счетчика |
| `hideIfZero` | `bool` | Скрывает счетчик при нуле, только с `useAirDesign: true` |

В PHP нет параметров `animate` и `node`: анимацию и размещение в готовом узле поддерживает только JavaScript-класс.

## Пример

```php
use Bitrix\UI\Counter\Counter;
use Bitrix\UI\Counter\CounterSize;
use Bitrix\UI\Counter\CounterStyle;

\Bitrix\Main\UI\Extension::load('ui.counter');

$counter = new Counter(
    useAirDesign: true,
    style: CounterStyle::FILLED_ALERT,
    value: 7,
    size: CounterSize::SMALL,
    id: 'documents-counter',
    hideIfZero: true,
);

echo $counter->render();
```

Статический метод `Counter.updateCounterNodeValue()` меняет число у счетчика, который пришел с сервера. Он принимает узел и новое число, собирает объект `Counter` по классам узла и перерисовывает содержимое.

```js
import { Counter } from 'ui.cnt';

Counter.updateCounterNodeValue(document.getElementById('documents-counter'), 3);
```

`Counter.initFromCounterNode()` создает объект `Counter` по готовому узлу и возвращает его. Если у узла нет класса `ui-counter`, метод возвращает `null`.

## Антипаттерны

### ❌ Рендер без подключения ui.counter
```php
// ПЛОХО
$counter = new Counter(value: 7);
echo $counter->render();
```
**Почему плохо:** `render()` возвращает только разметку; без расширения браузер не получит стили, и счетчик отобразится как обычный текст.
**Как надо:** вызывать `\Bitrix\Main\UI\Extension::load('ui.counter');` до рендера.

### ❌ Ожидание сохранения всех параметров в узле
```js
// ПЛОХО: рассчитывать, что maxValue, рамка и isDouble восстановятся
Counter.updateCounterNodeValue(node, 3);
```
**Почему плохо:** методы читают из узла только оформление Air Design, стиль, цвет, размер, число и скрытие при нуле. Предельное число, знак процента, рамка и вторая подложка возвращаются к значениям по умолчанию.
**Как надо:** заново задавать эти параметры в JavaScript, если они нужны.

## Чек-лист

- [ ] Загружено ли расширение `ui.counter` до вывода `render()`?
- [ ] Передаются ли параметры именованными аргументами?
- [ ] Учтено ли, что `updateCounterNodeValue()` восстанавливает не все параметры?
- [ ] Не изменяются ли свойства счетчика после создания, хотя они `readonly`?
- [ ] Задаются ли `maxValue`, `border` и `isDouble` повторно в JavaScript, если они нужны?

## Связанные разделы

- @docs/ui/system/counter.md — создание счетчика в JavaScript.
- @docs/ui/system/counter-methods.md — методы изменения счетчика.
- @docs/ui/system/counter-vue.md — Vue-компонент счетчика.
