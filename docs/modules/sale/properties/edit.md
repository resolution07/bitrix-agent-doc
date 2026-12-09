---
title: "Изменение и очистка свойства заказа"
description: "Замена значения, пустые значения по типам, очистка файлового свойства и смена типа плательщика как миграция данных."
ai_summary: "Значение меняют через PropertyValue::setValue() и сохраняют весь заказ. Пустое значение зависит от типа: '' для простых, [] для множественных, null для ADDRESS, N для Y/N. Файл очищают маркером DELETE. Тип плательщика меняют через setPersonTypeId() с переносом значений."
tags: [bitrix, sale, properties, edit, clear, persontype]
---

# Изменение и очистка свойства заказа

## Описание

Измените значение через объект `PropertyValue`, затем сохраните весь заказ. Метод `setField('VALUE', $value)` выполняет тот же сценарий через базовый API объекта.

Чтобы оставить свойство в коллекции, но очистить его, вызовите `setValue()` с пустым значением и сохраните заказ — не вызывайте `delete()`. Пустое значение зависит от типа настройки: для одиночного `STRING`, `NUMBER`, `DATE`, `LOCATION` или `ENUM` — пустая строка `''`; для типа с `MULTIPLE = Y`, кроме `FILE`, — пустой массив `[]`; для `ADDRESS` — `null`; для `Y/N` отдельного пустого состояния нет, используйте `N`; для `FILE` — текущее значение с маркером `DELETE`.

Если очищаете адрес или местоположение, повторно проверьте ограничения, стоимость доставки и налоги.

## Границы

- Покрывает: `PropertyValue::setValue()`, пустые значения по типам, очистку `FILE` маркером `DELETE` и смену типа плательщика.
- Не покрывает: чтение значений и отдельные правила файлов и `ADDRESS`.
- Смежное — `@docs/modules/sale/properties/read.md` и `@docs/modules/sale/properties/file-and-address.md`.

## Как выбрать

- Нужно очистить значение, оставив свойство в коллекции — `setValue()` с пустым значением.
- Нужно убрать значение из коллекции — `delete()`.

## Параметры

- `PropertyValue::setValue($value)` — изменить значение.
- `PropertyValue::getProperty()` — получить `TYPE`, `MULTIPLE`, `REQUIRED`.
- `PropertyValue::verify()` — проверить значение.
- `PropertyValue::delete()` — удалить значение из коллекции.
- `Order::setPersonTypeId($personTypeId)` — сменить тип плательщика.
- `['DELETE' => 'Y']` в файловой структуре — маркер удаления файла.

## Пример

Замена значения:

```php
$phoneProperty =
    $propertyCollection->getItemByOrderPropertyCode('PHONE');

if (!$phoneProperty)
{
    throw new \RuntimeException('Свойство телефона не найдено');
}

$setValueResult = $phoneProperty->setValue('+7 900 111-22-33');

if (!$setValueResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $setValueResult->getErrorMessages())
    );
}

$saveResult = $order->save();

if (!$saveResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $saveResult->getErrorMessages())
    );
}
```

Очистка необязательного свойства по типу:

```php
$type = (string)($property['TYPE'] ?? '');
$isMultiple = ($property['MULTIPLE'] ?? 'N') === 'Y';

if ($type === 'ADDRESS')
{
    $emptyValue = null;
}
elseif ($isMultiple)
{
    $emptyValue = [];
}
elseif ($type === 'Y/N')
{
    $emptyValue = 'N';
}
else
{
    $emptyValue = '';
}

$setValueResult = $propertyValue->setValue($emptyValue);
if (!$setValueResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $setValueResult->getErrorMessages())
    );
}
```

Очистка файлового свойства: передайте каждое прочитанное файловое значение с маркером `DELETE`.

```php
$filesToDelete = [];
foreach ($files as $file)
{
    if (!is_array($file) || (int)($file['ID'] ?? 0) <= 0)
    {
        continue;
    }

    $file['DELETE'] = 'Y';
    $filesToDelete[] = $file;
}

$emptyValue = $isMultiple ? $filesToDelete : $filesToDelete[0];

$setValueResult = $propertyValue->setValue($emptyValue);
```

Смена типа плательщика — отдельная миграция данных: сохраните нужные контактные и адресные значения из текущей коллекции, вызовите `setPersonTypeId()`, получите коллекцию нового типа, сопоставьте свойства по служебной роли или согласованному коду, перенесите совместимые значения, проверьте обязательные свойства, повторно проверьте ограничения платежных систем и доставки, пересчитайте заказ и сохраните его.

Удаление значения из коллекции:

```php
$deleteResult = $phoneProperty->delete();

if (!$deleteResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $deleteResult->getErrorMessages())
    );
}

$saveResult = $order->save();
```

## Антипаттерны

### ❌ Вызов `delete()` для очистки необязательного поля
**Почему плохо:** элемент исчезает из коллекции, а не получает пустое значение, и `OnSalePropertyValueDeleted` меняет сценарий обработки.
**Как надо:** `setValue()` с пустым значением нужного типа.

### ❌ Смена `PERSON_TYPE_ID` как обычного поля
**Почему плохо:** значения прежнего типа не переносятся автоматически, обязательные свойства нового типа остаются пустыми.
**Как надо:** `setPersonTypeId()` и явная миграция значений.

### ❌ Очистка `ADDRESS` пустой строкой
**Почему плохо:** обработчик адреса ожидает `null`, иначе получит некорректную структуру.
**Как надо:** передавать `null` для типа `ADDRESS`.

### ❌ Автоматическое повторение `save()` после расхождения
**Почему плохо:** повторное сохранение запускает события и может создать дубли уведомлений или резервов.
**Как надо:** обработать ошибку, перезагрузить заказ и сравнить сохраненное значение.

## Чек-лист

- [ ] Для очистки используется `setValue()` с пустым значением, а не `delete()`?
- [ ] Пустое значение соответствует типу (`''`, `[]`, `null`, `N`)?
- [ ] Файловое свойство очищается маркером `DELETE`?
- [ ] Смена типа плательщика выполнена через `setPersonTypeId()` с переносом значений?
- [ ] После изменения сохранен весь заказ через `Order::save()`?

## Связанные разделы

- @docs/modules/sale/properties/read.md — чтение значений.
- @docs/modules/sale/properties/events.md — события значения свойства.
- @docs/modules/sale/properties/file-and-address.md — файлы и `ADDRESS`.
