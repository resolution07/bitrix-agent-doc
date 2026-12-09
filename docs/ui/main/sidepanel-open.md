---
title: "Боковая панель main.sidepanel: открытие"
description: "Расширение main.sidepanel: открытие слайдера методом BX.SidePanel.Instance.open, возвращаемое значение, содержимое без iframe через contentCallback."
ai_summary: "main.sidepanel открывает страницы и содержимое в боковой панели. open(url, options) возвращает true или false, повторно использует кешированный слайдер с тем же URL. contentCallback показывает содержимое без iframe, а url остается идентификатором слайдера."
tags: [bitrix, ui, sidepanel, slider, javascript]
---

# Боковая панель main.sidepanel: открытие

## Описание

`main.sidepanel` — клиентское JavaScript-расширение Bitrix Framework для открытия страниц и содержимого в боковой панели. В API такую панель называют слайдером. Расширение используют, когда нужно показать объект или форму без перехода с текущей страницы: карточку элемента, форму редактирования или настройки.

Основной API доступен через глобальный объект `BX.SidePanel.Instance`. PHP-код только загружает расширение на страницу, а открытие и управление панелью выполняет JavaScript в браузере.

## Границы

- Покрывает: расширение `main.sidepanel`, `BX.SidePanel.Instance.open(url, options)`, возвращаемое значение и `contentCallback`.
- Не покрывает: параметры слайдера, события и автопривязку, управление стеком.
- Смежное — `@docs/ui/main/sidepanel-options.md`; `@docs/ui/main/sidepanel-events-and-anchors.md`.

## Как выбрать

- Нужна отдельная страница в панели — передайте чистый `url`.
- Нужно содержимое без iframe — используйте `contentCallback` со стабильным `url`.

## Параметры

Метод `BX.SidePanel.Instance.open(url, options)`:

- `url` — непустая строка с адресом страницы. Не добавляйте в нее параметры `IFRAME` и `IFRAME_TYPE`: компонент передаст их сам.
- `options` — объект настроек слайдера.

Возвращаемое значение:

- `true` — слайдер начал открываться;
- `false` — слайдер не открылся: URL пустой, сверху уже открыт слайдер с таким же URL или обработчик события запретил действие.

Если последний закрытый слайдер был кеширован и его URL совпадает с новым вызовом `open()`, менеджер использует этот экземпляр повторно.

Параметр `contentCallback` получает текущий слайдер и может вернуть DOM-узел, строку, объект с полем `html` или `Promise`, который завершится одним из этих значений.

## Пример

```php
\Bitrix\Main\UI\Extension::load('main.sidepanel');
```

```js
BX.SidePanel.Instance.open('/crm/deal/details/15/', {
    width: 900,
    cacheable: false,
    allowChangeHistory: false,
});
```

Модульный JavaScript:

```js
import { SidePanel } from 'main.sidepanel';

SidePanel.Instance.open('/crm/deal/details/15/', {
    width: 900,
});
```

Содержимое без iframe:

```js
BX.SidePanel.Instance.open('settings-panel', {
    width: 620,
    contentCallback: () => {
        const content = document.createElement('div');
        content.textContent = 'Настройки доступны без перехода на отдельную страницу.';

        return content;
    },
    cacheable: false,
});
```

## Антипаттерны

### ❌ Параметры `IFRAME` в URL
```js
// ПЛОХО
BX.SidePanel.Instance.open('/crm/deal/details/15/?IFRAME=Y&IFRAME_TYPE=SIDE_SLIDER');
```
**Почему плохо:** компонент добавляет эти параметры сам, а ручное дублирование ломает обработку и кеширование.
**Как надо:** передавать чистый URL, а режим показа настраивать через `options`.

### ❌ Нестабильный `url` при `contentCallback`
```js
// ПЛОХО
BX.SidePanel.Instance.open(`settings-${Date.now()}`, { contentCallback });
```
**Почему плохо:** слайдер нельзя найти через `getSlider(url)` или закрыть через `destroy(url)`.
**Как надо:** использовать стабильный идентификатор, например `settings-panel`.

### ❌ Игнорирование `false` от `open()`
```js
// ПЛОХО
BX.SidePanel.Instance.open(url);
showSuccess();
```
**Почему плохо:** слайдер может не открыться, а код продолжит сценарий, будто окно показано.
**Как надо:** проверять возвращаемое значение и обрабатывать отказ.

## Чек-лист

- [ ] В `url` нет параметров `IFRAME` и `IFRAME_TYPE`?
- [ ] Результат `open()` проверяется на `false`?
- [ ] `url` при `contentCallback` стабилен?
- [ ] Расширение загружено через `Extension::load('main.sidepanel')`?
- [ ] `contentCallback` возвращает DOM-узел, строку или `Promise`?

## Связанные разделы

- @docs/ui/main/sidepanel-options.md — параметры размеров, загрузки и истории.
- @docs/ui/main/sidepanel-events-and-anchors.md — события и автопривязка ссылок.
- @docs/ui/main/sidepanel-manage.md — управление открытыми панелями и сообщения между ними.
