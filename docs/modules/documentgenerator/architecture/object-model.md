---
title: "Схема объектов генератора документов"
description: "Связи Driver, Template, Document, DataProvider, DataProviderManager, Value, Body и Storage в модуле documentgenerator."
ai_summary: "Driver возвращает классы модуля, менеджер провайдеров, права и хранилище. Template хранит сведения о шаблоне и файл, Document связывает шаблон с данными и файлами, DataProviderManager разрешает составные поля, Value форматирует, Body обрабатывает содержимое, Storage хранит файлы."
tags: [bitrix, documentgenerator, architecture, driver, template, dataprovider]
---

# Схема объектов генератора документов

## Описание

Модуль отделяет структуру документа от данных, которыми она заполняется.
В генерации участвуют несколько объектов: шаблон задает исходное тело и поля,
провайдер получает значения из объекта приложения, документ объединяет шаблон
и данные. После обработки модуль сохраняет результат через файловое хранилище
и при необходимости отправляет файл на преобразование.

```text
Driver
├── классы Document, VirtualDocument и Template
├── DataProviderManager
├── UserPermissions
└── Storage по умолчанию

Registry\DataProvider   Registry\Body   Registry\Storage
        │                    │                 │
        └────────────────────┴─────────────────┘
                             │
                             v
Template
├── сведения о шаблоне
├── исходный файл
├── класс Body
└── поля и настройки
        │
        v
Document ──────── пользователь и флаг проверки доступа
Template ──────── регион ────────> Context ────────> форматы дат и имен
        │
        ├── DataProvider
        │       └── DataProviderManager
        │               └── Value
        │
        v
Body с подставленными значениями
        │
        v
Storage
├── исходный файл документа
├── PDF
└── изображение
```

Класс `Driver` находится уровнем выше отдельного документа. Статический метод
`Driver::getInstance()` возвращает единственный экземпляр `Driver`. Через него
можно получить менеджер провайдеров, классы объектов модуля, объект прав
пользователя и хранилище по умолчанию.

Шаблон и документ хранят сведения о себе отдельно от содержимого файлов.
Класс `Body` обрабатывает содержимое соответствующего формата, а реализация
интерфейса `Storage` сохраняет и возвращает файл.

## Границы

- Покрывает: связи `Driver`, `Template`, `Document`, `DataProviderManager`, `Value`, `Body`, `Storage` и реестров классов.
- Не покрывает: жизненный цикл документа и устройство дерева провайдеров.
- Смежное — `@docs/modules/documentgenerator/architecture/lifecycle.md`; `@docs/modules/documentgenerator/data-providers/provider-tree.md`.

## Параметры

- `Driver` — классы объектов, менеджер провайдеров, права, хранилище.
- `Template` — запись шаблона и ссылка на исходный файл.
- `Document` — шаблон, исходный объект, значения пользователя и файлы.
- `DataProviderManager` — разрешение составных путей и кеш провайдеров.
- `Body` — разбор содержимого и замена плейсхолдеров.
- `Storage` — сохранение, чтение и удаление содержимого.

## Пример

```php
use Bitrix\DocumentGenerator\Driver;

$driver = Driver::getInstance();
$manager = $driver->getDataProviderManager();
$permissions = $driver->getUserPermissions();
$storage = $driver->getDefaultStorage();
```

## Антипаттерны

### ❌ Обращение к внутренним ORM-моделям вместо объектов верхнего уровня
**Почему плохо:** модель не выполняет проверки, не обновляет связанные файлы и не учитывает кеш модуля. Поведение меняется между версиями.
**Как надо:** использовать `Driver`, `Template`, `Document` и события реестров `onGetDataProviderList`, `onGetBodyTypeList`, `onGetStorageTypeList`.

### ❌ Хранение тела шаблона вместе с записью шаблона
**Почему плохо:** запись и файл меняются разными операциями. Прямая запись в хранилище не обновляет `FILE_ID`.
**Как надо:** заменять тело штатным API шаблона и согласовывать запись с файлом.

## Чек-лист

- [ ] Классы модуля получают через `Driver::getInstance()`, а не напрямую из ORM?
- [ ] Данные провайдеров разрешаются через `DataProviderManager`?
- [ ] `Body` и `Storage` выбираются через реестры, а не подключаются вручную?
- [ ] Тело шаблона меняется через API `Template`, и `FILE_ID` согласован?
- [ ] `Driver` создается один раз через `getInstance()`?

## Связанные разделы

- @docs/modules/documentgenerator/architecture/lifecycle.md — жизненный цикл документа.
- @docs/modules/documentgenerator/templates/template-model.md — свойства `Template`.
- @docs/modules/documentgenerator/data-providers/provider-tree.md — дерево провайдеров.
- @docs/modules/documentgenerator/files/storage.md — интерфейс `Storage`.
