---
title: "Подключение соглашения к компоненту"
description: "Параметр USER_CONSENT, компонент bitrix:main.userconsent.request, простые формы и AJAX-сценарии, AUTO_SAVE и событие save."
ai_summary: "В собственном компоненте соглашение подключается параметром USER_CONSENT и компонентом bitrix:main.userconsent.request. Для формы с submit достаточно AUTO_SAVE=Y, для AJAX используется SUBMIT_EVENT_NAME и событие BX.UserConsent.events.save. Один экземпляр компонента показывает одно соглашение."
tags: [bitrix, user-consent, components, ajax, forms]
---

# Подключение соглашения к компоненту

## Описание

В системных компонентах вывод соглашений предусмотрен по умолчанию. В собственных компонентах соглашения нужно подключить вручную, если запрашиваете персональные данные или используете cookie. В результате система отобразит флажок и сохранит согласие.

Чтобы подключить соглашение, используйте параметр `USER_CONSENT`. В файле параметров компонента `.parameters.php` объявите параметр `'USER_CONSENT' => []`. После этого в форме настроек компонента появится секция Согласие пользователя.

Запрос согласия отображается с помощью компонента `bitrix:main.userconsent.request`. Компонент показывает флажок и окно с текстом соглашения. Один экземпляр компонента показывает одно соглашение; для нескольких соглашений используйте компонент несколько раз.

## Параметры

- `ID` — идентификатор соглашения.
- `IS_CHECKED` — предварительно отмеченный флажок.
- `IS_LOADED` — загружать ли соглашение сразу.
- `AUTO_SAVE` — `Y` сохранять согласие автоматически, `N` — сохранять самостоятельно.
- `SUBMIT_EVENT_NAME` — событие, по которому показывается окно согласия.
- `REPLACE` — `button_caption` (текст кнопки) и `fields` (список полей в тексте соглашения).

## Пример

Параметр в `.parameters.php`:

```php
<?php if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

$arComponentParameters = [
    'GROUPS' => [
    ],
    'PARAMETERS' => [
        'AJAX_MODE' => [],
        'USER_CONSENT' => [],
    ],
];
```

Простая форма с событием submit:

```php
<form method="POST">
    <input name="EMAIL" placeholder="Email">
    <input name="PHONE" placeholder="Телефон">
    <input name="NAME" placeholder="Имя">
    <br>
    <?php if ($arParams['USER_CONSENT'] === 'Y'): ?>
        <?php $APPLICATION->IncludeComponent(
            'bitrix:main.userconsent.request',
            '',
            [
                'ID' => $arParams['USER_CONSENT_ID'],
                'IS_CHECKED' => $arParams['USER_CONSENT_IS_CHECKED'],
                'IS_LOADED' => $arParams['USER_CONSENT_IS_LOADED'],
                'AUTO_SAVE' => 'Y',
                'REPLACE' => [
                    'button_caption' => 'Подписаться',
                    'fields' => ['Email', 'Телефон', 'Имя'],
                ],
            ]
        ); ?>
    <?php endif; ?>
    <input type="submit" value="Подписаться">
</form>
```

Форма без события submit подходит, если система отправляет форму через AJAX или JavaScript. Компонент ожидает событие из `SUBMIT_EVENT_NAME`, а после подтверждения генерирует `BX.UserConsent.events.save`.

```php
<div id="my_container">
    <input type="text" placeholder="Электронный адрес" name="EMAIL">
    <input type="submit" id="fire_event" value="Отправить">
    <br>
    <?php if ($arParams['USER_CONSENT'] === 'Y'): ?>
        <?php $APPLICATION->IncludeComponent(
            'bitrix:main.userconsent.request',
            '',
            [
                'ID' => $arParams['USER_CONSENT_ID'],
                'IS_CHECKED' => $arParams['USER_CONSENT_IS_CHECKED'],
                'IS_LOADED' => 'Y',
                'AUTO_SAVE' => 'N',
                'SUBMIT_EVENT_NAME' => 'my-event-name',
                'REPLACE' => [
                    'button_caption' => 'Отправить',
                    'fields' => ['Электронный адрес'],
                ],
            ]
        ); ?>
    <?php endif; ?>
</div>

<script>
BX.ready(() => {
    const submitBtn = BX('fire_event');
    BX.bind(submitBtn, 'click', () => {
        BX.onCustomEvent('my-event-name');
    });

    if (!BX.UserConsent) {
        return;
    }

    const control = BX.UserConsent.load(BX('my_container'));
    if (!control) {
        return;
    }

    BX.addCustomEvent(
        control,
        BX.UserConsent.events.save,
        (data) => {
            console.log('js event:', 'save', data);
            // Согласие получено — можно отправлять данные
            // Например: BX.ajax.runAction(...)
        }
    );
});
</script>
```

При `AUTO_SAVE = 'N'` согласие сохраняется вручную методом `Consent::addByContext($arParams['USER_CONSENT_ID'])`. Минимальный вызов сохраняет только факт согласия; чтобы указать источник и пункты, передайте дополнительные параметры.

## Антипаттерны

### ❌ Проверка согласия только на клиенте
```javascript
// ПЛОХО
if (checkbox.checked) { sendData(); }
```
**Почему плохо:** JavaScript-проверку легко обойти, и персональные данные уйдут без сохраненного согласия.
**Как надо:** сохранять согласие через `AUTO_SAVE = 'Y'` или `Consent::addByContext()` на сервере и проверять запись перед обработкой данных.

## Связанные разделы

- @docs/advanced/user-consent/agreements.md — создание соглашения.
- @docs/advanced/user-consent/api-and-providers.md — API и собственные источники.
