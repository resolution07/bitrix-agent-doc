---
title: "Замена стандартной отрисовки пользовательского поля"
description: "Точки расширения вывода поля: события onBeforeGetPublicView и onGetPublicView, ключи VIEW_CALLBACK и VIEW_COMPONENT_NAME, renderField и GetSettingsHTML."
ai_summary: "Перед подключением компонента типа менеджер проходит цепочку: onBeforeGetPublicView, onGetPublicView, VIEW_CALLBACK, VIEW_COMPONENT_NAME, компонент system.field.view и onAfterGetPublicView. Обработчик onGetPublicView возвращает HTML через EventResult со статусом SUCCESS; пустой результат продолжает цепочку. VIEW_CALLBACK действует только на один массив поля."
tags: [bitrix, userfields, ongetpublicview, view-callback, rendering]
---

# Замена стандартной отрисовки пользовательского поля

## Описание

Прежде чем подключить компонент типа, менеджер проверяет несколько точек расширения. Порядок для `GetPublicView()` и `GetPublicEdit()`:

1. Событие `onBeforeGetPublicView` или `onBeforeGetPublicEdit` — обработчик получает описание поля и дополнительные параметры по ссылке и может их изменить.
2. Событие `onGetPublicView` или `onGetPublicEdit` — обработчик может вернуть готовый HTML, и менеджер дальше не идет.
3. Ключ `VIEW_CALLBACK` или `EDIT_CALLBACK` — сначала в описании поля, затем в описании типа.
4. Ключ `VIEW_COMPONENT_NAME` или `EDIT_COMPONENT_NAME` — в том же порядке.
5. Компонент `bitrix:system.field.view` или `bitrix:system.field.edit` с шаблоном по коду типа.
6. Событие `onAfterGetPublicView` или `onAfterGetPublicEdit` — обработчик получает готовый HTML по ссылке и может его изменить.

Описание типа — массив, который возвращает обработчик `OnUserTypeBuildList`. Ключ в описании поля перекрывает такой же ключ в описании типа, поэтому одно поле можно вывести иначе, чем остальные поля того же типа.

## Границы

- Покрывает: цепочку `onBeforeGetPublicView`, `onGetPublicView`, `VIEW_CALLBACK`, `VIEW_COMPONENT_NAME`, `system.field.view` и `onAfterGetPublicView`.
- Не покрывает: создание собственного типа поля и методы вывода в публичной части.
- Смежное — `@docs/cms-basics/userfields/rendering.md`, `@docs/cms-basics/userfields/custom-types.md`.

## Как выбрать

- Нужно изменить вывод одного поля — `onGetPublicView` или `VIEW_CALLBACK` в описании поля.
- Нужно изменить весь тип — свой класс типа и компонент `main.field.*`.
- Нужно дополнить готовый HTML — `onAfterGetPublicView`.

## Пример

```php
EventManager::getInstance()->addEventHandler(
    'main',
    'onGetPublicView',
    static function (Event $event) {
        $userField = $event->getParameter(0);

        if (
            ($userField['FIELD_NAME'] ?? '') !== 'UF_PHONE'
            || ($userField['MULTIPLE'] ?? 'N') === 'Y'
        )
        {
            return null;
        }

        $value = (string)($userField['VALUE'] ?? '');

        if ($value === '')
        {
            return null;
        }

        $href = 'tel:' . preg_replace('/[^\d+]/', '', $value);

        $html = '<a href="' . htmlspecialcharsbx($href) . '">'
            . htmlspecialcharsbx($value)
            . '</a>';

        return new EventResult(EventResult::SUCCESS, $html);
    }
);
```

Обработчик читает `$event->getParameter(0)` — описание поля, `getParameter(1)` — дополнительные параметры. У событий `onAfterGetPublicView` и `onAfterGetPublicEdit` есть третий параметр с готовым HTML.

## Антипаттерны

### ❌ Возврат пустого значения из onGetPublicView при намерении заменить вывод
**Почему плохо:** если обработчик возвращает `null` или другое пустое значение, менеджер идет по цепочке дальше и подключает стандартную отрисовку.
**Как надо:** возвращать `new EventResult(EventResult::SUCCESS, $html)`.

### ❌ Обработка множественного поля как одиночного
**Почему плохо:** у множественного поля значение приходит массивом, и код для строки выдаст ошибку или пустой результат.
**Как надо:** пропускать такие поля, как в примере, или собирать разметку обходом всех значений.

### ❌ VIEW_CALLBACK в описании типа для одного поля
**Почему плохо:** ключ в описании типа действует на все поля этого типа, поэтому разметка изменится глобально.
**Как надо:** задавать `VIEW_CALLBACK` в описании конкретного поля, а для типа целиком создавать свой класс типа и компонент `main.field.*`.

## Чек-лист

- [ ] Обработчик `onGetPublicView` возвращает `EventResult::SUCCESS` с HTML?
- [ ] Множественные поля обрабатываются отдельно от одиночных?
- [ ] `VIEW_CALLBACK` задан в описании поля, а не типа?
- [ ] Параметры события читаются через `getParameter(0)` и `getParameter(1)` по контракту?
- [ ] Возвращаемый HTML экранирован через `htmlspecialcharsbx()`?

## Связанные разделы

- @docs/cms-basics/userfields/rendering.md — методы вывода в публичной части.
- @docs/cms-basics/userfields/custom-types.md — собственный тип и компонент.
- @docs/framework/components/component-basics.md — основы компонентов.
