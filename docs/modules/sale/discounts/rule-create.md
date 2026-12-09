---
title: "Создание правила: CONDITIONS и ACTIONS"
description: "Структура деревьев условий и действий, идентификаторы CLASS_ID, параметры logic, All, True и правила заполнения Value."
ai_summary: "CSaleDiscount::Add() принимает исходные CONDITIONS и ACTIONS, а сам формирует CONDITIONS_LIST и ACTIONS_LIST и привязку к группам. Узел задают CLASS_ID, DATA и CHILDREN. Прямой DiscountTable::add() не выполняет эту подготовку."
tags: [bitrix, sale, discounts, conditions, actions, csalediscount]
---

# Создание правила: CONDITIONS и ACTIONS

## Описание

Создавайте правила через метод классического API `CSaleDiscount::Add()`. В метод передают массив с настройками правила: сайт, активность, группы пользователей, условия, действия, купоны и порядок применения.

В `CSaleDiscount::Add()` передайте исходные структуры условий и действий: `CONDITIONS` и `ACTIONS`. При сохранении метод проверяет параметры, привязывает правило к группам пользователей и формирует подготовленные структуры `CONDITIONS_LIST` и `ACTIONS_LIST` для расчета.

Поля `CONDITIONS` и `ACTIONS` состоят из вложенных узлов. Каждый узел указывает контроллер через `CLASS_ID`, передает ему параметры через `DATA` и может содержать дочерние узлы в `CHILDREN`.

## Границы

- Покрывает: `CSaleDiscount::Add()`, деревья `CONDITIONS` и `ACTIONS`, узлы `CLASS_ID`, `DATA`, `CHILDREN`, параметры `logic`, `All`, `True`, `Value`.
- Не покрывает: порядок применения правил и готовые примеры.
- Смежное — `@docs/modules/sale/discounts/rule-examples.md`: примеры скидок на товар, раздел и доставку; `@docs/modules/sale/discounts/rule-structure.md`: порядок применения правил.

## Как выбрать

- Если условие по сумме — `CondBsktAmtGroup`; по товарам — `CondIBElement`; по доставке — `CondSaleDelivery`.
- Если нужен другой тип узла — соберите похожее правило в админке и прочитайте через `CSaleDiscount::GetByID()`.

## Параметры

Наиболее часто встречающиеся `CLASS_ID`:

| CLASS_ID | Где используется | Назначение |
| --- | --- | --- |
| `CondGroup` | `CONDITIONS`, `ACTIONS` | Корневая группа дерева |
| `CondBsktAmtGroup` | `CONDITIONS` | Условие по сумме корзины или заказа |
| `CondBsktProductGroup` | `CONDITIONS` | Группа условий по позициям корзины |
| `CondIBElement` | `CONDITIONS`, ограничения в `ACTIONS` | Условие по товарам |
| `CondIBSection` | `CONDITIONS`, ограничения в `ACTIONS` | Условие по разделам инфоблока |
| `CondSaleDelivery` | `CONDITIONS` | Условие по службе или профилю доставки |
| `ActSaleBsktGrp` | `ACTIONS` | Скидка, наценка или остановка скидок для позиций |
| `ActSaleSubGrp` | Внутри `ActSaleBsktGrp` | Ограничение действия подходящими товарами или разделами |
| `ActSaleDelivery` | `ACTIONS` | Скидка или наценка на доставку |

Параметры дерева:

- `logic` — оператор сравнения: `Equal`, `Not`, `Great`, `Less`, `EqGr`, `EqLs`, `Contain`, `NotCont`. Конкретный `CLASS_ID` разрешает только свои значения: `CondBsktAmtGroup` — до `EqLs`, `CondIBElement`, `CondIBSection` и `CondSaleDelivery` — только `Equal` и `Not`.
- `All` — объединение вложенных условий: `AND` или `OR`.
- `True` — проверка или инверсия результата группы: `True` или `False`.
- `Found` — поиск подходящих позиций: `Found` или `NoFound`.
- `Type` — тип действия: для `ActSaleBsktGrp` — `Discount`, `Extra`, `Closeout`; для `ActSaleDelivery` — `Discount`, `DiscountZero`, `Extra`.
- `Unit` — единица значения: для `ActSaleBsktGrp` — `Perc`, `CurEach`, `CurAll`; для `ActSaleDelivery` — `Perc`, `Cur`.
- `Value` / `value` — число или идентификатор. Регистр важен: `Value` в `CondBsktAmtGroup`, `ActSaleBsktGrp`, `ActSaleDelivery`; `value` в `CondIBElement`, `CondIBSection`, `CondSaleDelivery`.
- `Max` — максимальная скидка в `ActSaleBsktGrp`: `0` — без ограничения.

