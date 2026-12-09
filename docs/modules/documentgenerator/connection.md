---
title: "Подключение модуля documentgenerator и зависимости"
description: "Подключение модуля, проверка Driver::isEnabled, зависимости XML, ZIP, humanresources и transformer, границы PHP API."
ai_summary: "Перед работой подключите модуль через Loader::includeModule и проверьте Driver::isEnabled(). Для шаблонов нужны расширения DOMDocument и ZipArchive и модуль humanresources, для PDF и JPG — transformer, для хранилища — disk."
tags: [bitrix, documentgenerator, connection, dependencies, driver, transformer]
---

# Подключение модуля documentgenerator и зависимости

## Описание

Перед обращением к API подключите модуль `documentgenerator`. Метод
`Loader::includeModule()` возвращает `false`, если модуль недоступен. Отдельно
проверьте доступность генерации: метод `Driver::isEnabled()` проверяет наличие
PHP-классов `DOMDocument` и `ZipArchive` и не повторяет все проверки установки
модуля.

Модуль входит в *Битрикс24* и отсутствует в стандартной поставке
*«1С-Битрикс: Управление сайтом»*.

Для установки и обработки шаблонов нужны расширение XML (класс `DOMDocument`),
расширение ZIP (класс `ZipArchive`) и установленный модуль `humanresources`.
Модуль `transformer` нужен для преобразования созданного файла в PDF и
изображение. Без него можно сформировать и получить исходный файл.

Для хранилища по умолчанию `Driver` использует модуль `disk`, если он установлен,
или файловое хранилище Bitrix Framework.

## Границы

- Покрывает: подключение модуля через `Loader::includeModule()`, `Driver::isEnabled()`, зависимости `DOMDocument`, `ZipArchive`, `humanresources`, `transformer`, `disk`.
- Не покрывает: преобразование файлов в PDF и JPG и выбор хранилища.
- Смежное — `@docs/modules/documentgenerator/files/pdf-jpg.md`; `@docs/modules/documentgenerator/files/storage.md`.

## Как выбрать

- Нужен только исходный файл — `transformer` не подключайте.
- Нужны PDF и изображения — подключайте `transformer` перед `getFile(true)`.
- Нужно нестандартное хранилище — смотрите его выбор в `@docs/modules/documentgenerator/files/storage.md`.

## Параметры

- `Loader::includeModule('documentgenerator')` — подключение модуля, `bool`.
- `Driver::getInstance()` — единственный экземпляр драйвера.
- `Driver::isEnabled()` — доступность `DOMDocument` и `ZipArchive`.
- `Driver::getDefaultStorage()` — хранилище по умолчанию.
- `Driver::getUserPermissions()` — объект прав пользователя.

## Пример

```php
use Bitrix\DocumentGenerator\Driver;
use Bitrix\Main\Loader;

if (!Loader::includeModule('documentgenerator'))
{
    throw new \RuntimeException('Модуль documentgenerator не установлен');
}

$driver = Driver::getInstance();

if (!$driver->isEnabled())
{
    throw new \RuntimeException('Генератор документов недоступен');
}
```

## Антипаттерны

### ❌ Проверка только `includeModule()` перед генерацией
**Почему плохо:** модуль может быть установлен, но расширения XML или ZIP недоступны. Ошибка проявится позже, при обработке тела шаблона.
**Как надо:** после подключения модуля вызывать `Driver::isEnabled()` и обрабатывать отказ.

### ❌ Использование `transformer` как обязательной зависимости
**Почему плохо:** без преобразователя исходный документ формируется штатно. Жесткая зависимость блокирует сценарий, которому нужен только DOCX.
**Как надо:** подключать `transformer` только перед вызовом `getFile(true)`.

## Чек-лист

- [ ] Модуль подключен через `Loader::includeModule('documentgenerator')` и результат проверен?
- [ ] После подключения вызван `Driver::isEnabled()`?
- [ ] `transformer` подключается только перед `getFile(true)`?
- [ ] Для хранилища учтено наличие модуля `disk`?
- [ ] Отказ `isEnabled()` обрабатывается, а не игнорируется?

## Связанные разделы

- @docs/modules/documentgenerator/overview.md — назначение модуля.
- @docs/modules/documentgenerator/files/pdf-jpg.md — преобразование в PDF и JPG.
- @docs/modules/documentgenerator/files/storage.md — выбор хранилища.
- @docs/modules/documentgenerator/permissions/model.md — объект прав.
