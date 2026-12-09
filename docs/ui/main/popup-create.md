---
title: "Всплывающее окно Popup: создание и привязка"
description: "main.popup: класс Popup, создание окна с произвольным содержимым, привязка через bindElement и bindOptions, безопасная вставка содержимого."
ai_summary: "main.popup создает всплывающие окна и меню. Popup принимает id, content, width и поведение закрытия, показывается методом show(). bindElement задает элемент или координаты привязки, bindOptions.position определяет сторону. Для пользовательских данных создают DOM-узел и пишут текст через textContent."
tags: [bitrix, ui, popup, javascript, main.popup]
---

# Всплывающее окно Popup: создание и привязка

## Описание

`main.popup` — клиентское JavaScript-расширение Bitrix Framework для всплывающих окон и выпадающих меню. Оно подходит для сценариев, где нужно показать небольшое окно рядом с элементом страницы, вывести контекстное меню или управлять уже созданным окном по идентификатору.

PHP-код только загружает ресурсы расширения на страницу, а окно или меню создает JavaScript-код в браузере.

Для новых интерфейсов выбирайте компонент по сценарию: `ui.system.dialog` для модального окна, `ui.system.menu` для меню в актуальном оформлении. `main.popup` остается базовым механизмом: точное позиционирование, работа через `PopupManager` или `MenuManager`, совместимость с существующим кодом.

## Границы

- Покрывает: расширение `main.popup`, класс `Popup`, параметры `id`, `bindElement`, `bindOptions`, `content`, `buttons`, метод `show()` и безопасную вставку содержимого.
- Не покрывает: параметры оформления окна, методы и события, выпадающее меню.
- Смежное — `@docs/ui/main/popup-options.md`; `@docs/ui/main/popup-manage.md`.

## Как выбрать

- Нужно модальное окно в системном оформлении — используйте `ui.system.dialog`.
- Нужно меню в актуальном оформлении — используйте `ui.system.menu`.
- Нужно точное позиционирование или `PopupManager` — берите `main.popup`.

## Параметры

Основные параметры конструктора `Popup`:

- `id` — идентификатор окна; без него класс создаст служебный.
- `bindElement` — DOM-элемент, объект с `left` и `top`, событие мыши или `null`.
- `bindOptions` — параметры привязки: `position: 'top'` открывает окно над элементом (по умолчанию — под ним), `forceBindPosition`, `forceLeft`, `forceTop` ограничивают автоматическую коррекцию.
- `content` — строка, DOM-элемент или DOM-узел для основной области окна.
- `buttons` — массив кнопок; `Popup` выводит совместимые объекты и кнопки из `ui.buttons`.

Параметры `offsetTop` и `offsetLeft` задают на верхнем уровне объекта параметров, рядом с `bindElement`, а не внутри `bindOptions`.

У конструктора нет обязательных параметров. При создании через `PopupManager.create(options)` поле `id` обязательно.

## Пример

```js
import { Popup, PopupManager, Menu, MenuManager, CloseIconSize } from 'main.popup';
```

```js
import { Popup } from 'main.popup';

const button = document.getElementById('open-popup-button');
if (!button)
{
    return;
}

const content = document.createElement('div');
content.textContent = 'Действие применяется только к выбранным элементам.';

const popup = new Popup({
    id: 'action-help-popup',
    bindElement: button,
    bindOptions: {
        position: 'top',
    },
    content,
    angle: true,
    autoHide: true,
    closeByEsc: true,
});

popup.show();
```

Подключение из PHP:

```php
\Bitrix\Main\UI\Extension::load('main.popup');
```

## Антипаттерны

### ❌ Показ окна без проверки элемента привязки
```js
// ПЛОХО
new Popup({ bindElement: document.getElementById('btn'), content: 'Текст' }).show();
```
**Почему плохо:** если `getElementById()` вернул `null`, окно откроется без привязки — в углу экрана, а не рядом с кнопкой.
**Как надо:** проверять результат поиска и прерывать сценарий, если элемента нет.

### ❌ Пользовательские данные строкой в `content`
```js
// ПЛОХО
new Popup({ content: `<b>${userName}</b>` });
```
**Почему плохо:** строка вставляется как HTML, поэтому имя пользователя может добавить на страницу произвольную разметку.
**Как надо:** создавать DOM-узел и записывать текст через `textContent`.

### ❌ Устаревшие глобальные классы в новом коде
```js
// ПЛОХО
const popup = new BX.PopupWindow('my-popup', button, { content: 'Текст' });
```
**Почему плохо:** `BX.PopupWindow` — алиас для совместимости; старый код не получает новых параметров и типов.
**Как надо:** импортировать `Popup` из `main.popup` или использовать классы пространства `BX.Main`.

## Исключения и legacy

- `BX.PopupWindow` — алиас для совместимости: в новом коде импортируйте `Popup` из `main.popup`.

## Чек-лист

- [ ] Элемент привязки проверен перед созданием окна?
- [ ] Пользовательские данные вставлены через DOM-узел и `textContent`?
- [ ] В новом коде не используется `BX.PopupWindow`?
- [ ] `id` окна задан и уникален на странице?
- [ ] `offsetTop` и `offsetLeft` переданы вне `bindOptions`?

## Связанные разделы

- @docs/ui/main/popup-options.md — размеры, контейнер, закрытие и оформление окна.
- @docs/ui/main/popup-manage.md — методы, события и `PopupManager`.
- @docs/ui/main/popup-menu.md — выпадающее меню на основе `Popup`.
- @docs/ui/system/dialog.md — модальный диалог в системном оформлении.
