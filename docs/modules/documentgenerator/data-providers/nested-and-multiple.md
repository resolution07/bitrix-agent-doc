---
title: "Вложенные и множественные провайдеры"
description: "PROVIDER, HashDataProvider, ArrayDataProvider, OPTIONS и методы изменения элементов множественного провайдера."
ai_summary: "Для связи с одним объектом задайте PROVIDER и верните исходное значение в VALUE. HashDataProvider подходит для ассоциативного массива, ArrayDataProvider — для повторяемого набора. Элементы списка меняют через getItemByIndex, replaceItem, addItem и deleteItemByIndex."
tags: [bitrix, documentgenerator, arraydataprovider, hashdataprovider, nested, items]
---

# Вложенные и множественные провайдеры

## Описание

Для связи с одним объектом укажите класс в `PROVIDER`, а в `VALUE` верните
исходное значение, которое принимает его конструктор. Менеджер свяжет дочерний
провайдер с родительским.

Если `VALUE` вернул массив вариантов с ключами `VALUE`, `TITLE` и `SELECTED`,
менеджер выбирает элемент с признаком `SELECTED`. Если такого элемента нет,
используется первый элемент. Такой список подходит, когда связанный объект
выбирается настройкой поля или дополнительным значением документа.

`HashDataProvider` подходит для одного объекта, который уже представлен
ассоциативным массивом. Метод `setData()` оставляет только ключи из `getFields()`.
В отличие от `ArrayDataProvider`, этот класс не обходит набор однотипных объектов
и не создает повторяемый блок.

Для повторяемого набора используйте `ArrayDataProvider`. В `OPTIONS` задайте
класс и код одного элемента, а обработчик `VALUE` должен вернуть массив объектов
дочернего провайдера. Класс реализует `Iterator` и `Countable`, предоставляет
поле `NUMBER` с количеством элементов и `INDEX` с номером текущего элемента.

## Границы

- Покрывает: `PROVIDER`, `OPTIONS`, `ArrayDataProvider`, `HashDataProvider` и методы `getItemByIndex()`, `replaceItem()`, `addItem()`, `deleteItemByIndex()`.
- Не покрывает: описание полей и повторяемые блоки шаблона.
- Смежное — `@docs/modules/documentgenerator/data-providers/provider-tree.md`; `@docs/modules/documentgenerator/templates/repeat-blocks.md`.

## Как выбрать

- Один связанный объект — `PROVIDER` и исходное значение в `VALUE`.
- Один объект как ассоциативный массив — `HashDataProvider`.
- Повторяемый набор — `ArrayDataProvider` с `ITEM_PROVIDER`.

## Параметры

- `PROVIDER` — класс вложенного провайдера.
- `OPTIONS.ITEM_PROVIDER` — класс провайдера элемента списка.
- `OPTIONS.ITEM_NAME` — код элемента (`ITEM`).
- `OPTIONS.ITEM_TITLE` — название элемента.
- `getItemByIndex(int $index)` — элемент или `null`.
- `replaceItem(int $index, $item)` — замена, `OutOfRangeException` при отсутствии.
- `addItem($item)` — добавляет элемент и возвращает новое количество.
- `deleteItemByIndex(int $index)` — удаляет и перенумеровывает элементы.

## Пример

```php
'ITEMS' => [
    'TITLE' => 'Позиции заказа',
    'VALUE' => [$this, 'getItems'],
    'PROVIDER' => ArrayDataProvider::class,
    'OPTIONS' => [
        'ITEM_PROVIDER' => LineDataProvider::class,
        'ITEM_NAME' => 'ITEM',
        'ITEM_TITLE' => 'Позиция заказа',
    ],
],
```

```php
public function getItems(): array
{
    $items = [];
    foreach ($this->loadItemData() as $itemData)
    {
        $item = DataProviderManager::getInstance()->getDataProvider(
            LineDataProvider::class,
            $itemData,
            [],
            $this
        );

        if ($item !== null)
        {
            $items[] = $item;
        }
    }

    return $items;
}
```

## Антипаттерны

### ❌ Отдельный запрос для каждой строки списка
**Почему плохо:** число запросов растет вместе с длиной списка.
**Как надо:** получать данные элементов одним запросом и передавать подготовленные массивы дочерним провайдерам.

### ❌ Передача массива в провайдер, не наследующий `ArrayDataProvider` или `HashDataProvider`
**Почему плохо:** менеджер не создает дочерний провайдер и возвращает массив вместо объекта.
**Как надо:** выбрать один элемент или использовать подходящий класс.

## Чек-лист

- [ ] Для одного объекта задан `PROVIDER`, а значение возвращено в `VALUE`?
- [ ] Для повторяемого набора используется `ArrayDataProvider` с `ITEM_PROVIDER`?
- [ ] Для ассоциативного массива выбран `HashDataProvider`?
- [ ] Данные элементов получены одним запросом, а не в цикле по строке?
- [ ] Индекс при замене проверен, чтобы не получить `OutOfRangeException`?

## Связанные разделы

- @docs/modules/documentgenerator/data-providers/provider-tree.md — дерево провайдеров.
- @docs/modules/documentgenerator/templates/repeat-blocks.md — повторяемый блок.
- @docs/modules/documentgenerator/events/lifecycle-events.md — изменение списка перед обработкой.
- @docs/modules/documentgenerator/performance/data-optimization.md — ограничение списков.
