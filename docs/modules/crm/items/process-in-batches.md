---
title: "Порционная обработка элементов CRM"
description: "Массовое изменение через фабрику: устойчивый порядок по ID, верхняя граница, журнал задания, повтор неуспешных элементов и возобновление."
ai_summary: "Для большого списка задают порядок по ID и размер порции. Журнал хранит фильтр, верхний ID, последний обработанный ID и ошибки. Проверки, события и автоматизацию не отключают ради скорости."
tags: [bitrix, crm, items, batches, performance]
---

# Порционная обработка элементов CRM

## Описание

Для большого списка задайте устойчивый порядок по ID и ограничьте размер выборки. Журнал задания позволит продолжить работу после сбоя с сохраненной позиции. Не отключайте проверки, события и автоматизацию ради скорости: операция выполняет связанные действия, которые могут быть обязательны для CRM.

Журнал задания должен содержать тип элемента и фильтр, верхний ID `$upperId`, последний обработанный ID `$lastId`, а также неуспешные ID и ошибки. Верхняя граница не включает записи, созданные после начала запуска. При первом запуске `$lastId` равен нулю, при продолжении возьмите `$lastId` и `$upperId` из журнала.

## Параметры

- `$lastId` — последний обработанный ID;
- `$upperId` — верхняя граница выборки;
- `$limit` — размер порции;
- `$failed` — неуспешные ID с сообщениями ошибок;
- `$context` — контекст пользователя для операций записи.

Пример обрабатывает данные в памяти одного запуска и сам не возобновляет задание после сбоя. Чтобы добавить возобновление, сохраняйте результат элемента и новую контрольную точку в постоянном журнале одной транзакцией до перехода к следующему ID.

## Пример

Удалите пробелы по краям названий сделок порциями по 100 элементов от имени пользователя `$userId`.

```php
$factory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Deal);
if ($factory === null)
{
    throw new \RuntimeException('Фабрика сделок недоступна');
}

$lastId = 0; // При продолжении возьмите ID из журнала
$upperId = null; // При продолжении возьмите границу из журнала
$limit = 100;
$succeededIds = [];
$failed = [];
$context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);

if ($upperId === null)
{
    $latest = $factory->getItemsFilteredByPermissions([
        'select' => [\Bitrix\Crm\Item::FIELD_NAME_ID],
        'order' => ['ID' => 'DESC'],
        'limit' => 1,
    ], $userId);
    $upperId = $latest === [] ? 0 : $latest[0]->getId();
}

do
{
    $deals = $factory->getItemsFilteredByPermissions([
        'filter' => ['>ID' => $lastId, '<=ID' => $upperId],
        'order' => ['ID' => 'ASC'],
        'limit' => $limit,
    ], $userId);

    foreach ($deals as $deal)
    {
        $title = (string)$deal->get(\Bitrix\Crm\Item::FIELD_NAME_TITLE);
        $normalizedTitle = trim($title);

        if ($normalizedTitle !== $title && $normalizedTitle !== '')
        {
            $deal->set(\Bitrix\Crm\Item::FIELD_NAME_TITLE, $normalizedTitle);
            $result = $factory->getUpdateOperation($deal, $context)->launch();
            if (!$result->isSuccess())
            {
                $failed[$deal->getId()] = $result->getErrorMessages();
            }
            else
            {
                $succeededIds[] = $deal->getId();
            }
        }

        $nextLastId = $deal->getId();
        // Для возобновления атомарно сохраните результат элемента и $nextLastId в журнале
        $lastId = $nextLastId;
    }
}
while (count($deals) === $limit);
```

## Антипаттерны

### ❌ Обход без верхней границы ID
**Почему плохо:** новые записи, созданные во время задания, попадают в выборку, и обход может не завершиться.
**Как надо:** фиксировать `$upperId` при старте и использовать условие `<=ID`.

### ❌ Продолжение после сбоя без проверки фактического состояния
**Почему плохо:** элемент мог сохраниться до ошибки связанного действия, и повтор создаст дубль или лишнее действие.
**Как надо:** перечитывать проблемные элементы и сохранять результаты в постоянном журнале.

## Связанные разделы

- @docs/modules/crm/performance/bulk-update.md — стоимость массовых изменений.
- @docs/modules/crm/items/read-with-permissions.md — выборка с учетом прав.
- @docs/modules/crm/integration/import-report-retry.md — повтор порции обмена.
