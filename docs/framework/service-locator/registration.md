---
title: "Регистрация сервисов в Service Locator"
description: "Способы описать сервис: className, constructorParams, замыкание-конструктор. Регистрация через .settings.php, настройки модуля и API локатора."
ai_summary: "Конфигурация сервиса задает className, className с constructorParams или constructor-замыкание. Регистрировать сервисы можно в /bitrix/.settings.php, в .settings.php модуля или через addInstance/addInstanceLazy. Ключом служит строка, имя класса или интерфейса."
tags: [bitrix, d7, service-locator, di, settings, modules]
---

# Регистрация сервисов в Service Locator

## Описание

Конфигурация определяет способ создания объекта. Возможны три варианта: указать класс сервиса (локатор вызовет `new $className`), указать класс и параметры конструктора (`new $className('foo', 'bar')`) или указать замыкание-конструктор, которое создаст и вернет объект.

В качестве ключа, который реализует сервис, можно использовать строку, имя класса или интерфейса. Регистрация по интерфейсу позволяет подменять реализацию, не меняя код потребителя.

Чтобы получить сервис по строковому коду, зарегистрируйте его одним из способов ниже. Для получения объекта по имени класса доступен режим Autowire.

Глобальная конфигурация хранится в файле `/bitrix/.settings.php` или `/local/.settings.php`. Если существует `/local/.settings.php`, система использует его вместо `/bitrix/.settings.php`. Настройки этих файлов не объединяются. Сервисы добавляют в секцию `services` существующего файла настроек, сохраняя остальные секции.

Файл `.settings.php` в корне модуля описывает сервисы модуля. Это позволяет модулям иметь собственные настройки и сервисы, не зависящие от глобальных. Сервисы регистрируются после подключения модуля. Используйте префикс имени модуля для уникальности, например `disk.urlManager`, `crm.urlManager`.

## Границы

- Покрывает: конфигурацию сервиса (`className`, `constructorParams`, `constructor`), регистрацию в `.settings.php` модуля и глобальном файле, ключи-строки, классы и интерфейсы.
- Не покрывает: назначение локатора и режим Autowire.
- Смежное — `@docs/framework/service-locator/overview.md`; `@docs/framework/settings/services-and-routing.md`.

## Как выбрать

- Класс без аргументов — `className`; нужны аргументы — `constructorParams`; сложная сборка — замыкание `constructor`.
- Нужна подмена реализации — ключ по интерфейсу; доступ по коду — ключ-строка с префиксом модуля.

## Параметры

- `className` — класс сервиса.
- `constructorParams` — массив или замыкание, возвращающее массив аргументов конструктора.
- `constructor` — замыкание, создающее объект сервиса.
- `readonly` — защита секции от изменения через API.

## Пример

```php
'someModule.someServiceName' => [
    'className' => \VendorName\SomeModule\Services\SomeService::class,
    'constructorParams' => ['foo', 'bar'],
]
```

```php
'someModule.someAnotherServiceName' => [
    'constructor' => static function () {
        return new \VendorName\SomeModule\Services\SecondService('foo', 'bar');
    },
]
```

```php
// /bitrix/.settings.php
return [
    'services' => [
        'value' => [
            'someServiceName' => [
                'className' => \VendorName\Services\SomeService::class,
            ],
        ],
        'readonly' => true,
    ],
];
```

## Антипаттерны

### ❌ Замена `/bitrix/.settings.php` файлом `/local/.settings.php` без полной конфигурации
**Почему плохо:** файлы не объединяются, поэтому при отсутствии обязательной секции `connections` сайт перестанет работать.
**Как надо:** переносить полную конфигурацию либо дополнять основной файл через `.settings_extra.php`.

### ❌ Строковые коды без префикса модуля
**Почему плохо:** одинаковые имена сервисов в разных модулях перекрывают друг друга.
**Как надо:** использовать префикс вида `someModule.someServiceName`.

## Чек-лист

- [ ] Ключ сервиса имеет префикс модуля, например `disk.urlManager`?
- [ ] Секция `services` добавлена в существующий файл настроек без потери других секций?
- [ ] При замене на `/local/.settings.php` перенесена полная конфигурация с `connections`?
- [ ] Для сервиса с аргументами указан `constructorParams` или `constructor`?

## Связанные разделы

- @docs/framework/service-locator/overview.md — назначение локатора и Autowire.
- @docs/framework/settings/settings-file.md — файлы конфигурации и `/local/`.
- @docs/framework/settings/services-and-routing.md — секция `services`.
