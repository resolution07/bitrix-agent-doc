---
title: "Импорт контакта и сделки"
description: "importContact и importDeal: заполнение внешнего ключа, email в коллекции FM, ответственный, начальная стадия и привязка контакта без потери остальных."
ai_summary: "Контакт ищут по ключу, затем по email, и создают или обновляют через операцию. Email добавляют в коллекцию из getFm. Сделка получает ключ, ответственного и начальную стадию, а контакт привязывают через bindContacts."
tags: [bitrix, crm, integration, import, contact, deal]
---

# Импорт контакта и сделки

## Описание

Каждое изменение учетной системы код обрабатывает в одном порядке:

1. Найти контакт по внешнему ключу, а если его нет — проверить дубль по email.
2. Создать контакт или обновить поля, которыми владеет учетная система.
3. Найти сделку по ключу заказа, создать или обновить ее и привязать контакт.
4. Записать результат в отчет.

Повторный запуск того же изменения проходит те же шаги. Контакт и сделка находятся по ключам, поэтому новые элементы не появляются.

Функция `importContact()` заполняет ключ, имя, фамилию и email, а новому контакту назначает ответственного. Email она добавляет в коллекцию `FM`, которую вернул элемент: добавление в полученную коллекцию сохраняет остальные значения.

Новая сделка получает внешний ключ заказа, ответственного и начальную стадию, доступную пользователю обмена. У существующей сделки функция меняет только название и не трогает стадию — ей владеет CRM. Метод `bindContacts()` привязывает контакт и сохраняет остальные контакты сделки.

## Границы

- Покрывает: `importContact()`, поиск по ключу и email, `FM` через `getFm()`, `bindContacts()`, начальную стадию.
- Не покрывает: общий поиск записей по ключам, отчет и повтор порции.
- Смежное — `@docs/modules/crm/integration/match-records.md`: поиск по ключам; `@docs/modules/crm/relations/manage-contacts.md`: привязка контактов.

## Как выбрать

- Если контакт найден по внешнему ключу — обновить его операцией изменения.
- Если ключа нет, но найден единственный контакт по email — связать и заполнить ключ.
- Если ничего не найдено — создать контакт и назначить ответственного.

## Параметры

- `Item::FIELD_NAME_ORIGINATOR_ID`, `FIELD_NAME_ORIGIN_ID` — внешний ключ;
- `Item::FIELD_NAME_ASSIGNED` — ответственный;
- `getFm()` и `setFm()` — способы связи;
- `setStartStageIdPermittedForUser($deal, $context->getUserId())` — начальная стадия;
- `bindContacts()` — привязка контакта;
- `isNew()` — выбор операции добавления или изменения.

## Пример

Функция `importContact()` создает или обновляет контакт и возвращает его ID.

```php
function importContact(array $data, Context $context): int
{
    $factory = getFactory(CCrmOwnerType::Contact);
    $originId = (string)$data['id'];
    $email = mb_strtolower(trim((string)($data['email'] ?? '')));

    $contact = findByOrigin($factory, $originId);
    if ($contact === null && $email !== '')
    {
        $contactId = findFreeContactIdByEmail($factory, $email);
        $contact = $contactId === null ? null : $factory->getItem($contactId);
    }

    if ($contact === null)
    {
        $contact = $factory->createItem();
        $contact->set(Item::FIELD_NAME_ASSIGNED, getAssignedId());
    }

    $contact->set(Item::FIELD_NAME_ORIGINATOR_ID, ORIGINATOR);
    $contact->set(Item::FIELD_NAME_ORIGIN_ID, $originId);
    $contact->set(Item::FIELD_NAME_NAME, (string)$data['name']);
    $contact->set(Item::FIELD_NAME_LAST_NAME, (string)$data['lastName']);

    if ($email !== '')
    {
        $fm = $contact->getFm();
        $hasEmail = false;
        foreach ($fm->filterByType(Email::ID) as $value)
        {
            if (mb_strtolower(trim((string)$value->getValue())) === $email)
            {
                $hasEmail = true;
                break;
            }
        }

        if (!$hasEmail)
        {
            $fm->add(
                (new Value())
                    ->setTypeId(Email::ID)
                    ->setValueType(Email::VALUE_TYPE_WORK)
                    ->setValue($email)
            );
            $contact->setFm($fm);
        }
    }

    $operation = $contact->isNew()
        ? $factory->getAddOperation($contact, $context)
        : $factory->getUpdateOperation($contact, $context)
    ;
    $result = $operation->launch();
    if (!$result->isSuccess())
    {
        throw new \DomainException(implode('; ', $result->getErrorMessages()));
    }

    return $contact->getId();
}
```

Сделка импортируется аналогично: поиск по ключу, создание с ключом и стадией либо обновление названия, затем `bindContacts()` и `launch()`.

## Антипаттерны

### ❌ Перезапись стадии существующей сделки при импорте
**Почему плохо:** стадией владеет CRM, и импорт вернет собственное изменение как новое, создав цикл обмена.
**Как надо:** менять только название и другие поля учетной системы.

### ❌ Замена коллекции `FM` новой
**Почему плохо:** прежние телефоны и email будут удалены, хотя учетная система владеет только email.
**Как надо:** дополнять коллекцию из `getFm()`.

### ❌ Создание нового элемента при найденном ключе
**Почему плохо:** повторный импорт создаст дубль, и сверка покажет расхождение.
**Как надо:** обновлять найденный элемент операцией изменения.

## Чек-лист

- [ ] Контакт ищется сначала по внешнему ключу?
- [ ] Email добавляется в коллекцию из `getFm()`, а не в новую?
- [ ] Стадия существующей сделки не перезаписывается?
- [ ] Контакт привязан через `bindContacts()` без потери остальных?
- [ ] Повторный запуск находит созданные элементы по ключам?

## Связанные разделы

- @docs/modules/crm/integration/match-records.md — поиск по ключам.
- @docs/modules/crm/integration/import-report-retry.md — отчет и повтор.
- @docs/modules/crm/relations/manage-contacts.md — привязка контактов.
