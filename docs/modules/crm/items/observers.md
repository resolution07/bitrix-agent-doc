---
title: "Наблюдатели элемента CRM"
description: "Чтение и изменение состава наблюдателей через getObservers и setObservers, проверка поддержки isObserversEnabled и сохранение через операцию."
ai_summary: "getObservers() возвращает массив ID пользователей, setObservers() задает полный состав. Чтобы добавить одного наблюдателя, читают текущий набор и дополняют его. Поддержка зависит от типа и настройки IS_OBSERVERS_ENABLED."
tags: [bitrix, crm, items, observers, users]
---

# Наблюдатели элемента CRM

## Описание

Метод `Item::getObservers()` возвращает массив ID пользователей, а `setObservers($observerIds)` задает полный состав наблюдателей. Пользователи, которых нет в переданном массиве, будут удалены из состава. Чтобы добавить одного наблюдателя, сначала прочитайте существующий набор и дополните его. Изменение нужно сохранить через операцию фабрики.

Проверьте поддержку наблюдателей методом `$factory->isObserversEnabled()`. У смарт-процесса она зависит от настройки `IS_OBSERVERS_ENABLED`. Загружайте элемент вместе с наблюдателями: в примере `getItem()` получает полный набор полей, чтобы сохранить существующие связи.

## Границы

- Покрывает: `isObserversEnabled()`, `getObservers()`, `setObservers()`, добавление, удаление и очистку состава наблюдателей.
- Не покрывает: изменение обычных полей элемента и настройки типа смарт-процесса.
- Смежное — `@docs/modules/crm/items/update-fields.md`: изменение полей; `@docs/modules/crm/smart-processes/type-settings.md`: `IS_OBSERVERS_ENABLED`.

## Параметры

- `isObserversEnabled()` — поддерживает ли тип наблюдателей;
- `getObservers()` — массив ID текущих наблюдателей;
- `setObservers($observerIds)` — полный новый состав;
- `setObservers([])` — очистка состава.

## Пример

Добавьте пользователя `$observerId` к наблюдателям элемента `$itemId` от имени пользователя `$userId`.

```php
use Bitrix\Crm\Service\Container;
use Bitrix\Crm\Service\Context;

if (!$factory->isObserversEnabled())
{
    throw new \RuntimeException('Наблюдатели недоступны для этого типа');
}

$item = $factory->getItem($itemId);
if ($item === null)
{
    throw new \RuntimeException('Элемент не найден');
}

$permissions = Container::getInstance()->getUserPermissions($userId);
if (!$permissions->item()->canUpdateItem($item))
{
    throw new \RuntimeException('Нет права изменить элемент');
}

$observerIds = array_map('intval', $item->getObservers());
$observerId = (int)$observerId;
if (!in_array($observerId, $observerIds, true))
{
    $observerIds[] = $observerId;
    $item->setObservers($observerIds);

    $context = (new Context())->setUserId($userId);
    $result = $factory->getUpdateOperation($item, $context)->launch();
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Чтобы удалить одного наблюдателя, исключите его ID из прочитанного массива через `array_values(array_diff($observerIds, [$observerId]))` и передайте результат в `setObservers()`. Чтобы очистить состав, вызовите `setObservers([])`. В обоих случаях сохраните элемент через `getUpdateOperation()` и проверьте результат `launch()`.

После сохранения перечитайте элемент и проверьте `getObservers()`. При добавлении новый ID должен присутствовать вместе с прежними, при удалении остальные ID должны сохраниться.

## Антипаттерны

### ❌ Передача в `setObservers()` только нового ID
**Почему плохо:** метод задает полный состав, поэтому все прежние наблюдатели будут удалены.
**Как надо:** прочитать `getObservers()`, дополнить массив и передать его целиком.

### ❌ Работа с наблюдателями без проверки типа
**Почему плохо:** у типа без поддержки наблюдателей поле отсутствует, и операция завершится ошибкой или проигнорирует значение.
**Как надо:** проверять `isObserversEnabled()` и для смарт-процесса — настройку `IS_OBSERVERS_ENABLED`.

## Чек-лист

- [ ] Поддержка наблюдателей проверена через `isObserversEnabled()`?
- [ ] Право изменить элемент проверено до сохранения?
- [ ] В `setObservers()` передан полный набор, а не только новый ID?
- [ ] Изменение сохранено через `getUpdateOperation()->launch()`?
- [ ] После сохранения состав перечитан и проверен?

## Связанные разделы

- @docs/modules/crm/items/update-fields.md — изменение полей.
- @docs/modules/crm/smart-processes/type-settings.md — настройки типа смарт-процесса.
- @docs/modules/crm/fields/item-fields.md — описания полей.
