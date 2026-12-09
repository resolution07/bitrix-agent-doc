---
title: "Границы внедрения зависимостей"
description: "Где получать сервисы, а где внедрять их через конструктор: кеш-менеджеры, хранилища, опции и composition root в Bitrix."
ai_summary: "Сервис, который создает контейнер, получает зависимости через конструктор по FQCN из .settings.php. Тянуть ManagedCache, TaggedCache или хранилище через Application и ServiceLocator внутри такого сервиса не нужно. Локатор остается для composition root, bootstrap и legacy-точек входа."
tags: [bitrix, d7, di, service-locator, autowiring, architecture, cache]
---

# Границы внедрения зависимостей

## Описание

В Bitrix два способа получить зависимость: попросить ее в конструкторе или достать самостоятельно через `ServiceLocator` либо `Application`.

Разница не стилистическая. Сервис, созданный контейнером, получает зависимости автоматически по FQCN из `.settings.php` модуля. Если тот же сервис внутри метода сам дергает локатор, он перестает быть тестируемым, скрывает свои зависимости и обходит уже настроенную сборку.

Правило простое: внутри сервиса — конструктор, снаружи — локатор.

## Границы

- Покрывает: выбор между конструктор-инъекцией и ручным получением зависимости через `ServiceLocator` и `Application`.
- Не покрывает: синтаксис регистрации сервисов, устройство кеша, хранение настроек.
- Регистрация сервисов — `@docs/framework/service-locator/registration.md`; кеш — `@docs/performance/caching/managed-caching.md`; хранилище — `@docs/framework/storage/persistent-storage.md`.

## Как выбрать

- Класс создается контейнером или может им создаваться — зависимости только через конструктор.
- Код является composition root, bootstrap или фабрикой — `ServiceLocator::getInstance()->get(...)`.
- Это legacy-точка входа без DI — `Application::getInstance()` допустим.
- Нужен локальный объект с состоянием на один вызов — создать его явно, а не тянуть общий singleton.

## Параметры

- конструктор с типизированными параметрами — основной способ объявить зависимость;
- `ServiceLocator::getInstance()->get(FQCN::class)` — получение сервиса в точке сборки;
- `Application::getInstance()->getManagedCache()` — framework-путь для статических и legacy-мест;
- `Cache::createInstance()` — локальный объект кеша для одного сценария.

## Пример

```php
namespace Vendor\Module\Service;

use Bitrix\Main\Data\ManagedCache;

final class DepartmentProvider
{
    public function __construct(
        private readonly ManagedCache $managedCache,
    )
    {
    }

    public function getAll(): array
    {
        if ($this->managedCache->read(3600, 'vendor.module.departments'))
        {
            return $this->managedCache->get('vendor.module.departments');
        }

        $items = $this->load();
        $this->managedCache->set('vendor.module.departments', $items);

        return $items;
    }

    private function load(): array
    {
        return [];
    }
}
```

В точке сборки сервис создается контейнером, а `ManagedCache` подставляется автоматически:

```php
$provider = \Bitrix\Main\DI\ServiceLocator::getInstance()
    ->get(DepartmentProvider::class);
```

## Антипаттерны

### ❌ Локатор внутри бизнес-метода
**Почему плохо:** зависимость не видна в сигнатуре, подменить ее в тесте нельзя, а контейнер вызывается повторно на каждом обращении.
**Как надо:** объявлять зависимость в конструкторе и получать ее один раз при создании сервиса.

### ❌ `Application` как универсальный поставщик
**Почему плохо:** `Application::getInstance()->getManagedCache()` и `getTaggedCache()` в сервисе обходят настроенную сборку и прячут реальные зависимости.
**Как надо:** оставлять `Application` для framework-мест и legacy-кода, а в сервисе использовать конструктор.

### ❌ Общий singleton для объекта с состоянием
**Почему плохо:** `Cache` хранит состояние текущего сценария, и общий экземпляр смешивает кеш-потоки разных вызовов.
**Как надо:** для локального кеша создавать отдельный объект через `Cache::createInstance()`.

### ❌ Получение зависимости ради одной строки
**Почему плохо:** сервис с пятью локатор-вызовами сложно читать и невозможно собрать в тесте.
**Как надо:** вынести зависимости в конструктор, даже если их несколько.

## Исключения и legacy

- В `init.php`, компонентах и старых скриптах допустимо получать сервис через локатор: там нет единой точки сборки.
- `ServiceLocator::getInstance()->get()` для `ManagedCache` и `TaggedCache` допустим в composition root, но не внутри сервиса, который может быть создан контейнером.

## Чек-лист

- [ ] Зависимости сервиса видны в конструкторе?
- [ ] Внутри бизнес-методов нет вызовов `ServiceLocator` и `Application`?
- [ ] Для локального кеша создается отдельный объект, а не общий singleton?
- [ ] Локатор используется только в точках сборки, bootstrap и legacy-коде?
- [ ] Новый сервис можно собрать в тесте без Boot ядра?

## Связанные разделы

- @docs/framework/service-locator/overview.md — сервис-локатор и его место в приложении.
- @docs/framework/service-locator/registration.md — регистрация сервисов в `.settings.php`.
- @docs/performance/caching/managed-caching.md — управляемый кеш.
- @docs/framework/storage/persistent-storage.md — постоянное хранилище с TTL.
