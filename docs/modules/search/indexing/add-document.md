---
title: "Добавление документа в индекс: CSearch::Index()"
description: "Параметры CSearch::Index(), коды возврата, порядок вызова после сохранения объекта и пример построителя поискового документа."
ai_summary: "Index() принимает MODULE_ID, ITEM_ID, поля документа, bOverWrite и SEARCH_SESS_ID. Возвращает внутренний идентификатор, 0 при пустом списке сайтов или пустых TITLE и BODY, false при неудаче. Вызывайте метод после фиксации изменений источника."
tags: [bitrix, search, indexing, csearch, index]
---

# Добавление документа в индекс: CSearch::Index()

## Описание

Вызывайте `CSearch::Index()` после успешного сохранения исходного объекта. Если проект использует транзакцию, сначала зафиксируйте изменения: такой порядок не оставит в индексе документ после отката исходных данных.

Метод возвращает внутренний идентификатор записи при успешной индексации. Значение `false` означает, что новую запись добавить не удалось. Значение `0` возвращается при пустом списке сайтов или одновременно пустых `TITLE` и `BODY`. Новый документ с пустыми `TITLE` и `BODY` не сохранится, а существующий будет удален.

Одиночная и полная индексация должны формировать одинаковый набор полей. Вынесите преобразование исходного объекта в отдельный класс и вызывайте его во всех сценариях.

## Границы

- Покрывает: `CSearch::Index()` — параметры `$MODULE_ID`, `$ITEM_ID`, `$arFields`, `$bOverWrite`, `$SEARCH_SESS_ID` и коды возврата.
- Не покрывает: подготовку полей документа, повторную индексацию и проверку результата.
- Подготовка полей — `@docs/modules/search/indexing/prepare-document.md`; проверка — `@docs/modules/search/indexing/verify-document.md`.

## Как выбрать

- Если документ новый или изменились текст, теги и дата — вызвать `CSearch::Index()`.
- Если дата не изменилась, но текст или теги новые — передать `$bOverWrite = true`.

## Параметры

| Параметр | Тип | Обязательность и значение по умолчанию | Назначение |
|---|---|---|---|
| `$MODULE_ID` | `string` | Обязательный | Идентификатор модуля-источника |
| `$ITEM_ID` | `string` | Обязательный | Стабильный идентификатор документа |
| `$arFields` | `array` | Обязательный | Поля поискового документа |
| `$bOverWrite` | `bool` | Необязательный, `false` | Управляет принудительной обработкой текста: `false` позволяет пропустить обработку, если дата не изменилась |
| `$SEARCH_SESS_ID` | `string` | Необязательный, пустая строка | Связывает запись с сеансом полной переиндексации |

## Пример

`SearchDocumentBuilder` очищает HTML и готовит единый массив. Функция `indexHelpArticle()` отделяет поле `ID` и передает остальные данные в `CSearch::Index()`.

```php
namespace Vendor\Docs\Search;

use Bitrix\Main\Loader;

final class SearchDocumentBuilder
{
    public static function build(array $document): array
    {
        $requiredFields = [
            'ID',
            'TITLE',
            'HTML',
            'CHANGED_AT',
            'SITE_URLS',
            'PERMISSION_CODES',
        ];
        foreach ($requiredFields as $field)
        {
            if (!array_key_exists($field, $document))
            {
                throw new \InvalidArgumentException(
                    'Не заполнено обязательное поле ' . $field
                );
            }
        }

        // Удалить HTML-разметку и проверить, что для поиска остался текст
        $body = \CSearch::KillTags((string)$document['HTML']);
        if (
            (string)$document['ID'] === ''
            || (string)$document['TITLE'] === ''
            || $body === ''
            || (string)$document['CHANGED_AT'] === ''
            || !is_array($document['SITE_URLS'])
            || $document['SITE_URLS'] === []
            || !is_array($document['PERMISSION_CODES'])
        )
        {
            throw new \InvalidArgumentException(
                'Не заполнены обязательные данные документа'
            );
        }

        return [
            'ID' => (string)$document['ID'],
            'DATE_CHANGE' => (string)$document['CHANGED_AT'],
            'DATE_FROM' => false,
            'DATE_TO' => false,
            'TITLE' => (string)$document['TITLE'],
            'BODY' => $body,
            'TAGS' => (string)($document['TAGS'] ?? ''),
            'SITE_ID' => $document['SITE_URLS'],
            'PERMISSIONS' => $document['PERMISSION_CODES'],
            'URL' => (string)($document['URL'] ?? ''),
            'PARAM1' => 'article',
            'PARAM2' => (string)($document['SECTION_ID'] ?? ''),
            'PARAMS' => [],
            'CUSTOM_RANK' => 0,
        ];
    }
}

function indexHelpArticle(array $document): int
{
    if (!Loader::includeModule('search'))
    {
        throw new \RuntimeException('Модуль search не установлен');
    }

    $searchDocument = SearchDocumentBuilder::build($document);
    $documentId = $searchDocument['ID'];
    unset($searchDocument['ID']);

    // Пустые права нужно очистить отдельно, в том числе при повторном запуске
    if ($searchDocument['PERMISSIONS'] === [])
    {
        \CSearch::ChangePermission('vendor.docs', [], $documentId);
    }

    $indexId = \CSearch::Index(
        'vendor.docs',
        $documentId,
        $searchDocument,
        true
    );

    if ((int)$indexId <= 0)
    {
        throw new \RuntimeException('Не удалось добавить документ в поисковый индекс');
    }

    return (int)$indexId;
}
```

## Антипаттерны

### ❌ Индексация до фиксации транзакции источника
**Почему плохо:** при откате исходных данных в индексе останется документ, которого нет в источнике.
**Как надо:** вызывать `CSearch::Index()` после успешного сохранения объекта.

### ❌ Формирование `CHANGED_AT` по времени запуска задания
**Почему плохо:** дата перестает отражать изменение объекта, ломает сортировку и повторную индексацию с `$bOverWrite = false`.
**Как надо:** брать дату изменения исходного объекта.

### ❌ Игнорирование кода возврата `0`
**Почему плохо:** пустые `TITLE` и `BODY` или пустой список сайтов выглядят как успешная индексация, но запись не создается.
**Как надо:** проверять положительный идентификатор и состав обязательных полей до вызова.

## Чек-лист

- [ ] `CSearch::Index()` вызывается после фиксации изменений источника?
- [ ] Результат проверяется на положительный идентификатор, а не только на `false`?
- [ ] `CHANGED_AT` берётся из даты изменения исходного объекта?
- [ ] Пустые `PERMISSIONS` очищаются отдельным вызовом `ChangePermission()`?
- [ ] Одиночная и полная индексация собирают документ одним построителем?

## Связанные разделы

- @docs/modules/search/indexing/prepare-document.md — подготовка полей.
- @docs/modules/search/indexing/update-document.md — повторная индексация.
- @docs/modules/search/indexing/verify-document.md — проверка результата.
