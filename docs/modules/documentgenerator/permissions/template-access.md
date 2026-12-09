---
title: "Доступ к шаблонам: изменение и генерация"
description: "canModifyTemplate, getFilterForTemplateList, canCreateDocumentOnTemplate и коды доступа TemplateUserTable."
ai_summary: "Для шаблона действуют два ограничения: область изменения и коды доступа. canModifyTemplate учитывает автора, getFilterForTemplateList строит ORM-фильтр по CREATED_BY, canCreateDocumentOnTemplate объединяет право на документы и доступ к шаблону. Код UA открывает шаблон всем."
tags: [bitrix, documentgenerator, permissions, template, access, filter]
---

# Доступ к шаблонам: изменение и генерация

## Описание

Для шаблона действуют два разных ограничения: область изменения определяет,
какие шаблоны пользователь может редактировать, а привязанные к шаблону коды
доступа определяют, может ли пользователь создать по нему документ. Не заменяйте
одну проверку другой: пользователь может иметь право изменять собственные
шаблоны, но не получить конкретный шаблон для генерации по его кодам доступа.

Метод `canModifyTemplate()` учитывает общий уровень изменения шаблонов и автора
конкретного шаблона. Уровни `PERMISSION_SELF`, `PERMISSION_DEPARTMENT` и
`PERMISSION_ANY` задают область: собственные шаблоны, шаблоны пользователя и
сотрудников его подразделений или любые шаблоны.

Метод `getFilterForTemplateList()` возвращает ORM-фильтр по полю `CREATED_BY`.
Применяйте его к списку шаблонов, который пользователь сможет изменять. Если
пользователь не может изменять шаблоны, фильтр не должен возвращать доступные
записи.

Шаблон связывается с пользователями, группами и подразделениями через коды
доступа. Константа `TemplateUserTable::ALL_USERS` содержит системный код `UA`.
Запись с таким кодом делает шаблон доступным всем пользователям. Метод
`canCreateDocumentOnTemplate()` объединяет право изменять документы и доступ
пользователя к шаблону. Для текущего администратора метод возвращает `true`
без проверки кодов доступа.

## Границы

- Покрывает: `canModifyTemplate()`, `getFilterForTemplateList()`, `canCreateDocumentOnTemplate()`, коды доступа `TemplateUserTable` и `ALL_USERS`.
- Не покрывает: общую модель разрешений и проверку доступа к документам.
- Модель разрешений — `@docs/modules/documentgenerator/permissions/model.md`; документы — `@docs/modules/documentgenerator/permissions/documents.md`.

## Параметры

- `canModifyTemplate(int $templateId): bool`.
- `getFilterForTemplateList(): array` — ORM-фильтр по `CREATED_BY`.
- `canCreateDocumentOnTemplate(int $templateId): bool`.
- `TemplateTable::getListByClassName($providerClass, $userId)` — активные шаблоны провайдера с фильтром по кодам доступа.
- `TemplateUserTable::ALL_USERS` — код `UA`.

## Пример

```php
use Bitrix\DocumentGenerator\Model\TemplateTable;

$filter = array_merge(
    $permissions->getFilterForTemplateList(),
    ['=IS_DELETED' => 'N']
);

$templates = TemplateTable::getList([
    'select' => ['ID', 'NAME', 'CREATED_BY'],
    'filter' => $filter,
    'order' => ['SORT' => 'ASC', 'ID' => 'ASC'],
]);
```

```php
if (!$permissions->canCreateDocumentOnTemplate($templateId))
{
    throw new \RuntimeException('Нет права создать документ по шаблону');
}
```

## Антипаттерны

### ❌ Проверка только `canModifyTemplates()`
**Почему плохо:** общая проверка не учитывает область «свои» или «своего отдела». Пользователь увидит чужие шаблоны.
**Как надо:** всегда добавлять `getFilterForTemplateList()` в ORM-запрос списка.

### ❌ Проверка кодов доступа только на клиенте
**Почему плохо:** параметры запроса можно подменить, а выбор шаблона влияет на данные документа.
**Как надо:** вызывать `canCreateDocumentOnTemplate()` на сервере перед генерацией.

### ❌ Ограничение выбора шаблонов для администратора только через API
**Почему плохо:** администратор проходит проверку без учета кодов доступа шаблона.
**Как надо:** если правило приложения строже, проверять привязку шаблона отдельно.

## Чек-лист

- [ ] `getFilterForTemplateList()` добавлен в ORM-запрос списка шаблонов?
- [ ] `canCreateDocumentOnTemplate()` вызывается на сервере перед генерацией?
- [ ] Область «свои» или «своего отдела» учтена, а не только `canModifyTemplates()`?
- [ ] Коды доступа шаблона проверяются отдельно от права изменять шаблоны?
- [ ] Для администратора учтено, что проверка кодов доступа обходится?

## Связанные разделы

- @docs/modules/documentgenerator/permissions/model.md — модель разрешений.
- @docs/modules/documentgenerator/permissions/documents.md — безопасная генерация.
- @docs/modules/documentgenerator/templates/template-model.md — свойства шаблона.
- @docs/modules/documentgenerator/components/authorized-component.md — вывод в интерфейсе.
