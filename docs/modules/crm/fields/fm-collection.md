---
title: "Способы связи: чтение коллекции FM"
description: "Структура поля FM, объект Multifield\\Value, типы PHONE, EMAIL, WEB, IM, LINK, виды значений и чтение способов связи контакта."
ai_summary: "Телефоны, email, сайты и мессенджеры хранятся в поле FM как коллекция Value. getFm() возвращает копию, filterByType() — значения одного типа. Значение состоит из ID, типа, вида и строки."
tags: [bitrix, crm, fields, fm, multifield, contacts]
---

# Способы связи: чтение коллекции FM

## Описание

Телефоны, email, сайты и мессенджеры контакта, компании и лида хранятся в поле `FM`. Поле содержит коллекцию `Bitrix\Crm\Multifield\Collection` из объектов `Bitrix\Crm\Multifield\Value`. Сначала прочитайте текущий набор, затем измените его и передайте целиком.

Метод `Item::getFm()` возвращает копию коллекции. Изменения в ней не попадают в элемент, пока вы не передадите коллекцию в `setFm()`. Метод `filterByType($typeId)` возвращает новую коллекцию со значениями одного типа.

## Границы

- Покрывает: структуру поля `FM`, `Multifield\Collection`, объект `Value`, типы `PHONE`, `EMAIL`, `WEB`, `IM`, `LINK`, `filterByType()`.
- Не покрывает: добавление, изменение и удаление значений, поиск дублей по индексу.
- Смежное — `@docs/modules/crm/fields/fm-modify.md`: изменение значений; `@docs/modules/crm/architecture/type-fields.md`: поле `FM` у готовых типов.

## Параметры

Значение `Value` состоит из нескольких частей:

- `getId()` — ID сохраненного значения; у нового значения ID равен `null`;
- `getTypeId()` — тип способа связи: `PHONE`, `EMAIL`, `WEB`, `IM` или `LINK`; константы находятся в классах `Bitrix\Crm\Multifield\Type\Phone`, `Email`, `Web`, `Im` и `Link`, например `Email::ID`;
- `getValueType()` — вид значения; для телефона доступны `WORK`, `MOBILE`, `FAX`, `HOME`, `PAGER`, `MAILING` и `OTHER`, для email — `WORK`, `HOME`, `MAILING` и `OTHER`;
- `getValue()` — сам телефон, адрес email или другое значение.

Новое значение задают методами `setTypeId()`, `setValueType()` и `setValue()`. Каждый метод возвращает тот же объект `Value`, поэтому вызовы можно объединить в цепочку.

## Пример

Получите email контакта с ID `456`, доступного пользователю `$userId`, и соберите их в массив `$emails`.

```php
$contactId = 456;
$contactFactory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Contact);
if ($contactFactory === null)
{
    throw new \RuntimeException('Фабрика контактов недоступна');
}

$contacts = $contactFactory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => $contactId],
], $userId);
$contact = $contacts[0] ?? null;
if ($contact === null)
{
    throw new \RuntimeException('Контакт не найден или недоступен');
}

$emails = [];
foreach ($contact->getFm()->filterByType(\Bitrix\Crm\Multifield\Type\Email::ID) as $value)
{
    $emails[] = [
        'id' => $value->getId(),
        'valueType' => $value->getValueType(),
        'value' => $value->getValue(),
    ];
}
```

Каждая строка `$emails` содержит ID значения, его вид и адрес. ID понадобится, чтобы изменить или удалить конкретное значение.

## Антипаттерны

### ❌ Изменение коллекции без `setFm()`
**Почему плохо:** `getFm()` возвращает копию, поэтому изменения в ней не попадут в элемент и не сохранятся операцией.
**Как надо:** передать измененную коллекцию в `setFm()` перед запуском операции.

### ❌ Работа с `FM` как с массивом строк
**Почему плохо:** теряются тип и вид значения, а операция отклоняет массив вместо коллекции.
**Как надо:** перебирать объекты `Value` и передавать коллекцию целиком.

## Чек-лист

- [ ] Способы связи читаются как объекты `Value`, а не как массив строк?
- [ ] Для отбора одного типа используется `filterByType()`?
- [ ] Измененная коллекция передана в `setFm()`?
- [ ] Учтено, что `getFm()` возвращает копию?

## Связанные разделы

- @docs/modules/crm/fields/fm-modify.md — добавление, изменение и удаление значений.
- @docs/modules/crm/fields/communication-duplicates.md — поиск дублей по телефону и email.
- @docs/modules/crm/architecture/type-fields.md — поле `FM` у готовых типов.
