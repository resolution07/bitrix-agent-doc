---
title: "События добавления, обновления и удаления документа"
description: "Порядок OnAfterIndexAdd, OnBeforeIndexUpdate и OnBeforeIndexDelete внутри CSearch::Index(), а также события полной переиндексации."
ai_summary: "Index() выбирает ветку после BeforeIndex по наличию пары MODULE_ID и ITEM_ID. OnAfterIndexAdd срабатывает до сохранения прав, сайтов, параметров и тегов. OnBeforeIndexUpdate не вызывается при совпадении даты и bOverWrite=false. Глобальная очистка не вызывает OnBeforeIndexDelete для каждого документа."
tags: [bitrix, search, events, index, reindex]
---

# События добавления, обновления и удаления документа

## Описание

Метод `CSearch::Index()` выбирает ветку после `BeforeIndex`. Состав событий зависит от того, существует ли документ с той же парой `MODULE_ID` и `ITEM_ID`.

События `OnBeforeIndexUpdate`, `OnAfterIndexAdd` и `OnBeforeIndexDelete` подходят для наблюдения за изменениями индекса. Они не позволяют заменить поля или отменить операцию через возвращаемое значение. Не связывайте обработчик удаления с форматом строки `$where`: модуль передает условие с внутренним идентификатором, но этот формат относится к устройству модуля.

```text
CSearch::Index()
    |
    v
BeforeIndex
    |
    +-- новый документ --> добавить основную запись
    |                           |
    |                           v
    |                    OnAfterIndexAdd
    |                           |
    |                           v
    |                 сохранить права, сайты,
    |                 параметры, заголовок и теги
    |
    +-- существующий документ
            |
            +-- TITLE и BODY пусты --> OnBeforeIndexDelete --> удалить
            |
            +-- обновить переданные сайты и параметры,
            |   применить непустой набор прав
            |
            +-- дата не изменилась и bOverWrite = false
            |       --> обновить метку сеанса и завершить
            |
            +-- дата изменилась или bOverWrite = true
                                        |
                                        v
                                обновить заголовок и теги
                                        |
                                        v
                                OnBeforeIndexUpdate
                                        |
                                        v
                                обновить основную запись
```

## Границы

- Покрывает: события `OnAfterIndexAdd`, `OnBeforeIndexUpdate`, `OnBeforeIndexDelete` и `OnBeforeFullReindexClear` внутри `CSearch::Index()` и полной очистки.
- Не покрывает: изменение полей документа до индексации и виды проходов переиндексации.
- `BeforeIndex` — `@docs/modules/search/events/before-index.md`; виды проходов — `@docs/modules/search/maintenance/reindexing-scope.md`.

## Как выбрать

- Если нужно подготовить состояние перед глобальной очисткой — `OnBeforeFullReindexClear`.
- Если нужна реакция на удаление при модульной переиндексации — `OnBeforeIndexDelete`.

## Параметры

- `OnAfterIndexAdd($indexId, $fields)` — после добавления основной записи и передачи документа движку, но до сохранения связанных прав, сайтов, параметров, заголовка и тегов.
- `OnBeforeIndexUpdate($indexId, $fields)` — перед обновлением основной записи существующего документа.
- `OnBeforeIndexDelete($where)` — перед удалением существующего документа через методы модуля.
- `OnBeforeFullReindexClear()` — один раз перед глобальной очисткой индекса. Возвращаемое значение не отменяет очистку.

## Пример

Использование `OnBeforeIndexDelete` для записи факта удаления:

```php
namespace Vendor\Docs\Search;

final class SearchIndexEventHandler
{
    public static function beforeDelete(string $where): void
    {
        AddMessage2Log(
            'Удаление документа индекса: ' . $where,
            'search.index'
        );
    }
}
```

Глобальная очистка через `CSearch::ReIndexAll(true, ...)` не вызывает `OnBeforeIndexDelete` для каждого удаляемого документа. Для подготовки связанного состояния используйте `OnBeforeFullReindexClear`. При модульной переиндексации с очисткой событие может сработать для каждой записи.

## Антипаттерны

### ❌ Чтение нового документа в `OnAfterIndexAdd` как готового
**Почему плохо:** права, сайты, параметры, заголовок и теги сохраняются после этого события, поэтому результат будет неполным.
**Как надо:** откладывать полную проверку до завершения `Index()`.

### ❌ Расчет на `OnBeforeIndexDelete` при глобальной очистке
**Почему плохо:** полная очистка не вызывает событие для каждого документа, и подготовка состояния не выполнится.
**Как надо:** использовать `OnBeforeFullReindexClear`.

### ❌ Попытка отменить операцию возвращаемым значением
**Почему плохо:** значения этих событий не используются, и удаление или обновление все равно произойдет.
**Как надо:** управлять операцией до вызова API.

## Чек-лист

- [ ] Обработчик не пытается отменить операцию возвращаемым значением?
- [ ] `OnAfterIndexAdd` не читает документ как полностью сохранённый?
- [ ] При глобальной очистке используется `OnBeforeFullReindexClear`, а не `OnBeforeIndexDelete`?
- [ ] Обработчик удаления не зависит от формата строки `$where`?

## Связанные разделы

- @docs/modules/search/events/before-index.md — `BeforeIndex`.
- @docs/modules/search/architecture/document-lifecycle.md — переходы состояния.
- @docs/modules/search/maintenance/reindexing-scope.md — виды проходов.
