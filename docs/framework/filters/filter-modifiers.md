---
title: "Дополняющие фильтры и подмена ответа"
description: "Модификаторы +prefilters и -prefilters, атрибуты EnablePrefilters и DisablePrefilters, собственный фильтр с onBeforeAction и onAfterAction."
ai_summary: "Модификаторы +prefilters и -prefilters дополняют или сокращают набор по умолчанию; объект передают при добавлении, имя класса — при вычитании. Атрибуты Enable/DisablePrefilters делают то же. Свой фильтр наследует Base и может подменить результат в onAfterAction."
tags: [bitrix, controllers, filters, modifiers, events]
---

# Дополняющие фильтры и подмена ответа

## Описание

Чтобы гибко работать с фильтрами, можно включать и отключать различные фильтры с помощью префиксов `+` и `-` в `configureActions()`. Например, если по умолчанию заданы `Authentication` и `Csrf`, то `+prefilters` с `CloseSession` и `-prefilters` с `Authentication::class` дадут для действия набор из `CloseSession` и `Csrf`.

В случае дополнения фильтров нужно отправлять объект фильтра, а в случае вычитания — имя класса. Это правило легко нарушить: если передать класс в `+prefilters`, фильтр не будет создан, а если объект в `-prefilters`, он не совпадет с существующим.

Аналогично работают атрибуты `EnablePrefilters` и `DisablePrefilters`. Механика дополнения и вычитания для постфильтров использует `+postfilters`, `-postfilters` и атрибуты `EnablePostfilters`, `DisablePostfilters`.

Фильтры добавляют свои ошибки в контроллер. Пример работы с ошибками можно посмотреть в стандартном фильтре `Bitrix\Main\Engine\ActionFilter\HttpMethod::onBeforeAction`.

Фильтр может подменить результат через метод `onAfterAction`. Если вернуть объект `HttpResponse`, он отдается как есть, иначе результат будет обернут в стандартный JSON. Обработчики событий вызываются в методе `Bitrix\Main\Engine\Controller::run`.

## Границы

- Покрывает: модификаторы `+prefilters` и `-prefilters`, атрибуты `EnablePrefilters` и `DisablePrefilters`, постфильтры, подмену результата в `onAfterAction`.
- Не покрывает: набор фильтров по умолчанию и поведение конкретных фильтров доступа.
- Смежное — `@docs/framework/filters/filters-overview.md`, `@docs/framework/filters/security-filters.md`.

## Как выбрать

- Нужно добавить проверку к набору по умолчанию — `+prefilters` с объектом фильтра.
- Нужно убрать фильтр из набора — `-prefilters` с именем класса.
- Нужна подмена готового ответа — `onAfterAction` с параметром `result`.

## Параметры

- `+prefilters` — добавить фильтры к набору по умолчанию, передается объект.
- `-prefilters` — убрать фильтры, передается имя класса.
- `EnablePrefilters` / `DisablePrefilters` — атрибуты-аналоги.
- `onBeforeAction(Event $event)` — префильтр, может вернуть `EventResult::ERROR`.
- `onAfterAction(Event $event)` — постфильтр, подменяет результат.

## Пример

```php
final class Entity extends \Bitrix\Main\Engine\Controller
{
    protected function getDefaultPreFilters()
    {
        return [
            new Authentication(),
            new Csrf(),
        ];
    }

    #[EnablePrefilters([
        new CloseSession(),
    ])]
    #[DisablePrefilters([
        Authentication::class,
    ])]
    public function indexAction()
    {
        // ...
    }
}
```

```php
public function onAfterAction(Event $event)
{
    // В обработчике ПОСЛЕ подменяем результат
    // Если вернуть объект HttpResponse, то он отдается как есть
    // Иначе результат обернут в стандартный JSON

    $customResponse = new HttpResponse();

    $event->setParameter('result', $customResponse);
}
```

## Антипаттерны

### ❌ Объект фильтра в `-prefilters`
**Почему плохо:** вычитание сравнивает имя класса, поэтому объект не совпадет и фильтр останется в наборе.
**Как надо:** передавать имя класса при вычитании и объект при добавлении.

### ❌ Подмена ответа в `onBeforeAction`
**Почему плохо:** префильтр предназначен для проверки и отмены, а подмена результата там конфликтует с формированием ответа.
**Как надо:** подменять результат в `onAfterAction` через параметр `result`.

## Чек-лист

- [ ] В `+prefilters` передан объект, а в `-prefilters` — имя класса?
- [ ] Подмена результата выполняется в `onAfterAction`, а не в `onBeforeAction`?
- [ ] Возвращенный из `onAfterAction` объект `HttpResponse` отдается как есть?
- [ ] После вычитания `Authentication` проверка прав добавлена отдельно?
- [ ] Для постфильтров использованы парные модификаторы `+postfilters` и `-postfilters`?

## Связанные разделы

- @docs/framework/filters/filters-overview.md — наборы фильтров по умолчанию.
- @docs/framework/filters/security-filters.md — фильтры доступа.
- @docs/framework/controllers/controller-lifecycle.md — события `onBeforeAction` и `onAfterAction`.
