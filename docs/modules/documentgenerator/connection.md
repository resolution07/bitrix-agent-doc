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

## Связанные разделы

- @docs/modules/documentgenerator/overview.md — назначение модуля.
- @docs/modules/documentgenerator/files/pdf-jpg.md — преобразование в PDF и JPG.
- @docs/modules/documentgenerator/files/storage.md — выбор хранилища.
- @docs/modules/documentgenerator/permissions/model.md — объект прав.
