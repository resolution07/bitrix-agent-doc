---
title: "Согласия через API и свои источники"
description: "Регистрация источника через OnUserConsentProviderList и сохранение согласия методом Consent::addByContext с пунктами и originId."
ai_summary: "Нестандартный источник согласия регистрируется обработчиком события OnUserConsentProviderList с ключами CODE, NAME, DATA и ITEMS. Согласие сохраняется через Consent::addByContext($agreementId, $originatorId, $originId, $params). Система проверяет источник и подставляет тексты пунктов."
tags: [bitrix, user-consent, api, events, consent]
---

# Согласия через API и свои источники

## Описание

Система сохраняет согласие вместе с источником. Он указывает название и ссылку на форму или страницу, где получено согласие, а также тексты выбранных пользователем пунктов, например Cookie или Яндекс Метрика.

Стандартные источники покрывают типовые сценарии: регистрация, заказ, подписка. Свой источник регистрируют для нестандартных случаев: виджета, встраиваемой формы.

Чтобы зарегистрировать собственный источник, добавьте обработчик события `OnUserConsentProviderList`:

```bash
php bitrix.php make:eventhandler --handler-module=my.module --event-module=main -m
```

Система создаст файл `/local/modules/my.module/lib/Internals/Integration/Main/EventHandler/OnUserConsentProviderListEventHandler.php`.

## Границы

- Покрывает: регистрацию источника через `OnUserConsentProviderList` с ключами `CODE`, `NAME`, `DATA`, `ITEMS` и сохранение согласия методом `Consent::addByContext()`.
- Не покрывает: создание соглашения и вывод его в форме компонента.
- Смежное — `@docs/advanced/user-consent/agreements.md`; вывод в компоненте — `@docs/advanced/user-consent/component-integration.md`.

## Как выбрать

- Согласие получают в регистрации, заказе или подписке — используйте стандартный источник.
- Согласие получают в виджете или встраиваемой форме — регистрируйте свой источник в `OnUserConsentProviderList`.

## Параметры

Каждый источник описывается четырьмя ключами:

- `CODE` — уникальный идентификатор. По нему система находит источник при вызове `addByContext`.
- `NAME` — имя источника в административном разделе и логах. Необязательный, если название указывают в `DATA`.
- `DATA` — функция возвращает название и URL. Принимает `$id`, равный `originId` из `addByContext`.
- `ITEMS` — функция возвращает текст пункта по его значению `$value`.

Метод `Consent::addByContext` принимает:

- `$agreementId` — идентификатор соглашения.
- `$originatorId` — `CODE` источника из обработчика.
- `$originId` — идентификатор сущности.
- `$params` — массив с пунктами.

## Пример

Регистрация источника:

```php
<?php
namespace My\Module\Internals\Integration\Main\EventHandler;

use Bitrix\Main\Event;
use Bitrix\Main\EventResult;

final class OnUserConsentProviderListEventHandler
{
    public static function handle(Event $event): EventResult
    {
        $parameters = [
            [
                'CODE' => 'my/activity',
                'NAME' => 'My activity',
                'DATA' => function ($id = null)
                {
                    return [
                        'NAME' => 'My custom source',
                        'URL' => '/'
                    ];
                },
                'ITEMS' => function ($value = null)
                {
                    $items = [
                        'value1' => 'Cookie',
                        'value2' => 'Yandex.Metrika',
                    ];
                    return $items[$value];
                },
            ]
        ];

        return new EventResult(
            EventResult::SUCCESS,
            $parameters,
            'my.module',
        );
    }
}
```

Сохранение согласия:

```php
use Bitrix\Main\UserConsent\Consent;

$agreementId = 5;               // идентификатор соглашения
$originatorId = 'my/activity';  // значение CODE из обработчика
$originId = 1;                  // идентификатор сущности, например, идентификатор формы

Consent::addByContext(
    $agreementId,
    $originatorId,
    $originId,
    [
        'ITEMS' => [
            ['VALUE' => 'value1'],
            ['VALUE' => 'value2'],
        ],
    ]
);
```

После вызова `addByContext` система находит соглашение по `$agreementId`, проверяет, разрешен ли источник `originatorId` для соглашения, передает `originId` в функцию `DATA`, для каждого `VALUE` вызывает `ITEMS` и создает запись в списке согласий.

## Антипаттерны

### ❌ Сохранение согласия без источника и пунктов
```php
// ПЛОХО
Consent::addByContext($agreementId);
```
**Почему плохо:** сохраняется только факт согласия, и невозможно доказать, на что именно согласился пользователь.
**Как надо:** передавать `$originatorId`, `$originId` и массив `ITEMS` с выбранными пунктами.

### ❌ Источник, не зарегистрированный в `OnUserConsentProviderList`
```php
// ПЛОХО
Consent::addByContext(5, 'unknown/source');
```
**Почему плохо:** система проверит `originatorId` и не найдет разрешенный источник, поэтому согласие не сохранится.
**Как надо:** сначала зарегистрировать источник с нужным `CODE`, затем использовать его в `addByContext`.

## Чек-лист

- [ ] Источник зарегистрирован обработчиком события `OnUserConsentProviderList`?
- [ ] `CODE` источника уникален и совпадает с `$originatorId` в `addByContext()`?
- [ ] В `addByContext()` переданы `$agreementId`, `$originatorId`, `$originId` и `ITEMS`?
- [ ] Функция `DATA` возвращает `NAME` и `URL`?
- [ ] Функция `ITEMS` возвращает текст по каждому переданному `VALUE`?

## Связанные разделы

- @docs/advanced/user-consent/agreements.md — создание соглашения.
- @docs/advanced/user-consent/component-integration.md — вывод соглашения в форме.
