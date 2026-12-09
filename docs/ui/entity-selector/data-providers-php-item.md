---
title: "PHP-классы Item, Tab и Entity"
description: "Серверные классы ui.entity-selector: Item с title и badges, Tab с заголовком и футером, Entity::create с провайдером и фильтрами."
ai_summary: "Bitrix\\UI\\EntitySelector\\Item — серверное представление элемента: id, entityId, title, subtitle, avatar, badges, tabs и customData. Tab описывает вкладку: title, icon, itemOrder, stub, header и footer. Entity::create создает тип объекта по массиву настроек и связывает его с провайдером и фильтрами."
tags: [bitrix, ui, entity-selector, providers, php, item, tab, entity]
---

# PHP-классы Item, Tab и Entity

## Описание

Провайдер создает серверные объекты `Item`, `Tab` и `Entity` и передает их в `Dialog`. Эти классы повторяют структуру JavaScript-настроек, но существуют на стороне PHP и сериализуются в клиентское представление.

`Entity::create()` создает тип объекта по массиву настроек. Сервер связывает его с провайдером и фильтрами.

## Границы

- Покрывает: серверные `Item`, `Tab` и `Entity` — поля элемента, `Entity::create()`, `addBadges()`, `addTab()`, `addChild()`, `setCustomData()`.
- Не покрывает: провайдер, серверный `Dialog` и клиентские JS-классы `Item` и `Tab`.
- Смежное — `@docs/ui/entity-selector/data-providers-provider.md`: провайдер.
- Смежное — `@docs/ui/entity-selector/dialog-item-options.md`: клиентские параметры элемента.

## Параметры

**Item**

| Метод | Что делает |
| --- | --- |
| `getId()` / `getEntityId()` / `getEntityType()` | Идентификация элемента |
| `setEntityType(string $type)` | Задает тип элемента внутри объекта |
| `getTitle()` / `setTitle($title)` | Заголовок |
| `getSubtitle()` / `setSubtitle($subtitle)` | Подзаголовок |
| `getSupertitle()` / `setSupertitle($supertitle)` | Текст над заголовком |
| `getCaption()` / `setCaption($caption)` | Подпись |
| `setCaptionOptions(array $captionOptions)` / `getCaptionOptions()` | Параметры подписи |
| `getAvatar()` / `setAvatar(?string $avatar)` | Аватар |
| `setAvatarOptions(array $avatarOptions)` / `getAvatarOptions()` | Параметры аватара |
| `getTextColor()` / `setTextColor(?string $textColor)` | Цвет текста |
| `getLink()` / `setLink(?string $link)` | Ссылка |
| `getBadges()` / `addBadges(array $badges)` / `setBadges(array $badges)` | Бейджи |
| `getTabs()` / `addTab($tabId)` | Вкладки элемента |
| `getChildren()` / `addChildren(array $children)` / `addChild(Item $item)` | Дочерние элементы |
| `setNodeOptions(array $nodeOptions)` / `getNodeOptions()` | Параметры DOM-узла |
| `setTagOptions(array $nodeOptions)` / `getTagOptions()` | Параметры тега |
| `isSelected()` / `setSelected(bool $flag = true)` | Выбранное состояние |
| `isSearchable()` / `setSearchable(bool $flag = true)` | Участие в поиске |
| `isSaveable()` / `setSaveable(bool $flag = true)` | Сохранение в недавних |
| `isDeselectable()` / `setDeselectable(bool $flag = true)` | Возможность снять выбор |
| `isHidden()` / `setHidden(bool $flag = true)` | Видимость |
| `isLocked()` / `setLocked(bool $flag = true)` | Блокировка |
| `setCustomData(array $customData)` / `getCustomData()` | Пользовательские данные |
| `setSort(?int $sort)` / `getSort()` | Сортировка |
| `setDialog(Dialog $dialog)` / `getDialog()` | Привязка к серверному диалогу |
| `toArray()` | Массив для передачи на клиент |

**Tab**

