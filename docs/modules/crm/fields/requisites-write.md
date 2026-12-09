---
title: "Создание и изменение реквизитов"
description: "EntityRequisite::add и update, шаблоны реквизитов, банковские реквизиты, замена адреса целиком и удаление реквизита с дочерними записями."
ai_summary: "add($fields) создает реквизит и возвращает результат с ID. Шаблон по умолчанию дает getDefaultPresetId. Адрес записывается целиком, поэтому пропущенные поля очищаются. delete() удаляет адреса и банковские реквизиты без транзакции."
tags: [bitrix, crm, requisites, bankdetail, address, preset]
---

# Создание и изменение реквизитов

## Описание

Метод `EntityRequisite::add($fields)` создает реквизит и возвращает результат. После успеха метод `getId()` результата возвращает ID нового реквизита. Метод проверяет обязательные поля и длину значений, но не проверяет права.

Для шаблона используйте метод `EntityRequisite::getDefaultPresetId($entityTypeId)`. Он возвращает ID шаблона по умолчанию для компании или контакта либо `0`, если шаблон не найден. Состав полей шаблона получают в три шага: `EntityPreset::getById($presetId)` возвращает запись с ключом `SETTINGS`, `settingsGetFields($settings)` — описания полей, `extractFieldNames($fields)` — имена вида `RQ_COMPANY_NAME`.

Банковский реквизит создает `EntityBankDetail::add($fields)`. Владельца задают поля `ENTITY_TYPE_ID` со значением `CCrmOwnerType::Requisite` и `ENTITY_ID` с ID реквизита. Поле `COUNTRY_ID` определяет страну и набор полей; его возвращает `getCountryIdByRequisiteId($requisiteId)`.

Адрес реквизита меняет `EntityRequisite::update($id, $fields)`. В поле `EntityRequisite::ADDRESS` (`RQ_ADDR`) передайте массив, где ключ — тип адреса, а значение — поля адреса. CRM записывает адрес целиком из переданных полей: поля, которых нет в массиве, станут пустыми. Чтобы удалить адрес этого типа, передайте вместо полей `['DELETED' => 'Y']`.

Метод `delete($id)` удаляет реквизит вместе с адресами, банковскими реквизитами и связями. Дочерние записи удаляются до самой записи и без транзакции.

## Границы

- Покрывает: `EntityRequisite::add()` и `update()`, шаблоны реквизитов, `EntityBankDetail`, запись адреса и удаление реквизита.
- Не покрывает: чтение реквизитов и права, привязку реквизита к сделке.
- Смежное — `@docs/modules/crm/fields/requisites.md`: чтение и права; `@docs/modules/crm/integration/match-records.md`: внешний ключ для повтора.

## Как выбрать

- Если нужно изменить адрес — передать все поля адреса целиком.
- Если нужно удалить адрес — передать `['DELETED' => 'Y']`.
- Если нужно удалить реквизит со связями — `delete($id)`.

## Параметры

- `getDefaultPresetId($entityTypeId)` — ID шаблона или `0`;
- `add($fields)` / `update($id, $fields)` — запись реквизита;
- `EntityBankDetail::add($fields)` / `update($id, $fields)` — банковский реквизит;
- `EntityRequisite::ADDRESS` — ключ `RQ_ADDR` с массивом адресов;
- `delete($id)` — удаление реквизита со связанными записями.

## Пример

Создайте реквизит компании с ID `321` по шаблону по умолчанию.

```php
$companyId = 321;
$permissions = \Bitrix\Crm\Service\Container::getInstance()->getUserPermissions($userId);
if (
    !$permissions->entityType()->canAddItemsInCategory(\CCrmOwnerType::Company, 0)
    || !$permissions->item()->canUpdate(\CCrmOwnerType::Company, $companyId)
)
{
    throw new \RuntimeException('Нет права добавить реквизит компании');
}

$presetId = \Bitrix\Crm\EntityRequisite::getDefaultPresetId(\CCrmOwnerType::Company);
if ($presetId <= 0)
{
    throw new \RuntimeException('Шаблон реквизитов компании не найден');
}

$preset = \Bitrix\Crm\EntityPreset::getSingleInstance();
$presetRow = $preset->getById($presetId);
$presetSettings = is_array($presetRow['SETTINGS'] ?? null) ? $presetRow['SETTINGS'] : [];
$presetFieldNames = $preset->extractFieldNames($preset->settingsGetFields($presetSettings));

$fields = [
    'ENTITY_TYPE_ID' => \CCrmOwnerType::Company,
    'ENTITY_ID' => $companyId,
    'PRESET_ID' => $presetId,
    'NAME' => 'Основные реквизиты',
];
if (in_array(\Bitrix\Crm\EntityRequisite::COMPANY_NAME, $presetFieldNames, true))
{
    $fields[\Bitrix\Crm\EntityRequisite::COMPANY_NAME] = 'Название организации';
}

$result = \Bitrix\Crm\EntityRequisite::getSingleInstance()->add($fields);
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$requisiteId = (int)$result->getId();
```

## Антипаттерны

### ❌ Передача только измененного поля адреса
**Почему плохо:** CRM записывает адрес целиком, поэтому все поля, которых нет в массиве, станут пустыми.
**Как надо:** прочитать текущий адрес через `getListByOwner()`, заменить нужное значение и передать все поля.

### ❌ Повторный `add()` после ошибки
**Почему плохо:** повтор создаст второй реквизит или банковский реквизит.
**Как надо:** перед повтором найти запись по `XML_ID` и владельцу через `getList()`.

### ❌ Удаление реквизита ради удаления одного адреса
**Почему плохо:** `delete()` удаляет адреса, банковские реквизиты и связи, причем без транзакции.
**Как надо:** удалять конкретный адрес через `DELETED` или банковский реквизит через `EntityBankDetail::delete()`.

## Чек-лист

- [ ] Для нового реквизита задан `PRESET_ID`?
- [ ] Адрес передан целиком, а не только измененным полем?
- [ ] Для удаления адреса используется `DELETED`, а не `delete()` реквизита?
- [ ] Перед повтором `add()` запись ищется по `XML_ID` и владельцу?
- [ ] Права проверены до записи, хотя метод их не проверяет?

## Связанные разделы

- @docs/modules/crm/fields/requisites.md — чтение реквизитов и права.
- @docs/modules/crm/relations/client-requisite-link.md — привязка реквизита.
- @docs/modules/crm/integration/match-records.md — внешний ключ для повторяемого импорта.
