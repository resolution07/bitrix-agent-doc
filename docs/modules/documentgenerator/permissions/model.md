---
title: "Модель разрешений documentgenerator"
description: "UserPermissions, объекты SETTINGS, TEMPLATES, DOCUMENTS, действия VIEW и MODIFY, уровни доступа и роли."
ai_summary: "UserPermissions сопоставляет объект прав, действие и уровень. SETTINGS и DOCUMENTS используют «нет доступа / есть доступ», TEMPLATES — свои, своего отдела или любые. Роль связывает разрешения с кодами доступа, при нескольких ролях применяется максимальный уровень."
tags: [bitrix, documentgenerator, permissions, userpermissions, roles, access]
---

# Модель разрешений documentgenerator

## Описание

Модуль проверяет разрешения на настройки, шаблоны и документы отдельно от
доступа к данным исходного объекта. Используйте `UserPermissions` для разрешений
модуля, а `Document::hasAccess()` и `DataProvider::hasAccess()` — для данных
провайдера.

Для безопасной генерации нужны обе проверки:

```text
разрешение модуля
    -> доступ пользователя к шаблону
        -> доступ провайдера к исходному объекту
            -> обработка и сохранение документа
```

Разрешение на создание документа по шаблону не дает доступ к CRM-элементу,
заказу или другому исходному объекту. И наоборот, доступ к исходным данным
не дает право изменять настройки и шаблоны генератора документов.

| Объект прав | Действие | Доступные уровни | Что контролирует |
|---|---|---|---|
| `SETTINGS` | `MODIFY` | Нет доступа, есть доступ | Изменение настроек модуля |
| `TEMPLATES` | `MODIFY` | Нет доступа, свои, свои и своего отдела, любые | Изменение шаблонов с учетом автора |
| `DOCUMENTS` | `VIEW` | Нет доступа, есть доступ | Просмотр документов |
| `DOCUMENTS` | `MODIFY` | Нет доступа, есть доступ | Создание и изменение документов |

Константы объектов, действий и уровней находятся в `UserPermissions`:
`ENTITY_SETTINGS`, `ENTITY_TEMPLATES`, `ENTITY_DOCUMENTS`, `ACTION_VIEW`,
`ACTION_MODIFY`, `PERMISSION_NONE`, `PERMISSION_SELF`, `PERMISSION_DEPARTMENT`,
`PERMISSION_ALLOW`, `PERMISSION_ANY`.

Роль объединяет разрешения, а код доступа связывает роль с пользователями,
группами или подразделениями. При создании `UserPermissions` модуль получает
коды доступа пользователя и выбирает связанные роли. Если несколько ролей
задают одно действие, применяется максимальный уровень.

## Границы

- Покрывает: `UserPermissions`, объекты `SETTINGS`, `TEMPLATES`, `DOCUMENTS`, действия `VIEW` и `MODIFY`, уровни доступа и роли.
- Не покрывает: проверку доступа к данным провайдера и доступ к отдельному шаблону.
- Доступ к документам — `@docs/modules/documentgenerator/permissions/documents.md`; шаблоны — `@docs/modules/documentgenerator/permissions/template-access.md`.

## Параметры

- `Driver::getUserPermissions(?int $userId)` — объект прав.
- `canModifySettings()` — изменение настроек.
- `canModifyTemplates()` — общая возможность изменять шаблоны.
- `canViewDocuments()` — просмотр, `true` также при праве изменения.
- `canModifyDocuments()` — создание и изменение документов.

## Пример

```php
use Bitrix\DocumentGenerator\Driver;
use Bitrix\Main\Loader;

if (!Loader::includeModule('documentgenerator'))
{
    throw new \RuntimeException('Модуль documentgenerator не установлен');
}

$permissions = Driver::getInstance()->getUserPermissions($userId);

$canModifySettings = $permissions->canModifySettings();
$canModifyTemplates = $permissions->canModifyTemplates();
$canViewDocuments = $permissions->canViewDocuments();
$canModifyDocuments = $permissions->canModifyDocuments();
```

## Антипаттерны

### ❌ Проверка только роли модуля
**Почему плохо:** разрешение на документы не заменяет доступ к исходному объекту. Пользователь увидит чужие данные.
**Как надо:** после `canModifyDocuments()` вызвать `Document::hasAccess()` или включить `setIsCheckAccess(true)`.

### ❌ Изменение записей разрешений напрямую
**Почему плохо:** модуль нормализует карту и заполняет отсутствующие действия значением «Нет доступа». Прямая запись обходит нормализацию.
**Как надо:** настраивать роли через интерфейс прав или контроллер модуля.

## Чек-лист

- [ ] После проверки разрешения модуля вызывается `Document::hasAccess()` или включен `setIsCheckAccess(true)`?
- [ ] Разрешение на документы не подменяет доступ к исходному объекту?
- [ ] Роли и разрешения настраиваются через интерфейс или контроллер модуля, а не прямой записью?
- [ ] Учтено, что при нескольких ролях применяется максимальный уровень?
- [ ] Проверяются операции `MODIFY` для настроек, шаблонов и документов по отдельности?

## Связанные разделы

- @docs/modules/documentgenerator/permissions/template-access.md — доступ к шаблонам.
- @docs/modules/documentgenerator/permissions/documents.md — доступ к документам.
- @docs/modules/documentgenerator/data-providers/access-and-registry.md — проверка провайдера.
- @docs/modules/documentgenerator/events/lifecycle-events.md — точка расширения прав.