| Метод | Что делает |
| --- | --- |
| `getId()` / `getTitle()` / `setTitle($title)` | Идентификатор и название |
| `getIcon()` / `setIcon(array $icon)` | Иконка |
| `getTextColor()` / `setTextColor(array $textColor)` | Цвет текста |
| `getBgColor()` / `setBgColor(array $bgColor)` | Цвет фона |
| `setVisible(bool $flag)` / `isVisible()` | Видимость вкладки |
| `setItemOrder(array $order)` / `getItemOrder()` | Сортировка элементов |
| `setItemMaxDepth(int $depth)` / `getItemMaxDepth()` | Глубина вложенности |
| `setStub($stub)` / `getStub()` / `setStubOptions(array $options)` / `getStubOptions()` | Заглушка |
| `setHeader(string $header, array $options = [])` / `getHeader()` | Заголовок |
| `setFooter(string $footer, array $options = [])` / `getFooter()` | Футер |
| `enableDefaultHeader()` / `disableDefaultHeader()` / `canShowDefaultHeader()` | Стандартный заголовок |
| `enableDefaultFooter()` / `disableDefaultFooter()` / `canShowDefaultFooter()` | Стандартный футер |
| `setShowAvatars(bool $flag)` / `getShowAvatars()` | Показ аватаров |

**Entity**

| Метод | Что делает |
| --- | --- |
| `Entity::create(array $entityOptions)` | Создает тип объекта по настройкам |
| `getId()` / `getOptions()` | Идентификатор и параметры провайдера |
| `getProvider()` / `setProvider(BaseProvider $provider)` | Провайдер типа объекта |
| `getSubstituteEntityId()` | Идентификатор типа-замены |
| `getFilters()` / `addFilter(BaseFilter $filter)` | Фильтры |
| `isSearchable()` / `setSearchable(bool $flag = true)` | Участие в поиске |
| `hasDynamicSearch()` / `setDynamicSearch(bool $flag = true)` | Серверный поиск |
| `hasDynamicLoad()` / `setDynamicLoad(bool $flag = true)` | Серверная загрузка |
| `shouldFillRecentItems()` | Заполнение недавних |

## Пример

```php
$dialog->addItem(new Item([
    'id' => 1,
    'entityId' => 'project',
    'title' => 'Проект внедрения',
    'subtitle' => 'Запуск в этом квартале',
    'tabs' => 'projects',
    'badges' => [
        ['title' => 'Новый'],
    ],
]));
```

## Антипаттерны

### ❌ `setSelected(true)` вместо `preselectedItems`
```php
// ПЛОХО: выбранное состояние не восстановится при следующей загрузке формы
$item->setSelected(true);
```
**Почему плохо:** сохраненные значения формы должны приходить через `getPreselectedItems()` и `preselectedItems`, иначе выбор не связан с данными записи.
**Как надо:** возвращать элементы из `getPreselectedItems()`.

### ❌ `addChild()` без `entityId` у дочернего элемента

```php
$parent->addChild(new Item(['id' => 2, 'title' => 'Дочерний']));
```
**Почему плохо:** дочерний элемент не идентифицируется и не связывается с типом объекта.
**Как надо:** создавать дочерние `Item` с `id` и `entityId`.

## Чек-лист

- [ ] Каждый `Item` создается с `id` и `entityId`?
- [ ] Дочерние элементы передаются через `addChild()` с `id` и `entityId`?
- [ ] Вкладки элемента созданы через `Tab` и зарегистрированы в диалоге?
- [ ] Выбранные значения приходят из `getPreselectedItems()`, а не из `setSelected(true)`?
- [ ] `customData` не заменяет обязательную идентификацию элемента?

## Связанные разделы

- @docs/ui/entity-selector/data-providers-provider.md — провайдер.
- @docs/ui/entity-selector/data-providers-php-dialog.md — серверный `Dialog`.
- @docs/ui/entity-selector/dialog-item-options.md — клиентские параметры элемента.
