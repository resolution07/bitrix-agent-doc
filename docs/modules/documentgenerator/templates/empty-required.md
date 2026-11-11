---
title: "Пустые и обязательные поля шаблона"
description: "Поведение пустых значений, проверка обязательных полей через checkFields и удаление строк при HIDE_ROW."
ai_summary: "Пустой текстовый плейсхолдер заменяется пустой строкой. Поле с REQUIRED=Y попадает в результат checkFields() и вызывает ошибку при обработке. IMAGE и STAMP с пустым значением удаляют фигуру, HIDE_ROW удаляет строку или абзац."
tags: [bitrix, documentgenerator, required, checkfields, empty, hiderow]
---

# Пустые и обязательные поля шаблона

## Описание

Результат для пустого значения зависит от настройки и типа поля:

| Условие | Результат |
|---|---|
| Плейсхолдер отсутствует в рассчитанных значениях | `Body` заменяет его пустой строкой |
| Значение текстового плейсхолдера равно `null` или пустой строке | В документ попадает пустая строка |
| Поле имеет `REQUIRED=Y` и возвращает пустое значение | `Document::checkFields()` включает поле в результат, обработка добавляет ошибку `No value for required placeholder ...` |
| Множественное поле не содержит подходящих элементов | `Value\Multiple` возвращает пустую строку |
| Поле типа `IMAGE` или `STAMP` содержит пустое значение либо один пробел | `Body\Docx` удаляет изображение-заглушку |
| Изображение, печать или множественное поле содержит `null` или пустую строку и имеет `HIDE_ROW=Y` | `Body\Docx` удаляет строку таблицы или ближайший абзац |

Проверьте обязательные значения без сохранения файла. Передайте в
`Document::createByTemplate()` идентификатор или объект того типа, который
ожидает основной провайдер.

Пустой массив `$emptyRequiredFields` означает, что метод не нашел пропущенных
обязательных значений. После проверки выполните пробную генерацию.

## Параметры

- `REQUIRED` — `Y` включает проверку заполнения, `N` отключает.
- `HIDE_ROW` — `Y` разрешает удалить строку или абзац при пустом значении.
- `checkFields(bool $requiredOnly = true)` — массив пустых полей.
- `checkFields(false)` — дополнительно возвращает плейсхолдеры без рассчитанного значения.

## Пример

```php
use Bitrix\DocumentGenerator\Document;

$sourceId = 25;
$document = Document::createByTemplate($template, $sourceId);
if ($document === null)
{
    throw new \RuntimeException('Не удалось создать объект документа');
}

$emptyRequiredFields = $document->checkFields();
foreach ($emptyRequiredFields as $placeholder => $field)
{
    $title = $field['TITLE'] ?? $placeholder;
    echo $placeholder . ': ' . $title . PHP_EOL;
}
```

## Антипаттерны

### ❌ Проверка только `checkFields()` перед публикацией
**Почему плохо:** метод не проверяет обработку тела, запись в хранилище и преобразование. Ошибка может возникнуть позже.
**Как надо:** после проверки полей выполнить пробную генерацию и обработать `Result`.

### ❌ `REQUIRED=Y` для поля, у которого нет источника данных
**Почему плохо:** проверка всегда будет возвращать ошибку, а документ не сформируется.
**Как надо:** описать поле в провайдере или снять обязательность.

## Связанные разделы

- @docs/modules/documentgenerator/documents/create-and-save.md — создание и сохранение.
- @docs/modules/documentgenerator/templates/repeat-blocks.md — изображения и печати.
- @docs/modules/documentgenerator/data-providers/describing-fields.md — `REQUIRED` и `HIDE_ROW`.
- @docs/modules/documentgenerator/documents/result-data.md — данные результата.
