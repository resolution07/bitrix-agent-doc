---
title: "События расширения и реестры классов"
description: "onGetDataProviderList, onGetBodyTypeList, onGetStorageTypeList: формат описания, требования к классам и регистрация обработчика."
ai_summary: "Реестры добавляют провайдеры, тела и хранилища. Обработчик возвращает массив, где ключ — класс в нижнем регистре, а описание содержит NAME, CLASS, MODULE. Класс должен наследовать базовый класс и реализовать Nameable, иначе реестр его пропускает."
tags: [bitrix, documentgenerator, events, registry, dataprovider, body, storage]
---

# События расширения и реестры классов

## Описание

Точки расширения делятся на два вида: события жизненного цикла уведомляют
об операциях с документами и шаблонами, события расширения добавляют или
заменяют классы модуля.

| Задача | Событие | Результат обработчика |
|---|---|---|
| Зарегистрировать корневой провайдер | `onGetDataProviderList` | Массив описаний классов |
| Зарегистрировать формат тела | `onGetBodyTypeList` | Массив описаний классов |
| Зарегистрировать хранилище | `onGetStorageTypeList` | Массив описаний классов |
| Подменить провайдер наследником | `onDataProviderManagerFillSubstitutionProviders` | `EventResult` с картой замен |
| Подменить базовый класс драйвера | `onDriverCollectClasses` | `EventResult` с картой классов |

Реестры объединяют штатные классы модуля с классами, которые возвращают
обработчики. Для реестров используется совместимый формат события: обработчик
не получает объект `Event`, а возвращает обычный массив описаний.

Ключ внешнего массива — полное имя класса в нижнем регистре через
`mb_strtolower()`. Значение содержит обязательные ключи `NAME`, `CLASS`
и `MODULE`; `MODULE` — реальный идентификатор модуля расширения, потому что
фильтр реестра сравнивает именно его.

Регистрация хранилища только добавляет класс в реестр. Она не делает его
хранилищем по умолчанию: `Driver::getDefaultStorage()` использует настройку
`default_storage_type`, затем `Disk` или `BFile`.

## Границы

- Покрывает: реестры `onGetDataProviderList`, `onGetBodyTypeList`, `onGetStorageTypeList` и формат описания `NAME`, `CLASS`, `MODULE`.
- Не покрывает: подмену уже зарегистрированных классов и события жизненного цикла.
- Смежное — `@docs/modules/documentgenerator/events/replace-classes.md`; `@docs/modules/documentgenerator/data-providers/access-and-registry.md`.

## Как выбрать

- Нужно добавить свой класс — событие реестра `onGet...List`.
- Нужно подменить существующий класс — `onDriverCollectClasses` или подмена провайдера.
- Нужен другой тип хранилища по умолчанию — задайте `default_storage_type`.

## Параметры

- `NAME` — локализованное название типа.
- `CLASS` — полное имя регистрируемого класса.
- `MODULE` — идентификатор модуля-поставщика.
- `Registry\Body::getList()` — проверка реестра тел.
- `Registry\Storage::getList()` — проверка реестра хранилищ.
- `DataProviderManager::getList(['filter' => ['MODULE' => ...]])` — проверка провайдеров.

## Пример

```php
use MyCompany\Documents\DocumentGenerator\Body\CustomXml;
use MyCompany\Documents\DocumentGenerator\Storage\PrivateStorage;

final class DocumentGeneratorRegistryHandlers
{
    public static function getBodyTypes(): array
    {
        return [
            mb_strtolower(CustomXml::class) => [
                'NAME' => CustomXml::getLangName(),
                'CLASS' => CustomXml::class,
                'MODULE' => 'mycompany.documents',
            ],
        ];
    }

    public static function getStorageTypes(): array
    {
        return [
            mb_strtolower(PrivateStorage::class) => [
                'NAME' => PrivateStorage::getLangName(),
                'CLASS' => PrivateStorage::class,
                'MODULE' => 'mycompany.documents',
            ],
        ];
    }
}
```

## Антипаттерны

### ❌ Ключ массива в исходном регистре
**Почему плохо:** реестр и `DataProviderManager::getList()` ищут класс по нижнему регистру. Запись не находится.
**Как надо:** приводить ключ через `mb_strtolower()`.

### ❌ Ожидание, что регистрация хранилища сделает его основным
**Почему плохо:** реестр только добавляет класс. Хранилище по умолчанию выбирается по настройке.
**Как надо:** задать `default_storage_type` или явно использовать нужный класс.

## Чек-лист

- [ ] Ключ массива приведен через `mb_strtolower()`?
- [ ] Описание содержит `NAME`, `CLASS` и реальный `MODULE`?
- [ ] Класс наследует базовый и реализует `Nameable`?
- [ ] Регистрация хранилища не выдается за выбор по умолчанию?
- [ ] Реестр проверяется через `getList()` после регистрации?

## Связанные разделы

- @docs/modules/documentgenerator/data-providers/access-and-registry.md — регистрация провайдера.
- @docs/modules/documentgenerator/files/formats.md — требования к телу.
- @docs/modules/documentgenerator/files/storage.md — требования к хранилищу.
- @docs/modules/documentgenerator/events/replace-classes.md — подмена классов.
