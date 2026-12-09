# Аудит пересечений в корпусе

Служебный отчёт. Не входит в документацию и не читается агентом.

## Метод

`tools/find_overlaps.py`: TF-IDF по словам тела документа, косинусная близость, кандидаты через общий словарь редких термов. 1200 документов, 364 520 пар-кандидатов, 99 пар выше порога 0.45. Дополнительно — поиск одинаковых и вложенных `title`.

Важно: высокая близость сама по себе не означает дубль. Настоящие близнецы отличаются от пары «обзор + деталь» только по смыслу, поэтому ниже пары разобраны по группам.

## Группа 1. Слить (реальные дубли)

| Пара | Близость | Действие |
|---|---|---|
| `get-started/modules/structure.md` ↔ `modules/architecture/files.md` | 0.57, **одинаковый title** | Оставить `modules/architecture/files.md`, из `get-started` сделать ссылку-заглушку или удалить и поправить входящие ссылки |
| `database/postgresql/distribution-versions.md` ↔ `postgresql/module-support.md` | **0.81** | Обе таблицы про поддержку модулей при миграции. Слить в `module-support.md` |
| `database/sql-tracker.md` ↔ `advanced/debug/sql-tracker.md` | ниже порога | Один класс `SqlTracker`, две статьи. Оставить `database/sql-tracker.md` |
| `orm/entity-relations.md` ↔ `orm/entity-relations/overview.md` | 0.53 | Концептуальный обзор уже содержит `## Как выбрать`; отдельный decision-док дублирует. Оставить `overview.md` |

Итого: 4 слияния, минус 3–4 файла.

## Группа 2. Оставить, но проверить границы

Пересечение по теме есть, но фокус разный. `## Границы` уже разводит их между собой, поэтому сливать не обязательно — достаточно убедиться, что ссылки взаимные.

- `catalog/architecture/availability.md` ↔ `catalog/prices/availability-stock.md` (0.64) — расчёт `AVAILABLE` против обновления `QUANTITY`.
- `catalog/architecture/vat-measures.md` ↔ `catalog/settings/vat.md` (0.60) и `catalog/settings/measures.md` (0.58) — архитектурный обзор накрывает обе настройки.
- `catalog/architecture/store-documents.md` ↔ `catalog/inventory/documents.md` (0.54) — ORM-модель против `CCatalogDocs`.
- `database/configuration/redis-connections.md` ↔ `database/nosql/redis.md` (0.53); та же пара для Memcached (0.52).
- `search/components/suggest-input.md` ↔ `search/quality/suggestions.md` (0.54) — компонент против `CSearchSuggest`.
- `sale/delivery/custom-restriction.md` ↔ `sale/payments/custom-restriction.md` (0.60) — **не дубль**: разные базовые классы (`Delivery\Restrictions\Base` и `Services\Base\Restriction`) и разные события регистрации.
- `orm/collections/collection-collect-values.md` ↔ `orm/objects/object-collect-values.md` (0.59) — симметричные методы разных классов.

## Группа 3. Легитимные пары «обзор + деталь»

Не трогать. Это осознанное разбиение, а не дублирование.

- `ui/system/`: `counter.md` + `counter-php.md`, `alert.md` + `alert-control.md`, `skeleton.md` + `skeleton-vue.md`.
- `ui/a11y/`: `input-modality-tracker.md` + `-checks` + `-attach`, `live-announcer.md` + `-instance`, `interactivity-checker.md` + `-state` + `-focus`.
- `sale/discounts/rule-create.md` + `rule-examples.md`; `crm/items/convert-lead.md` + `-scenarios`; `documentgenerator/create-and-save.md` + `first-document.md`.

## Группа 4. Decision-документы

После появления `## Как выбрать` в каждом документе отдельные «как выбрать» стали частично избыточными. Проверено: таких документов 12.

Оправданы 11 из них — решение принимается на уровне модуля и охватывает много документов (`catalog/api-choice.md`, `sale/api-choice/*`, `crm/overview/choose-api.md`, `search/when-to-use.md`, `highloadblocks/when-to-use.md`).

Избыточен `orm/entity-relations.md`: решение входит в `entity-relations/overview.md`. Уходит в группу 1.

## Вывод

Корпус не «разъехался»: 99 близких пар — это в основном обзоры и платформенные варианты. Реальной уборки требуют 4 пары. Массовое слияние не рекомендуется: оно ломает 3 710 внутренних ссылок ради экономии нескольких файлов.
