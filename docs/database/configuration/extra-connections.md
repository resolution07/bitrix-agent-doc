---
title: "Дополнительные соединения и ORM"
description: "Как добавить именованное соединение в секцию connections и переключить ORM-класс на другую базу через DataManager::getConnectionName()."
ai_summary: "Дополнительное соединение добавляют в connections['value'] под своим ключом и получают через Application::getConnection('имя'). Чтобы ORM-класс работал с другой базой, в наследнике DataManager переопределяют getConnectionName(), возвращая ключ соединения. Вызов getConnection() сам по себе ORM-класс не переключает."
tags: [bitrix, d7, database, connection, orm, datamanager]
---

# Дополнительные соединения и ORM

## Описание

Чтобы добавить дополнительное соединение с базой данных, дополните секцию
`connections` в файле конфигурации `/bitrix/.settings.php`. Каждое соединение
получает собственный ключ в `connections['value']`.

Чтобы получить конкретное подключение в коде, укажите его название в методе
`Application::getConnection`.

## Границы

- Покрывает: дополнительное соединение в `connections['value']`, `Application::getConnection('имя')` и `DataManager::getConnectionName()`.
- Не покрывает: базовые параметры соединения и работу с транзакциями.
- Смежное — `@docs/database/configuration/connection-settings.md`, `@docs/database/transactions.md`.

## Как выбрать

- Соединение нужно только в коде — `Application::getConnection('имя')`.
- ORM-класс должен работать с другой базой — переопределить `getConnectionName()`.

## Параметры

- Ключ соединения в `connections['value']` — имя, по которому соединение
  запрашивают через `Application::getConnection()`.
- `DataManager::getConnectionName()` — метод ORM-класса, возвращающий имя
  соединения. По умолчанию возвращает `default`.

## Пример

```php
'connections' => [
    'value' => [
        // Основное соединение с базой данных
        'default' => [
            'className' => \Bitrix\Main\DB\MysqliConnection::class,
            'host' => 'localhost',
            'database' => 'bx',
            'login' => 'db_user',
            'password' => '***',
            'options' => 2,
        ],

        // Дополнительное соединение с Redis для кеширования
        'redis' => [
            'className' => \Bitrix\Main\Data\RedisConnection::class, // Используем расширение Redis
            'host' => 'redis', // Хост Redis сервера
            'port' => 12345, // Порт для подключения к Redis
        ],
    ],
    'readonly' => true,
],
```

```php
// Получить подключение по умолчанию default
$db = \Bitrix\Main\Application::getConnection();

// Получить конкретное подключение
$db = \Bitrix\Main\Application::getConnection('default');
$redis = \Bitrix\Main\Application::getConnection('redis');
```

Соединение `reporting` для ORM:

```php
'reporting' => [
    'className' => \Bitrix\Main\DB\MysqliConnection::class,
    'host' => 'localhost',
    'database' => 'reports',
    'login' => 'reports_user',
    'password' => '***',
    'options' => 2,
],
```

```php
public static function getConnectionName()
{
    return 'reporting';
}
```

Имя `reporting` должно совпадать с ключом соединения в конфигурации. ORM будет
выполнять запросы этого класса через соединение `reporting`. Подготовьте в
выбранной базе таблицу и поля, которые описывают методы `getTableName()` и
`getMap()` вашего класса.

## Антипаттерны

### ❌ Ожидание, что `Application::getConnection('reporting')` переключит ORM

**Почему плохо:** вызов возвращает объект соединения, но не меняет соединение
ORM-класса; запросы продолжат идти через `default`.
**Как надо:** переопределить `getConnectionName()` в ORM-классе.

### ❌ Несовпадение имени соединения и ключа конфигурации

**Почему плохо:** ORM попытается получить несуществующее соединение и завершится
ошибкой.
**Как надо:** использовать в `getConnectionName()` ровно тот ключ, который задан
в `connections['value']`.

## Чек-лист

- [ ] Ключ соединения в `connections['value']` совпадает с именем в коде?
- [ ] `getConnectionName()` возвращает существующий ключ, а не `default` по умолчанию?
- [ ] В целевой базе есть таблица и поля из `getTableName()` и `getMap()`?
- [ ] Не ожидается, что `getConnection()` переключит соединение ORM-класса?
- [ ] Секция `connections` помечена `readonly => true`?

## Связанные разделы

- @docs/database/configuration/connection-settings.md — базовая конфигурация соединения.
- @docs/database/transactions.md — транзакции и `getConnectionName()`.
- @docs/orm/orm-concepts/entity-class-and-map.md — `getTableName()` и `getMap()`.
