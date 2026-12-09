---
title: "HTML-шаблон печатной формы и меню печати"
description: "Вывод данных заказа в HTML с экранированием, подключение формы в меню «Печать заказа» и проверка результата после развертывания."
ai_summary: "В шаблоне административной печати доступен $order. Экранируйте значения через htmlspecialchars с ENT_QUOTES и UTF-8, форматируйте деньги отдельно. Форму подключают файлом /bitrix/admin/reports/<name>.php с тегом title и require логики из /local."
tags: [bitrix, sale, documents, print, template, escaping]
---

# HTML-шаблон печатной формы и меню печати

## Описание

Шаблон отвечает только за представление. Он не загружает связанные объекты заново, не выполняет запросы к внешним сервисам и не сохраняет заказ. Экранируйте названия товаров, свойства и другие текстовые значения непосредственно при выводе.

В PHP-шаблоне административной печати доступен объект `$order`. До подключения шаблона подключите файл с функцией `buildOrderPrintData()`, которая преобразует объект заказа в согласованный массив.

Метод `getViewHtml()` может вернуть HTML, поэтому не выводите его без проверки и выбранной политики экранирования.

## Границы

- Покрывает: HTML-вывод данных, экранирование `htmlspecialchars`, форматирование денег, файл формы `/bitrix/admin/reports/`, тег `<title>`.
- Не покрывает: сбор данных заказа и назначение печатной формы.
- Смежное — `@docs/modules/sale/documents/print-forms-data.md`: сбор данных формы; `@docs/modules/sale/documents/print-forms.md`: назначение и ограничения печати.

## Параметры

- `htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')` — безопасный вывод текста.
- `number_format($value, 2, ',', ' ')` — форматирование денежного значения.
- `$documentData['ORDER']`, `['ITEMS']`, `['PROPERTIES']` — группы данных формы.
- `<title>` в файле формы — название пункта меню «Печать заказа».
- `/bitrix/admin/reports/` — первый каталог поиска форм, затем `/bitrix/modules/sale/reports/`.

## Пример

```php
<?php

use Bitrix\Sale\Order;

// Проверьте входной объект заказа
/** @var Order $order */
if (!$order instanceof Order)
{
    throw new \RuntimeException('Заказ не загружен');
}

// Подготовьте данные для шаблона
$documentData = buildOrderPrintData($order);

// Подготовьте функции безопасного форматирования и вывода
$escape = static fn(mixed $value): string => htmlspecialchars(
    (string) $value,
    ENT_QUOTES | ENT_SUBSTITUTE,
    'UTF-8'
);

$formatMoney = static fn(float $value, string $currency): string =>
    number_format($value, 2, ',', ' ') . ' ' . $currency;

$formatPropertyValue = static function (mixed $value): string
{
    if (!is_array($value))
    {
        return (string) $value;
    }

    return implode(', ', array_map(
        static fn(mixed $item): string => (string) $item,
        $value
    ));
};
?>

<h1>
    Накладная к заказу №
    <?= $escape($documentData['ORDER']['ACCOUNT_NUMBER']) ?>
</h1>

<table>
    <thead>
        <tr>
            <th>Товар</th>
            <th>Количество</th>
            <th>Сумма</th>
        </tr>
    </thead>
    <tbody>
        <?php foreach ($documentData['ITEMS'] as $item)
        { ?>
            <tr>
                <td><?= $escape($item['NAME']) ?></td>
                <td><?= $escape($item['QUANTITY']) ?></td>
                <td>
                    <?= $escape($formatMoney(
                        $item['LINE_TOTAL'],
                        $item['CURRENCY']
                    )) ?>
                </td>
            </tr>
        <?php } ?>
    </tbody>
</table>
```

Подключение формы в меню: создайте файл `/bitrix/admin/reports/project_waybill.php`.

```php
<title>Накладная проекта</title>
<?php

require $_SERVER['DOCUMENT_ROOT']
    . '/local/templates/documents/project_waybill.php';
```

Тег `<title>` задает название пункта меню. Основную логику храните в `/local`, а в файле формы оставьте только название и подключение. Каталог `/bitrix/admin/reports/` может отсутствовать в новом окружении, поэтому добавьте его создание и копирование файла в процесс развертывания.

После развертывания откройте карточку заказа, нажмите *Печать заказа*, выберите новый пункт и сверьте номер заказа, товары, количество, свойства покупателя и итоговую сумму. Форма откроется в новом окне; механизм не сохранит HTML и не добавит запись документа в заказ.

## Антипаттерны

### ❌ Вывод названий товаров и свойств без экранирования
**Почему плохо:** название товара или значение свойства может содержать HTML и стать источником XSS в административном интерфейсе.
**Как надо:** экранировать каждое текстовое значение при выводе через `htmlspecialchars` с `ENT_QUOTES` и `UTF-8`.

### ❌ Размещение логики формы в `/bitrix/admin/reports/`
**Почему плохо:** каталог может отсутствовать в новом окружении, а файлы в `/bitrix` перезаписываются при обновлении.
**Как надо:** хранить логику в `/local` и подключать её из файла формы.

### ❌ Повторная загрузка связанных объектов внутри шаблона
**Почему плохо:** шаблон делает лишние запросы и может показать данные, не соответствующие снимку, для которого строился документ.
**Как надо:** передавать подготовленный массив и не выполнять запросы в представлении.

## Чек-лист

- [ ] Каждое текстовое значение экранируется с `ENT_QUOTES` и `UTF-8`?
- [ ] Деньги форматируются отдельно через `number_format()`?
- [ ] Логика формы хранится в `/local`, а файл формы только подключает её?
- [ ] Шаблон не выполняет запросов и не загружает связанные объекты?
- [ ] После развертывания форма проверена в меню «Печать заказа»?

## Связанные разделы

- @docs/modules/sale/documents/print-forms-data.md — сбор данных формы.
- @docs/modules/sale/documents/print-forms.md — назначение и ограничения печати.
- @docs/modules/sale/cashbox/overview.md — фискальные документы вместо печатной формы.
