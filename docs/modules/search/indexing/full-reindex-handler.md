---
title: "Обработчик OnReindex для полной переиндексации"
description: "Регистрация обработчика OnReindex в модуле, параметры state, callback и callbackMethod, пошаговая передача документов."
ai_summary: "OnReindex регистрируют в DoInstall() через registerEventHandlerCompatible и удаляют в DoUninstall(). Обработчик получает state, callback и имя метода, передает документы с полем ID и возвращает позицию продолжения или false. Прямой вызов Index() внутри обработчика обходит контроль времени шага."
tags: [bitrix, search, indexing, reindex, events, module]
---

# Обработчик OnReindex для полной переиндексации

## Описание

Одиночные обновления поддерживают индекс во время обычной работы. Обработчик события `OnReindex` восстанавливает документы после очистки индекса, смены поискового движка или запуска полной переиндексации.

Разместите регистрацию в методе `DoInstall()` файла `/local/modules/vendor.docs/install/index.php`. Удалите регистрацию в `DoUninstall()` того же класса. Модуль должен быть зарегистрирован до вызова обработчика, чтобы автозагрузка нашла классы в каталоге `/lib/`.

Для `OnReindex` нужен совместимый обработчик, потому что модуль `search` передает ему три отдельных аргумента.

## Границы

- Покрывает: событие `OnReindex` — регистрацию в `DoInstall()`, параметры `$state`, `$callback`, `$callbackMethod` и пошаговую передачу документов.
- Не покрывает: запуск `ReIndexAll()` и общий построитель поискового документа.
- Запуск и продолжение — `@docs/modules/search/maintenance/run-and-resume.md`; построитель — `@docs/modules/search/indexing/prepare-document.md`.

## Как выбрать

- Если индекс очищен или сменился движок — восстановить документы через `OnReindex`.
- Если объект изменился в обычной работе — вызывать `CSearch::Index()` точечно.

## Параметры

- `$state` — данные текущего шага. Ключ `MODULE` указывает модуль продолжения, `ID` содержит последний обработанный идентификатор, `SITE_ID` может ограничить переиндексацию одним сайтом.
- `$callback` — объект обратного вызова модуля `search`. Добавляет документ и следит за временем шага.
- `$callbackMethod` — имя метода объекта `$callback`.

Передавайте объекту `$callback` массив документа с дополнительным полем `ID`. Объект использует `ID` как `$ITEM_ID`, сам подставляет идентификатор модуля и передает сеанс переиндексации в `CSearch::Index()`. Когда время шага закончилось, объект возвращает `false`: обработчик должен вернуть идентификатор последнего переданного документа.

## Пример

Регистрация при установке модуля:

```php
use Bitrix\Main\EventManager;

class vendor_docs extends \CModule
{
    public $MODULE_ID = 'vendor.docs';

    public function DoInstall()
    {
        RegisterModule($this->MODULE_ID);

        EventManager::getInstance()->registerEventHandlerCompatible(
            'search',
            'OnReindex',
            $this->MODULE_ID,
            '\\Vendor\\Docs\\Search\\IndexManager',
            'onReindex'
        );
    }
}
```

Обработчик читает активные документы ORM-объекта по возрастанию `ID`:

```php
namespace Vendor\Docs\Search;

use Vendor\Docs\DocumentTable;

final class IndexManager
{
    public static function onReindex(
        array $state,
        object $callback,
        string $callbackMethod
    )
    {
        $lastId = 0;
        if (($state['MODULE'] ?? '') === 'vendor.docs')
        {
            $lastId = (int)($state['ID'] ?? 0);
        }

        $siteId = (string)($state['SITE_ID'] ?? '');
        $filter = [
            '=ACTIVE' => 'Y',
            '>ID' => $lastId,
        ];

        if ($siteId !== '')
        {
            $filter['=SITE_ID'] = $siteId;
        }

        $documents = DocumentTable::getList([
            'select' => [
                'ID',
                'SITE_ID',
                'TITLE',
                'BODY',
                'TAGS',
                'TIMESTAMP_X',
                'URL',
                'PERMISSIONS',
                'SECTION_ID',
            ],
            'filter' => $filter,
            'order' => ['ID' => 'ASC'],
            'limit' => 1000,
        ]);

        $processed = 0;
        $lastProcessedId = '';
        while ($document = $documents->fetch())
        {
            $sourceDocument = [
                'ID' => (string)$document['ID'],
                'TITLE' => $document['TITLE'],
                'HTML' => $document['BODY'],
                'TAGS' => $document['TAGS'],
                'CHANGED_AT' => $document['TIMESTAMP_X']->format('d.m.Y H:i:s'),
                'SITE_URLS' => [
                    $document['SITE_ID'] => $document['URL'],
                ],
                'PERMISSION_CODES' => $document['PERMISSIONS'],
                'URL' => $document['URL'],
                'SECTION_ID' => $document['SECTION_ID'],
            ];
            $searchDocument = SearchDocumentBuilder::build($sourceDocument);
            $documentId = $searchDocument['ID'];

            if ($searchDocument['PERMISSIONS'] === [])
            {
                \CSearch::ChangePermission('vendor.docs', [], $documentId);
            }

            $canContinue = call_user_func(
                [$callback, $callbackMethod],
                $searchDocument
            );

            if (!$canContinue)
            {
                return $documentId;
            }

            $processed++;
            $lastProcessedId = $documentId;
        }

        if ($processed === 1000)
        {
            return $lastProcessedId;
        }

        return false;
    }
}
```

## Антипаттерны

### ❌ Прямой вызов `CSearch::Index()` внутри обработчика с `$callback`
**Почему плохо:** вызов обходит контроль времени шага и не передает идентификатор сеанса. После завершения переиндексации модуль может удалить документ без метки текущего сеанса.
**Как надо:** передавать документ через объект `$callback`.

### ❌ Сортировка выборки по нестабильному полю
**Почему плохо:** продолжение по возвращенному значению пропустит или повторит документы.
**Как надо:** сортировать по стабильному уникальному значению и исключать обработанные записи условием `>ID`.

## Чек-лист

- [ ] `OnReindex` зарегистрирован в `DoInstall()` и удалён в `DoUninstall()`?
- [ ] Документ передаётся объекту `$callback`, а не через прямой вызов `CSearch::Index()`?
- [ ] Выборка сортируется по стабильному `ID` и фильтруется условием `>ID`?
- [ ] При `false` от callback обработчик возвращает идентификатор последнего документа?
- [ ] Обработчик возвращает `false` после завершения набора?

## Связанные разделы

- @docs/modules/search/maintenance/run-and-resume.md — запуск `ReIndexAll()` и продолжение.
- @docs/modules/search/indexing/prepare-document.md — общий построитель документа.
- @docs/modules/search/events/index-events.md — события индексации.
