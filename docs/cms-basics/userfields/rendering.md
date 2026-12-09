---
title: "Отрисовка пользовательских полей в публичной части"
description: "Методы GetPublicView, GetPublicEdit, класс Renderer и getPublicText: как вывести значение поля, контрол редактирования и текст без разметки."
ai_summary: "Описание поля получают через $USER_FIELD_MANAGER->GetUserFields(). GetPublicView() выводит значение, GetPublicEdit() — контрол формы; параметры NAME и VALUE переопределяют имя и значение, bVarsFromForm берет данные из отправленной формы. Renderer задает режим явно ключом mode, getPublicText() возвращает текст без разметки."
tags: [bitrix, userfields, getpublicview, renderer, getpublictext]
---

# Отрисовка пользовательских полей в публичной части

## Описание

Главный модуль выводит пользовательские поля в публичной части, административных формах, списках и фильтрах. За вывод отвечают методы менеджера `CUserTypeManager` и класс `Bitrix\Main\UserField\Renderer`.

Сначала получите описание поля через `$USER_FIELD_MANAGER->GetUserFields()`. Методы вывода берут значение из ключа `VALUE` в описании, если оно не передано параметром.

```php
global $USER_FIELD_MANAGER;

$userId = 1;
$userFields = $USER_FIELD_MANAGER->GetUserFields('USER', $userId, LANGUAGE_ID);
$userField = $userFields['UF_PHONE'] ?? null;
```

Формат значения зависит от типа: в строковое поле передают строку, в множественное — массив, в поле сложного типа — формат, который определяет сам тип. Компоненты `main.field.*` приводят значение к массиву и добавляют к имени контрола множественного поля суффикс `[]`.

## Границы

- Покрывает: `GetUserFields`, `GetPublicView`, `GetPublicEdit`, `Renderer`, `getPublicText` и формат значения по типу.
- Не покрывает: вывод в административных формах и списках, замену отрисовки событиями.
- Смежное — `@docs/cms-basics/userfields/admin-rendering.md`, `@docs/cms-basics/userfields/override-rendering.md`.

## Как выбрать

- Нужно готовое значение — `GetPublicView()`.
- Нужен контрол редактирования — `GetPublicEdit()`.
- Нужен явно заданный режим — `Renderer` с ключом `mode`.
- Нужен текст без разметки — `getPublicText()`.

## Параметры

- `GetPublicView($userField, $params)` — готовое значение; `NAME` задает другое имя контрола, `VALUE` — значение.
- `GetPublicEdit($userField, $params)` — контрол редактирования; `bVarsFromForm => true` заполняет его данными отправленной формы (по умолчанию `false`).
- `Renderer($userField, ['mode' => ...])` + `render()` — вывод в явно заданном режиме.
- `getPublicText($userField)` — значение без разметки, без дополнительных параметров.

## Пример

```php
use Bitrix\Main\UserField\Renderer;
use Bitrix\Main\UserField\Types\BaseType;

if ($userField)
{
    echo (new Renderer($userField))
        ->setAdditionalParameter('mode', BaseType::MODE_EDIT)
        ->setAdditionalParameter('NAME', 'user_phone')
        ->render()
    ;
}
```

## Антипаттерны

### ❌ Использование setMode() вместо ключа mode
**Почему плохо:** у `Renderer` есть метод `setMode()`, но на результат `render()` он не влияет: метод пишет значение в свойство объекта, а `render()` передает компоненту только дополнительные параметры. Без ключа `mode` компонент возьмет шаблон `.default`.
**Как надо:** передавать режим ключом `mode` через `setAdditionalParameter()` или в конструкторе.

### ❌ Повторное экранирование значения getPublicText()
**Почему плохо:** типы на базе `BaseType` возвращают уже экранированное значение из шаблона `main.public_text`, поэтому повторный `htmlspecialcharsbx()` экранирует спецсимволы дважды.
**Как надо:** выводить результат как есть.

### ❌ Передача в Renderer только кода типа
**Почему плохо:** класс не загружает поле сам. Без готового массива описания со значением рендер нечего выводить.
**Как надо:** передавать массив описания, полученный через `GetUserFields()`.

## Чек-лист

- [ ] Описание поля получено через `GetUserFields()`, а не собрано вручную?
- [ ] Режим передается ключом `mode`, а не методом `setMode()`?
- [ ] Результат `getPublicText()` не экранируется повторно?
- [ ] Для множественного поля значение передается массивом?
- [ ] `bVarsFromForm` включен там, где нужны данные отправленной формы?

## Связанные разделы

- @docs/cms-basics/userfields/admin-rendering.md — вывод в административных формах и списках.
- @docs/cms-basics/userfields/override-rendering.md — замена стандартной отрисовки.
- @docs/cms-basics/userfields/api.md — создание полей и работа со значениями.
