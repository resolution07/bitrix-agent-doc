---
title: "Форматы тел документов и результат"
description: "Классы Body\\Docx и Body\\PlainText, MIME-типы, производные форматы и требования к собственному формату."
ai_summary: "Штатные тела: Body\\Docx для docx и Body\\PlainText для txt, оба дают PDF и JPG при доступном transformer. Исходный файл создается первым getFile, PDF и JPG — дополнительно. Собственный формат требует Body и регистрации onGetBodyTypeList."
tags: [bitrix, documentgenerator, body, docx, plaintext, formats]
---

# Форматы тел документов и результат

## Описание

Формат исходного файла зависит от класса тела шаблона. Модуль сохраняет
результат обработки в том же формате, а PDF и JPG создает дополнительно.

| Результат | Когда создается | Как получить |
|---|---|---|
| Исходный файл | Во время первого успешного вызова `Document::getFile()` | Ключ `downloadUrl` в данных `Result` |
| PDF | После успешной асинхронной задачи преобразования | Ключ `pdfUrl` в данных повторного вызова `getFile(false)` |
| JPG | После успешной асинхронной задачи преобразования | Ключ `imageUrl` в данных повторного вызова `getFile(false)` |
| Представление для печати | После создания PDF | Ключ `printUrl` в данных `getFile(false)` |

Класс тела определяет, как прочитать шаблон, найти плейсхолдеры, подставить
значения и собрать содержимое документа.

| Класс тела | Расширение | MIME-тип | Производные форматы |
|---|---|---|---|
| `Bitrix\DocumentGenerator\Body\Docx` | `docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` | PDF и JPG |
| `Bitrix\DocumentGenerator\Body\PlainText` | `txt` | `text/plain` | PDF и JPG |

Тип тела хранится в шаблоне. Не выбирайте класс по расширению после создания
документа: шаблон должен быть связан с классом, который обработает содержимое.

Собственный формат требует отдельного класса `Body`. Реализуйте методы
`process()`, `getPlaceholders()`, `getFileExtension()` и `getFileMimeType()`,
затем зарегистрируйте класс обработчиком `onGetBodyTypeList`.

## Границы

- Покрывает: классы тел `Body\Docx` и `Body\PlainText`, их расширения и MIME-типы, производные PDF и JPG, требования к собственному формату `Body`.
- Не покрывает: получение файла через `getFile()` и асинхронное преобразование в PDF и JPG.
- Хранение файлов — `@docs/modules/documentgenerator/files/storage.md`; преобразование — `@docs/modules/documentgenerator/files/pdf-jpg.md`.

## Как выбрать

- Нужен оформленный документ с разметкой — тело `Body\Docx`.
- Нужен простой текст без разметки — тело `Body\PlainText`.
- Нужен собственный формат — свой класс `Body` и обработчик `onGetBodyTypeList`.

## Параметры

- `Body::process()` — обработать содержимое и вернуть `Result`.
- `Body::getPlaceholders()` — получить плейсхолдеры.
- `Body::getFileExtension()` — расширение файла.
- `Body::getFileMimeType()` — MIME-тип.
- `Body::save()` — передать содержимое хранилищу, ожидает `fileName` в `$options`.
- `onGetBodyTypeList` — событие реестра тел.

## Пример

```php
$result = $document->getFile(false);

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$downloadUrl = $result->getData()['downloadUrl'];
```

## Антипаттерны

### ❌ Определение тела по расширению файла
**Почему плохо:** класс тела хранится в `BODY_TYPE` шаблона. Угадывание по расширению ломается при замене файла и для собственных форматов.
**Как надо:** задавать класс тела при создании шаблона и проверять его через `getBodyType()`.

### ❌ Реализация только абстрактных методов для нового формата
**Почему плохо:** конструктор получает содержимое шаблона, `process()` должен вернуть `Result`, а `save()` ожидает `fileName`. Без этих требований формат не подключится.
**Как надо:** сверять контракт с `Registry\Body` установленной версии модуля.

## Чек-лист

- [ ] Для шаблона задан класс тела `Body`, а не выбран по расширению файла?
- [ ] Для нового формата реализованы `process()`, `getPlaceholders()`, `getFileExtension()` и `getFileMimeType()`?
- [ ] PDF и JPG запрашиваются повторным `getFile(false)` после преобразования?
- [ ] Проверяется `Result::isSuccess()` перед чтением `downloadUrl`?
- [ ] Класс тела зарегистрирован через `onGetBodyTypeList`, если формат собственный?

## Связанные разделы

- @docs/modules/documentgenerator/files/storage.md — хранение файлов.
- @docs/modules/documentgenerator/files/pdf-jpg.md — преобразование.
- @docs/modules/documentgenerator/events/extension-events.md — реестр тел.
- @docs/modules/documentgenerator/templates/template-model.md — `BODY_TYPE`.
