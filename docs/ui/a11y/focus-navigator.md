---
title: "Навигация фокуса FocusNavigator: поиск элементов"
description: "FocusNavigator из ui.a11y ищет первый, последний, следующий и предыдущий фокусируемый элемент в контейнере без перемещения фокуса."
ai_summary: "FocusNavigator.getFirst(), getLast(), getNext() и getPrevious() возвращают HTMLElement или null и не вызывают focus(). Методы не меняют tabindex контейнера и не отправляют событие возврата фокуса. Если подходящего элемента нет или фильтр accept отклонил все элементы, метод возвращает null. FocusNavigator подключают из ui.a11y."
tags: [bitrix, ui, a11y, focus, focus-navigator, javascript]
---

# Навигация фокуса FocusNavigator: поиск элементов

## Описание

`FocusNavigator` ищет элементы, которые могут получить фокус, и программно перемещает фокус внутри DOM-контейнера. Используйте его, когда нужно управлять фокусом в панели, форме, меню или виджете без включения ловушки фокуса.

Методы поиска возвращают подходящий `HTMLElement` или `null`, если элемент не найден. Они не вызывают `focus()` и не меняют активный элемент страницы. Методы поиска также не меняют `tabindex` контейнера и не вызывают событие возврата фокуса.

## Параметры

#|
|| **Метод** | **Что возвращает** ||
|| `getFirst(container, options?)` | Первый элемент внутри контейнера, доступный для фокуса ||
|| `getLast(container, options?)` | Последний элемент внутри контейнера, доступный для фокуса ||
|| `getNext(container, options?)` | Следующий элемент относительно текущего активного элемента или `options.from` ||
|| `getPrevious(container, options?)` | Предыдущий элемент относительно текущего активного элемента или `options.from` ||
|#

- `container` — DOM-контейнер, внутри которого выполняется поиск.
- `options` — необязательные параметры обхода `FocusNavigatorOptions`.

Если подходящего элемента нет или фильтр `accept` отклонил все элементы, метод возвращает `null`.

## Пример

```js
import { FocusNavigator } from 'ui.a11y';

const container = document.querySelector('#settings-panel');
if (!container)
{
    throw new Error('Settings panel was not found.');
}

const firstField = FocusNavigator.getFirst(container);
if (firstField)
{
    firstField.classList.add('panel-field--first');
}
```

## Антипаттерны

### ❌ Использование метода поиска для перемещения фокуса
```js
// ПЛОХО: фокус не переместится
FocusNavigator.getFirst(container);
```
**Почему плохо:** методы `get*` только возвращают элемент и не вызывают `focus()`. Код выглядит рабочим, но активный элемент страницы не меняется.
**Как надо:** вызывать `focusFirst()` или другой метод перемещения из @docs/ui/a11y/focus-navigator-move.md.

### ❌ Работа с результатом без проверки `null`
```js
// ПЛОХО: при пустом контейнере будет ошибка
FocusNavigator.getFirst(container).classList.add('active');
```
**Почему плохо:** в контейнере может не быть фокусируемых элементов, тогда метод вернет `null`.
**Как надо:** проверять результат перед обращением к свойствам элемента.

## Связанные разделы

- @docs/ui/a11y/focus-navigator-move.md — перемещение и возврат фокуса.
- @docs/ui/a11y/focus-navigator-options.md — параметры обхода и служебные методы.
- @docs/ui/a11y/focus-zone.md — клавиатурная навигация по клавишам.
