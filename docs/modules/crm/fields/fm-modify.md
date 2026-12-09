---
title: "Изменение телефонов и email"
description: "Добавление, изменение и удаление значений FM без потери существующих: Collection::add, getById, removeById, проверка дублей и ограничения операции."
ai_summary: "Операция сохраняет FM как полный набор: значения вне коллекции удаляются. add() не добавляет точный дубль, getById() и removeById() меняют конкретное значение. Валидация охватывает весь набор."
tags: [bitrix, crm, fields, fm, email, phone]
---

# Изменение телефонов и email

## Описание

Операция сохраняет коллекцию `FM` как полный набор. Значения, которых нет в переданной коллекции, CRM удаляет. Добавляйте новое значение в коллекцию из `getFm()`, а не в новую пустую коллекцию.

Метод `Collection::add()` не добавляет значение, если в коллекции уже есть значение с тем же типом, видом и строкой. Сравнение точное: адреса `Info@example.com` и `info@example.com` метод считает разными, как и одинаковый email с разным видом. Приводите значения к одному виду в коде приложения перед сравнением.

Операция проверяет значения перед сохранением. Она возвращает ошибку для пустого значения, для значения длиннее 250 символов и для email в неверном формате. Проверка охватывает весь набор, включая сохраненные ранее значения: некорректный старый email тоже остановит изменение контакта.

Чтобы изменить сохраненное значение, найдите его по ID методом `Collection::getById()` и поменяйте нужные части. Метод `removeById()` удаляет значение из коллекции. В обоих случаях передайте измененную коллекцию в `setFm()` и запустите операцию изменения.

## Границы

- Покрывает: `Collection::add()`, `getById()`, `removeById()`, `setFm()`, проверку дублей и ограничения операции.
- Не покрывает: структуру коллекции и чтение значений, поиск дублей по индексу.
- Смежное — `@docs/modules/crm/fields/fm-collection.md`: структура поля `FM`; `@docs/modules/crm/items/update-fields.md`: сохранение изменений.

## Как выбрать

- Если нужно добавить значение — `add()` в коллекцию из `getFm()`.
- Если нужно изменить значение — `getById()` и смена нужных частей.
- Если нужно удалить значение — `removeById()`.

## Параметры

- `add(Value $value)` — добавление без точного дубля;
- `getById($valueId)` — объект `Value` или `null`;
- `removeById($valueId)` — удаление значения;
- `setFm($collection)` — передача полного набора в элемент;
- `getUpdateOperation($item, $context)->launch()` — сохранение.

## Пример

Добавьте рабочий email контакту `$contact`, если такого адреса у него еще нет.

```php
$newEmail = mb_strtolower(trim($inputEmail));
$fm = $contact->getFm();

$isEmailExists = false;
foreach ($fm->filterByType(\Bitrix\Crm\Multifield\Type\Email::ID) as $value)
{
    if (mb_strtolower(trim((string)$value->getValue())) === $newEmail)
    {
        $isEmailExists = true;
        break;
    }
}

if (!$isEmailExists)
{
    $fm->add(
        (new \Bitrix\Crm\Multifield\Value())
            ->setTypeId(\Bitrix\Crm\Multifield\Type\Email::ID)
            ->setValueType(\Bitrix\Crm\Multifield\Type\Email::VALUE_TYPE_WORK)
            ->setValue($newEmail)
    );
    $contact->setFm($fm);

    $context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
    $result = $contactFactory->getUpdateOperation($contact, $context)->launch();
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Изменение вида телефона и удаление email по ID:

```php
$fm = $contact->getFm();

$phone = $fm->getById($phoneValueId);
if ($phone === null || $phone->getTypeId() !== \Bitrix\Crm\Multifield\Type\Phone::ID)
{
    throw new \RuntimeException('Телефон не найден у контакта');
}
$phone->setValueType(\Bitrix\Crm\Multifield\Type\Phone::VALUE_TYPE_MOBILE);

$email = $fm->getById($emailValueId);
if ($email === null || $email->getTypeId() !== \Bitrix\Crm\Multifield\Type\Email::ID)
{
    throw new \RuntimeException('Email не найден у контакта');
}
$fm->removeById($emailValueId);
$contact->setFm($fm);
```

## Антипаттерны

### ❌ Добавление значения в новую пустую коллекцию
**Почему плохо:** операция считает переданную коллекцию полным набором и удалит все прежние телефоны и email.
**Как надо:** брать коллекцию из `getFm()` и дополнять ее.

### ❌ Параллельное изменение одного контакта без повторного чтения
**Почему плохо:** запись не блокирует контакт, поэтому результат последней записи заменит изменения другого процесса.
**Как надо:** перечитывать контакт непосредственно перед изменением и выполнять изменения последовательно.

## Чек-лист

- [ ] Коллекция взята из `getFm()`, а не создана пустой?
- [ ] Значения сравниваются в одном регистре и формате?
- [ ] Измененная коллекция передана в `setFm()` перед `launch()`?
- [ ] Учтено, что операция проверяет весь набор, включая старые значения?
- [ ] Контакт перечитан перед параллельным изменением?

## Связанные разделы

- @docs/modules/crm/fields/fm-collection.md — структура поля `FM`.
- @docs/modules/crm/fields/communication-duplicates.md — поиск дублей.
- @docs/modules/crm/items/update-fields.md — сохранение изменений.
