---
title: "Подмена фабрики CRM"
description: "Наследник Factory\\Deal и Factory\\Dynamic, регистрация через ServiceLocator, сохранение вызова родителя, атрибуты полей и отключение доработки."
ai_summary: "Чтобы правило действовало на все операции типа, расширяют фабрику и регистрируют сервис. Наследник вызывает parent::getUpdateOperation и дополняет операцию. Подмена не защищает от прямой записи через ORM."
tags: [bitrix, crm, events, factory, servicelocator]
---

# Подмена фабрики CRM

## Описание

Действие, добавленное к одной операции в своем скрипте, не появится автоматически в других операциях CRM. Если правило должно действовать при получении операции обновления сделки через контейнер, расширьте `Bitrix\Crm\Service\Factory\Deal`.

Метод наследника должен вызвать `parent::getUpdateOperation()` и дополнить полученную операцию. Так сохраняются штатные действия фабрики, включая события. Создание новой пустой операции вместо вызова родителя потребовало бы самостоятельно воспроизвести их состав.

Для сделок контейнер получает фабрику по ключу `crm.service.factory.deal` из сервис-локатора. Зарегистрируйте наследник до того, как код получит фабрику и создаст операции. Подмена влияет на код, который получает этот сервис. Она не заменит фабрику в уже сохраненных переменных и не изменит созданные ранее операции. Прямое создание `new Deal()` обходит сервис-локатор.

Для одного типа достаточно подменить его фабрику. Если требуется изменить сам выбор фабрик или несколько общих сервисов, рассмотрите наследник `Bitrix\Crm\Service\Container`: метод `getInstance()` получает его через ключ `crm.service.container`.

## Границы

- Покрывает: наследник `Factory\Deal` и `Factory\Dynamic`, регистрацию через `ServiceLocator`, ключи сервисов фабрик.
- Не покрывает: добавление действия к одной операции и общий выбор точки расширения.
- Смежное — `@docs/modules/crm/events/operation-actions.md`: действия операции; `@docs/framework/service-locator/overview.md`: сервис-локатор.

## Как выбрать

- Если правило нужно для одной операции — `addAction()` в своем коде.
- Если правило нужно для всех операций типа — наследник фабрики с вызовом родителя.
- Если нужно изменить выбор фабрик или несколько сервисов — наследник `Container`.

## Параметры

- `crm.service.factory.deal` — ключ фабрики сделок;
- `crm.service.factory.dynamic.<entityTypeId>` — ключ фабрики смарт-процесса;
- `ServiceLocator::getInstance()->addInstance($key, $instance)` — регистрация;
- `parent::getUpdateOperation($item, $context)` — сохранение штатных действий;
- `getFieldsSettings()` — описания системных полей динамического типа.

## Пример

Наследник добавляет действие нормализации к операциям обновления сделок.

```php
<?php

namespace Example\Crm;

use Bitrix\Crm\Item;
use Bitrix\Crm\Service\Context;
use Bitrix\Crm\Service\Factory\Deal;
use Bitrix\Crm\Service\Operation;

final class DealFactory extends Deal
{
    public function getUpdateOperation(Item $item, Context $context = null): Operation\Update
    {
        $operation = parent::getUpdateOperation($item, $context);
        $operation->addAction(
            Operation::ACTION_BEFORE_SAVE,
            new NormalizeDealTitle()
        );

        return $operation;
    }
}
```

Регистрация в `/local/php_interface/init.php` до первого получения фабрики:

```php
use Bitrix\Main\DI\ServiceLocator;
use Bitrix\Main\Loader;
use Example\Crm\DealFactory;

if (Loader::includeModule('crm'))
{
    require_once __DIR__ . '/lib/Crm/NormalizeDealTitle.php';
    require_once __DIR__ . '/lib/Crm/DealFactory.php';

    ServiceLocator::getInstance()->addInstance(
        'crm.service.factory.deal',
        new DealFactory()
    );
}
```

## Антипаттерны

### ❌ Создание новой операции вместо вызова родителя
**Почему плохо:** теряются штатные действия фабрики, включая события, проверки и очистку кеша.
**Как надо:** вызывать `parent::getUpdateOperation()` и дополнять результат.

### ❌ Регистрация наследника после получения фабрики
**Почему плохо:** контейнер уже вернул штатный объект, и новые операции не получат правило.
**Как надо:** регистрировать сервис в `init.php` до первого обращения.

### ❌ Замена всех динамических фабрик одной реализацией
**Почему плохо:** счета и специализированные типы используют своих наследников, поэтому их поведение сломается.
**Как надо:** подменять ключ конкретного `entityTypeId`.

### ❌ Расчет на подмену как на защиту от ORM
**Почему плохо:** прямая запись через ORM обходит фабрику и все ее действия.
**Как надо:** сохранять элементы через операцию и при необходимости добавлять проверку в действие.

## Чек-лист

- [ ] Наследник вызывает `parent::getUpdateOperation()` и дополняет результат?
- [ ] Сервис зарегистрирован до первого получения фабрики?
- [ ] Подменен ключ конкретного `entityTypeId`, а не все динамические фабрики?
- [ ] Учтено, что подмена не защищает от прямой записи через ORM?

## Связанные разделы

- @docs/modules/crm/events/operation-actions.md — действия операции.
- @docs/modules/crm/events/extension-points.md — выбор точки расширения.
- @docs/framework/service-locator/overview.md — сервис-локатор.