## Пример

Добавление скидки 10% при сумме заказа от `3000`:

```php
$discountId = \CSaleDiscount::Add([
    'LID' => $siteId,
    'NAME' => 'Скидка 10% от суммы заказа',
    'ACTIVE' => 'Y',
    'SORT' => 100,
    'PRIORITY' => 1,
    'LAST_DISCOUNT' => 'N',
    'LAST_LEVEL_DISCOUNT' => 'N',
    'CURRENCY' => \Bitrix\Sale\Internals\SiteCurrencyTable::getSiteCurrency($siteId),
    'USER_GROUPS' => $userGroupIds,
    'USE_COUPONS' => 'N',
    'CONDITIONS' => [
        'CLASS_ID' => 'CondGroup',
        'DATA' => [
            'All' => 'AND',
            'True' => 'True',
        ],
        'CHILDREN' => [
            [
                'CLASS_ID' => 'CondBsktAmtGroup',
                'DATA' => [
                    'logic' => 'EqGr',
                    'Value' => 3000,
                    'All' => 'AND',
                ],
                'CHILDREN' => [],
            ],
        ],
    ],
    'ACTIONS' => [
        'CLASS_ID' => 'CondGroup',
        'DATA' => [
            'All' => 'AND',
        ],
        'CHILDREN' => [
            [
                'CLASS_ID' => 'ActSaleBsktGrp',
                'DATA' => [
                    'Type' => 'Discount',
                    'Value' => 10,
                    'Unit' => 'Perc',
                    'Max' => 0,
                    'All' => 'AND',
                    'True' => 'True',
                ],
                'CHILDREN' => [],
            ],
        ],
    ],
]);

if ((int)$discountId <= 0)
{
    global $APPLICATION;

    $exception = $APPLICATION->GetException();
    $message = $exception ? $exception->GetString() : 'Не удалось создать правило';

    throw new \RuntimeException($message);
}
```

Если нужен другой тип условия или действия, создайте похожее правило в административном разделе, прочитайте его через `CSaleDiscount::GetByID()` и используйте структуру как основу: так вы получите актуальные `CLASS_ID`, параметры `DATA` и вложенность `CHILDREN` для установленной версии продукта.

## Антипаттерны

### ❌ Создание правила через `DiscountTable::add()`
**Почему плохо:** прямой ORM-вызов не выполняет всю подготовку правила и не создает привязки к группам пользователей.
**Как надо:** использовать `CSaleDiscount::Add()`.

### ❌ Передача `CONDITIONS_LIST` и `ACTIONS_LIST` в `CSaleDiscount::Add()`
**Почему плохо:** метод ожидает исходные `CONDITIONS` и `ACTIONS`, подготовленные структуры формирует сам.
**Как надо:** передавать деревья `CONDITIONS` и `ACTIONS`.

### ❌ Смешение регистра `Value` и `value`
**Почему плохо:** контроллеры читают разные ключи, и условие молча не сработает или получит пустое значение.
**Как надо:** использовать `value` в `CondIBElement`, `CondIBSection`, `CondSaleDelivery` и `Value` в остальных случаях.

### ❌ Ограничение условия без ограничения действия
**Почему плохо:** действие может примениться шире, чем условие правила, и скидка затронет неподходящие позиции.
**Как надо:** добавлять в `ActSaleBsktGrp` вложенные `ActSaleSubGrp` с теми же товарами и разделами.

## Чек-лист

- [ ] Правило создается через `CSaleDiscount::Add()`, а не `DiscountTable::add()`?
- [ ] Переданы исходные `CONDITIONS` и `ACTIONS`, а не подготовленные списки?
- [ ] Регистр `Value` и `value` соответствует `CLASS_ID`?
- [ ] Ограничение условия продублировано в действии через `ActSaleSubGrp`?
- [ ] Идентификатор проверяется через `(int)$discountId <= 0` и `GetException()`?

## Связанные разделы

- @docs/modules/sale/discounts/rule-examples.md — примеры скидок на товар, раздел и доставку.
- @docs/modules/sale/discounts/rule-structure.md — порядок применения правил.
- @docs/modules/sale/discounts/result-and-troubleshooting.md — диагностика неприменения.
