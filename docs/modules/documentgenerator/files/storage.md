---
title: "Хранилище файлов и интерфейс Storage"
description: "Как хранятся тела шаблонов и файлы документов, методы Storage и выбор хранилища по умолчанию через Driver."
ai_summary: "Запись файла модуля хранит класс Storage и внутренний идентификатор содержимого. Storage реализует read, write, upload, download, delete, getModificationTime и getSize. Driver выбирает default_storage_type, затем Disk при модуле disk, иначе BFile."
tags: [bitrix, documentgenerator, storage, files, driver, disk]
---

# Хранилище файлов и интерфейс Storage

## Описание

Шаблон, документ и содержимое файлов хранятся раздельно. Запись файла модуля
содержит класс хранилища и внутренний идентификатор содержимого в этом
хранилище.

```text
Template::FILE_ID ──> запись файла ──> Storage ──> тело шаблона

Document::FILE_ID ──> запись файла ──> Storage ──> исходный документ
Document::PDF_ID  ──> запись файла ──> Storage ──> PDF
Document::IMAGE_ID──> запись файла ──> Storage ──> JPG
```

Интерфейс `Bitrix\DocumentGenerator\Storage` отделяет работу с файлами от
обработки шаблона. Реализация хранилища отвечает за сохранение, получение и
удаление содержимого, но не подставляет значения полей и не запускает генерацию
документа.

Метод `Driver::getDefaultStorage()` выбирает хранилище в следующем порядке:
если в настройке `default_storage_type` указан класс-наследник `Storage`, метод
создает объект этого класса; если собственный класс не задан и установлен модуль
`disk`, возвращается `Bitrix\DocumentGenerator\Storage\Disk`; если модуль `disk`
не установлен — `Bitrix\DocumentGenerator\Storage\BFile`.

Код приложения не должен предполагать, где физически находится файл. Получайте
ссылки и содержимое через API документа или выбранного `Storage`.

## Границы

- Покрывает: интерфейс `Storage`, методы `read`, `write`, `upload`, `download`, `delete`, `getModificationTime`, `getSize`, выбор хранилища через `Driver::getDefaultStorage()`.
- Не покрывает: обработку тела шаблона и получение ссылки `downloadUrl`.
- Форматы тел — `@docs/modules/documentgenerator/files/formats.md`; получение файла — `@docs/modules/documentgenerator/files/get-file.md`.

## Параметры

- `read($path)` — строка с содержимым или `false`.
- `write($content, array $options = [])` — `AddResult`, его идентификатор используют как `$path`.
- `upload(array $file)` — `AddResult`.
- `download($path, $fileName = '')` — `true` при успешной отправке.
- `delete($path)` — `true` при успешном удалении.
- `getModificationTime($path)` — Unix timestamp или `false`.
- `getSize($path)` — размер в байтах.

## Пример

```php
use Bitrix\DocumentGenerator\Driver;
use Bitrix\Main\Loader;

if (!Loader::includeModule('documentgenerator'))
{
    throw new \RuntimeException('Модуль documentgenerator не установлен');
}

$storage = Driver::getInstance()->getDefaultStorage();
$storageClass = get_class($storage);
```

Абстрактный класс `Bitrix\DocumentGenerator\Storage\File` содержит общую
реализацию файловых операций для штатных хранилищ.

## Антипаттерны

### ❌ Сборка пути к файлу из `FILE_ID`
**Почему плохо:** путь зависит от реализации хранилища. Прямая ссылка перестанет работать при смене хранилища.
**Как надо:** получать `downloadUrl` из результата или читать содержимое через `Storage`.

### ❌ Собственное хранилище, разбирающее плейсхолдеры
**Почему плохо:** обработка содержимого — задача `Body`. Смешение ответственностей ломает замену формата.
**Как надо:** оставить `Storage` только файловые операции.

## Чек-лист

- [ ] Путь к файлу не собирается из `FILE_ID` вручную?
- [ ] Хранилище получено через `Driver::getDefaultStorage()`, а не создано напрямую?
- [ ] Собственное хранилище выполняет только файловые операции и не разбирает плейсхолдеры?
- [ ] Результат `write()` и `upload()` проверяется до использования идентификатора как `$path`?
- [ ] При ошибке `read()` обрабатывается `false`, а не пустая строка?

## Связанные разделы

- @docs/modules/documentgenerator/files/formats.md — форматы тел.
- @docs/modules/documentgenerator/files/get-file.md — получение файла.
- @docs/modules/documentgenerator/events/extension-events.md — регистрация хранилища.
- @docs/modules/documentgenerator/connection.md — зависимости модуля.
