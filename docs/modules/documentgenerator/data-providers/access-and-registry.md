---
title: "Доступ к данным и регистрация провайдера"
description: "Проверка hasAccess, DataProviderManager::checkDataProviderAccess, регистрация через onGetDataProviderList и региональные фразы."
ai_summary: "Базовый DataProvider::hasAccess не разрешает чтение корневого объекта — переопределите его. checkDataProviderAccess кеширует результат для пары провайдер-пользователь и при userId=0 не проверяет. Провайдер регистрируют событием onGetDataProviderList с ключами NAME, CLASS, MODULE."
tags: [bitrix, documentgenerator, dataprovider, access, registry, langphrases]
---

# Доступ к данным и регистрация провайдера

## Описание

Базовый `DataProvider::hasAccess()` не разрешает чтение корневого объекта.
Собственный корневой провайдер должен переопределить этот метод и проверить
права на исходный объект для переданного идентификатора пользователя.

Для вложенного провайдера базовая реализация делегирует проверку родительскому,
если дочерний объект загружен. Переопределите её, когда у связанного объекта есть
собственная модель доступа.

Метод `DataProviderManager::checkDataProviderAccess()` кеширует результат для
пары «провайдер — пользователь». Если идентификатор не задан или равен `0`,
менеджер берет его из `Driver`. Проверка пропускается только тогда, когда
итоговый идентификатор равен `0`. В пользовательском сценарии передавайте
положительный идентификатор.

Чтобы провайдер появился в списке доступных классов, зарегистрируйте обработчик
события `documentgenerator:onGetDataProviderList`. Обработчик возвращает массив,
где ключ — имя класса, а описание содержит название, класс и идентификатор модуля.
Реестр принимает только класс, наследующий `DataProvider` и реализующий
`Nameable`.

Провайдер может возвращать текст, зависящий от региона шаблона. Для этого
переопределите `getLangPhrasesPath()` и верните каталог с файлами
`phrase_<регион>.php`.

## Границы

- Покрывает: `hasAccess()`, `checkDataProviderAccess()`, регистрацию через `onGetDataProviderList` и `getLangPhrasesPath()`.
- Не покрывает: реализацию провайдера и общее дерево провайдеров.
- Смежное — `@docs/modules/documentgenerator/data-providers/custom-provider.md`; `@docs/modules/documentgenerator/data-providers/provider-tree.md`.

## Как выбрать

- Провайдер корневой — переопределите `hasAccess()` для исходного объекта.
- У вложенного объекта своя модель доступа — тоже переопределите `hasAccess()`.
- Нужно добавить класс в список — регистрируйте `onGetDataProviderList`.

## Параметры

- `hasAccess($userId): bool` — проверка прав на исходный объект.
- `checkDataProviderAccess($provider, $userId)` — проверка с кешем.
- `onGetDataProviderList` — событие реестра провайдеров.
- `NAME`, `CLASS`, `MODULE` — обязательные ключи описания.
- `getLangPhrasesPath()` — каталог региональных фраз.
- `getLangPhraseValue($provider, $code)` — фраза по коду.

## Пример

```php
public function hasAccess($userId): bool
{
    return $this->isLoaded()
        && OrderAccess::canRead((int)$this->getSource(), (int)$userId);
}
```

```php
use Bitrix\Main\EventManager;

$eventManager = EventManager::getInstance();
$eventManager->registerEventHandler(
    'documentgenerator',
    'onGetDataProviderList',
    'mycompany.orders',
    DocumentGeneratorHandlers::class,
    'getDataProviders'
);
```

## Антипаттерны

### ❌ Проверка через `checkProviderName()` без пользователя
**Почему плохо:** метод подтверждает наследование класса, но не регистрацию и не права на конкретный объект.
**Как надо:** вызывать `checkDataProviderAccess()` с положительным `$userId` перед чтением данных.

### ❌ Регистрация обработчика без снятия при удалении модуля
**Почему плохо:** после удаления модуля событие ссылается на отсутствующий класс.
**Как надо:** снимать тот же обработчик с теми же аргументами при удалении.

## Чек-лист

- [ ] Корневой провайдер переопределяет `hasAccess()` для исходного объекта?
- [ ] `checkDataProviderAccess()` вызывается с положительным `$userId`?
- [ ] Обработчик `onGetDataProviderList` возвращает `NAME`, `CLASS`, `MODULE`?
- [ ] Класс наследует `DataProvider` и реализует `Nameable`?
- [ ] Обработчик события снимается при удалении модуля?

## Связанные разделы

- @docs/modules/documentgenerator/data-providers/custom-provider.md — реализация провайдера.
- @docs/modules/documentgenerator/events/extension-events.md — реестры классов.
- @docs/modules/documentgenerator/permissions/model.md — разрешения модуля.
- @docs/modules/documentgenerator/data-providers/provider-tree.md — дерево провайдеров.
