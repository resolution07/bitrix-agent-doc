---
title: "Сравнение с другими фреймворками: данные и сервисы"
description: "ORM Bitrix против Eloquent и Doctrine, отправка email через Main\\Mail\\Event и интеграции SMS в сравнении с Laravel, Symfony и Yii."
ai_summary: "ORM Bitrix в пространстве имен \\Bitrix\\Main\\ORM похожа на ActiveRecord в Yii и Eloquent в Laravel, Symfony чаще использует Doctrine. Email отправляют через \\Bitrix\\Main\\Mail\\Event и шаблоны в админке, а SMS и мессенджеры подключают через REST API или Marketplace."
tags: [bitrix, about, comparison, orm, email, sms, rest-api]
---

# Сравнение с другими фреймворками: данные и сервисы

## Описание

Работа с данными и отправка сообщений — стандартные задачи веб-приложения. В Bitrix Framework они решаются собственными классами, и их полезно соотнести с инструментами привычных фреймворков, чтобы переносить архитектурные решения осознанно.

## Границы

- Покрывает: ORM `\Bitrix\Main\ORM`, отправку email через `\Bitrix\Main\Mail\Event` с шаблонами админки, SMS через REST API или модули Marketplace.
- Не покрывает: агенты и очереди, HTTP-слой и контроллеры.
- Смежное — `@docs/about/comparison/background-jobs.md`, `@docs/orm/orm-concepts/orm-and-entities.md`.

## Параметры

**ORM.** Позволяет работать с данными из базы в виде объектов. Bitrix Framework использует собственную реализацию в пространстве имен `\Bitrix\Main\ORM` с поддержкой объектов, полей и связей.

Это похоже на `ActiveRecord` в Yii и `Eloquent` в Laravel. Symfony чаще использует `Doctrine ORM` с паттерном `Data Mapper`.

| Фреймворк | Реализация ORM |
|-----------|----------------|
| Bitrix | `\Bitrix\Main\ORM` |
| Yii | `yii\db\ActiveRecord` |
| Laravel | `Eloquent` |
| Symfony | `Doctrine ORM` |

**Работа с email.** В Bitrix отправка идет через `\Bitrix\Main\Mail\Event` с шаблонами из административной панели. В Laravel, Symfony и Yii письма формируют в коде через Mail-компоненты.

| Фреймворк | Реализация отправки email |
|-----------|---------------------------|
| Bitrix | `\Bitrix\Main\Mail\Event` |
| Yii | `Yii::$app->mailer` |
| Laravel | Mailable-классы, `Mail::to()->send()` |
| Symfony | Компонент `symfony/mailer` |

**SMS и мессенджеры.** Интеграция требует внешних сервисов. В Bitrix Framework ее добавляют через REST API или модули Marketplace, в Laravel, Yii и Symfony — сторонними пакетами и бандлами.

| Фреймворк | Реализация SMS/мессенджеров |
|-----------|----------------------------|
| Bitrix | REST API или модули Marketplace |
| Yii | Сторонние пакеты, например `yii2-smspilot` |
| Laravel | Пакеты типа `laravel-notification-channels` |
| Symfony | Сторонние бандлы, например `smsapi-client` |

## Пример

Отправка письма по событию:

```php
\Bitrix\Main\Mail\Event::send([
    'EVENT_NAME' => 'MY_MODULE_ORDER_CREATED',
    'LID' => SITE_ID,
    'C_FIELDS' => [
        'ORDER_ID' => $orderId,
        'EMAIL' => $email,
    ],
]);
```

Шаблон письма и его поля задаются в административной панели, поэтому текст можно менять без правки кода.

## Итоги

Bitrix Framework включает те же архитектурные компоненты, что и другие PHP-фреймворки. Различия есть в терминологии и реализации:

- контроллер в Bitrix Framework может быть компонентом или классом на основе `Engine\Controller`;
- middleware называется `ActionFilter`;
- задачи по расписанию реализованы через агенты;
- события управляются через `EventManager`;
- CLI-команды запускают через `php bitrix.php`, а `@bitrix/cli` используют для создания и сборки JS-расширений.

## Антипаттерны

### ❌ Прямые SQL-запросы вместо ORM
**Почему плохо:** теряются события ORM, типизация полей и связи; код ломается при изменении схемы.
**Как надо:** использовать `\Bitrix\Main\ORM` и `getList()`/`query()`.

### ❌ Формирование писем в коде без шаблонов
**Почему плохо:** текст письма нельзя изменить из административной панели, а верстка дублируется в разных местах.
**Как надо:** создавать шаблон в админке и отправлять через `Mail\Event`.

### ❌ Собственная интеграция SMS без учета Marketplace
**Почему плохо:** поддержка провайдера ложится на проект, хотя готовый модуль обновляется вендором.
**Как надо:** сначала проверить готовые модули Marketplace и REST API.

## Чек-лист

- [ ] Выборки и запись идут через `\Bitrix\Main\ORM`, а не прямыми SQL-запросами?
- [ ] Письма отправляются через `\Bitrix\Main\Mail\Event` по шаблону из админки, а не собираются в коде?
- [ ] В `Mail\Event::send()` переданы `EVENT_NAME`, `LID` и `C_FIELDS`?
- [ ] Для SMS проверены модули Marketplace и REST API до собственной интеграции?

## Связанные разделы

- @docs/about/comparison/http-layer.md — HTTP-слой и контроллеры.
- @docs/about/comparison/background-jobs.md — агенты, очереди и события.
- @docs/orm/orm-concepts/orm-and-entities.md — обзор ORM D7.
