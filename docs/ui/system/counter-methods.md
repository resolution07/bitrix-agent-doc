---
title: "Методы счетчика: update, hide и destroy"
description: "Методы Counter из ui.cnt: update, setValue, getRealValue, setMaxValue, setColor, setStyle, анимация смены числа, hide/show и destroy."
ai_summary: "update(value) меняет число и перерисовывает счетчик, setValue() пишет значение в data-value без смены текста, getValue() возвращает показанное 99+, getRealValue() — исходное число. animate включает анимацию с задержкой 250 мс, но не работает с Air Design. hide() и show() меняют видимость, destroy() удаляет узел."
tags: [bitrix, ui, counter, methods, javascript, animation]
---

# Методы счетчика: update, hide и destroy

## Описание

Методы класса `Counter` меняют число и оформление уже созданного счетчика. Вызывайте их после того, как счетчик размещен на странице. Сеттеры работают с существующим узлом, создавать счетчик заново не нужно.

## Границы

- Покрывает: методы `Counter` — `update`, `setValue`, `getValue`, `getRealValue`, `setMaxValue`, `setColor`, `setStyle`, `hide`, `show`, `destroy` и анимацию смены числа.
- Не покрывает: параметры конструктора, наборы `CounterColor` и `CounterStyle`, серверный счетчик.
- Смежное — `@docs/ui/system/counter.md`; серверный счетчик — `@docs/ui/system/counter-php.md`.

## Как выбрать

- Если нужно изменить число и перерисовать счетчик — `update()`.
- Если нужно только записать значение без перерисовки — `setValue()`.
- Если нужно показанное `99+` — `getValue()`, исходное число — `getRealValue()`.
- Если нужно временно убрать счетчик, сохранив узел — `hide()`, удалить — `destroy()`.

## Параметры

| Метод | Описание |
| --- | --- |
| `update(value)` | Меняет число и перерисовывает счетчик |
| `setValue(value)` | Записывает число в объект и в атрибут `data-value`. Текст на странице остается прежним |
| `getValue()` | Возвращает показанное значение: число или строку вида `99+` при превышении `maxValue` |
| `getRealValue()` | Возвращает исходное число без ограничения по `maxValue` |
| `setMaxValue(value)` | Меняет предельное число. Отрицательное значение приводит к нулю |
| `getMaxValue()` | Возвращает предельное число |
| `setColor(color)` | Меняет цвет счетчика |
| `setSize(size)` | Меняет размер |
| `setStyle(style)` | Меняет стиль. Применяется только при включенном Air Design |
| `setAirDesign(flag)` | Включает или выключает Air Design |
| `setBorder(border)` | Добавляет или убирает рамку. Принимает только логическое значение |
| `isBorder()` | Сообщает, включена ли рамка |
| `setAnimate(animate)` | Включает или выключает анимацию смены числа |
| `getId()` | Возвращает идентификатор счетчика |
| `getContainer()` | Возвращает DOM-узел и создает его при первом вызове |

Анимация: при `animate: true` класс подбирает анимацию по направлению изменения. Если число уже достигло `maxValue`, оно меняется без анимации. `update()` возвращает управление сразу, число в узле меняется через 250 мс, класс анимации снимается через 500 мс.

`hide()` скрывает счетчик анимацией исчезновения, `show()` возвращает анимацией появления. Оба метода меняют только видимость: узел остается на странице, число сохраняется. `destroy()` удаляет узел и очищает свойства объекта.

## Пример

```js
counter.update(counter.getRealValue() + 1);
```

```js
import { Counter, CounterColor } from 'ui.cnt';

const counter = new Counter({
    value: 1,
    color: CounterColor.DANGER,
    animate: true,
});

counter.renderTo(document.getElementById('counter-container'));
counter.update(3);
```

```js
counter.hide();

// после ответа сервера
counter.update(12);
counter.show();
```

## Антипаттерны

### ❌ Чтение текста сразу после update() с анимацией
```js
// ПЛОХО
counter.update(5);
console.log(counter.getContainer().textContent); // еще старое число
```
**Почему плохо:** при включенной анимации число в узле меняется через 250 мс после вызова, поэтому сразу после `update()` в разметке прежнее значение.
**Как надо:** читать значение через `getValue()`/`getRealValue()` или дождаться завершения анимации.

### ❌ animate вместе с Air Design
```js
// ПЛОХО
const counter = new Counter({ useAirDesign: true, animate: true });
counter.update(5); // счетчик не изменится
```
**Почему плохо:** анимация не работает вместе с Air Design — `update()` не изменит счетчик.
**Как надо:** для Air Design оставлять `animate` выключенным.

### ❌ Использование счетчика после destroy()
```js
// ПЛОХО
counter.destroy();
counter.update(3);
```
**Почему плохо:** `destroy()` удаляет узел и очищает свойства объекта, после вызова объект непригоден.
**Как надо:** создавать новый экземпляр `Counter`.

## Чек-лист

- [ ] Читается ли число через `getValue()` или `getRealValue()`, а не из `textContent` сразу после `update()`?
- [ ] Выключена ли анимация при включенном Air Design?
- [ ] Создается ли новый экземпляр `Counter` после `destroy()`?
- [ ] Учтена ли задержка 250 мс при проверках сразу после `update()` с анимацией?
- [ ] Используются ли `hide()` и `show()` там, где нужно сохранить узел и число?

## Связанные разделы

- @docs/ui/system/counter.md — создание и параметры счетчика.
- @docs/ui/system/counter-colors-sizes.md — цвета, размеры и стили.
- @docs/ui/system/counter-php.md — обновление серверного счетчика.
