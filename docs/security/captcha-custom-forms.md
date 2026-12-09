---
title: "CAPTCHA в собственных скриптах"
description: "Работа с CAPTCHA в своем коде: CCaptcha и методы captcha_code, методы CMain для captcha_sid, длина кода и кастомный скрипт изображения."
ai_summary: "Для новой формы используют captcha_sid и методы $APPLICATION->CaptchaGetCode() и CaptchaCheckCode(). Вариант captcha_code нужен при доработке существующей формы: SetCodeCrypt(), GetCodeCrypt(), CheckCodeCrypt(). Поле формы, URL изображения и обработчик должны использовать одно имя поля."
tags: [bitrix, security, captcha, ccaptcha, forms, cmain]
---

# CAPTCHA в собственных скриптах

## Описание

Примеры выполняйте после подключения пролога Bitrix Framework. В отдельном
обработчике подключите `/bitrix/modules/main/include/prolog_before.php`. Класс
`CCaptcha` загружается автоматически, подключать файл класса напрямую не нужно.

Для новой формы используйте `captcha_sid` и методы объекта `$APPLICATION`.
Вариант с `captcha_code` нужен при доработке формы, которая уже передает такое
поле. Не смешивайте имена полей в форме, URL изображения и обработчике.

## Границы

- Покрывает: `CCaptcha` и методы `$APPLICATION` — `CaptchaGetCode()`, `CaptchaCheckCode()`, `SetCodeCrypt()`, `CheckCodeCrypt()`, `SetCodeLength()`, `GetSID()`.
- Не покрывает: включение CAPTCHA в модулях, компонентах и группах, настройку внешнего вида.
- Смежное — `@docs/security/captcha.md`; экранирование полей — `@docs/security/xss.md`.

## Как выбрать

- Новая форма — поле `captcha_sid` и методы `$APPLICATION`.
- Дорабатывается форма с готовым полем `captcha_code` — `CCaptcha` и `CheckCodeCrypt()`.
- Нужно свое оформление изображения — копия скрипта в `/local/tools/captcha.php`.

## Параметры

Для формы с полем `captcha_sid` используется класс `CMain` — это нестатические
методы, вызывайте их у объекта `$APPLICATION` после подключения пролога:

- `CaptchaGetCode` — создает CAPTCHA и возвращает ее идентификатор;
- `CaptchaCheckCode` — проверяет ответ пользователя по идентификатору CAPTCHA.

Для формы с полем `captcha_code` используется `CCaptcha`:

- `SetCodeCrypt()` — сохраняет проверочный код;
- `GetCodeCrypt()` — возвращает идентификатор записи;
- `CheckCodeCrypt()` — проверяет ответ;
- `SetCodeLength()` — задает длину кода (по умолчанию 5 символов);
- `SetCode()` и `GetSID()` — генерация кода и получение идентификатора.

## Пример

Получите идентификатор перед выводом формы:

```php
// Получаем идентификатор CAPTCHA
$code = $APPLICATION->CaptchaGetCode();
```

Добавьте в форму скрытое поле с идентификатором, поле для ответа и изображение.
Скрипт `/bitrix/tools/captcha.php` сформирует изображение по переданному
`captcha_sid`:

```php
<!-- Скрытое поле для хранения идентификатора CAPTCHA -->
<input type="hidden" name="captcha_sid" value="<?= htmlspecialcharsbx($code) ?>" />

<!-- Поле для ввода ответа -->
<input type="text" name="captcha_word" id="captcha_word" />

<!-- Отображение картинки CAPTCHA -->
<img src="/bitrix/tools/captcha.php?captcha_sid=<?= htmlspecialcharsbx($code) ?>" alt="CAPTCHA" />
```

Проверка кода при обработке формы:

```php
// Проверяем введенный пользователем код CAPTCHA
if (!$APPLICATION->CaptchaCheckCode($_POST['captcha_word'] ?? '', $_POST['captcha_sid'] ?? ''))
{
    echo 'Неверный код CAPTCHA';
}
```

Вариант с `captcha_code`: создайте объект `CCaptcha`, вызовите `SetCodeCrypt()`,
а в обработчике — `CheckCodeCrypt()`:

```php
<?php
$cpt = new CCaptcha();
$cpt->SetCodeCrypt();
$code = $cpt->GetCodeCrypt();
?>
```

```php
<?php
$cpt = new CCaptcha();
if (!$cpt->CheckCodeCrypt($_POST['captcha_word'] ?? '', $_POST['captcha_code'] ?? ''))
{
    // Неправильное значение
    echo 'CAPTCHA введена неверно. Попробуйте еще раз.';
}
else
{
    // Правильное значение
    echo 'CAPTCHA введена верно.';
}
?>
```

Длину кода для отдельной формы задает `SetCodeLength()` до генерации:

```php
// Создаем объект CAPTCHA
$cpt = new CCaptcha();

// Устанавливаем длину кода (по умолчанию 5 символов)
$cpt->SetCodeLength(6);

// Генерируем новый код
$cpt->SetCode();

// Получаем идентификатор CAPTCHA
$code = $cpt->GetSID();
```

Для своего оформления изображения создайте `/local/tools/captcha.php`, скопировав
содержимое `/bitrix/tools/captcha.php`, и укажите этот путь в форме. Системный
файл оставьте без изменений. Обновления ядра не обновляют копию в `/local/`:
после обновлений сравнивайте ее с системным скриптом.

## Антипаттерны

### ❌ Смешивать `captcha_sid` и `captcha_code` в одной форме

**Почему плохо:** методы `CaptchaCheckCode()` и `CheckCodeCrypt()` проверяют
разные поля. Если форма передает одно имя, а обработчик ждет другое, проверка
всегда завершается ошибкой или пропускает запрос без проверки.

**Как надо:** выбрать один вариант и использовать одно имя поля в форме, URL
изображения и обработчике.

### ❌ Проверять CAPTCHA после выполнения действия

**Почему плохо:** действие уже выполнено, поэтому робот достигает цели даже при
последующем отказе.

**Как надо:** вызывать `CaptchaCheckCode()` или `CheckCodeCrypt()` до сохранения
данных и прерывать обработку при ошибке.

### ❌ Править `/bitrix/tools/captcha.php` напрямую

**Почему плохо:** изменения в ядре теряются при обновлении продукта.

**Как надо:** держать копию скрипта в `/local/tools/captcha.php` и сверять ее с
системной после обновлений.

## Чек-лист

- [ ] Имя поля совпадает в форме, URL изображения и обработчике?
- [ ] Проверка CAPTCHA выполняется до сохранения данных?
- [ ] Для `captcha_sid` вызываются методы `$APPLICATION`, для `captcha_code` — `CCaptcha`?
- [ ] Изображение получается по `/bitrix/tools/captcha.php` или копии в `/local/tools/`?

## Связанные разделы

- @docs/security/captcha.md — настройка CAPTCHA и способы подключения.
- @docs/security/xss.md — экранирование значений полей формы.
- @docs/security/proactive-security.md — обзор модуля Проактивная защита.
