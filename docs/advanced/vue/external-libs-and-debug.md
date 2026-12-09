---
title: "Внешние библиотеки и отладка BitrixVue"
description: "Подключение сторонней библиотеки как Bitrix JS Extension и режимы отладки: VUEJS_DEBUG, VUEJS_LOCALIZATION_DEBUG и Vue Devtools."
ai_summary: "Внешнюю библиотеку собирают как Bitrix JS Extension: берут ESM-версию, заменяют зависимости на модули Bitrix и экспортируют функции. Отладка включается константами VUEJS_DEBUG и VUEJS_LOCALIZATION_DEBUG в init.php, а также расширением Vue Devtools."
tags: [bitrix, vue, extensions, debugging, devtools]
---

# Внешние библиотеки и отладка BitrixVue

## Описание

Чтобы использовать внешнюю библиотеку, соберите ее как Bitrix JS Extension.

1. Найдите ESM-версию библиотеки.
2. Удалите лишние импорты и добавьте зависимости от модулей Bitrix, например `import {...} from 'ui.vue3'`.
3. Экспортируйте нужные функции.
4. В комментарии укажите ссылку на исходник `@source` и список изменений `Modify list`.

Пример готового расширения для `vue-router` лежит в `/bitrix/modules/ui/install/js/ui/vue3/router/`.

По умолчанию BitrixVue запускается в режиме production. Для отладки включите режим разработчика.

## Границы

- Покрывает: сборку внешней библиотеки как Bitrix JS Extension (ESM-версия, зависимости от модулей Bitrix, `@source`, `Modify list`) и отладку через `VUEJS_DEBUG`, `VUEJS_LOCALIZATION_DEBUG`, Vue Devtools.
- Не покрывает: подключение BitrixVue и настройку роутинга.
- Смежное — `@docs/advanced/vue/bitrixvue-overview.md`; VueRouter как расширение — `@docs/advanced/vue/routing.md`.

## Параметры

- `VUEJS_DEBUG` — включает режим разработчика.
- `VUEJS_LOCALIZATION_DEBUG` — показывает коды фраз вместо текста.
- Vue.js Devtools — браузерное расширение для инспекции компонентов.

## Пример

Включение отладки в `/local/php_interface/init.php`:

```php
define('VUEJS_DEBUG', true);
```

Для отображения кодов фраз вместо текста добавьте:

```php
define('VUEJS_LOCALIZATION_DEBUG', true);
```

Также установите расширение Vue.js Devtools для вашего браузера. Оно позволит инспектировать дерево компонентов, состояния, события и производительность.

## Антипаттерны

### ❌ Отладочные константы на production
```php
// ПЛОХО: оставлено на рабочем сайте
define('VUEJS_DEBUG', true);
```
**Почему плохо:** режим разработчика замедляет приложение и раскрывает внутренние данные компонентов в браузере.
**Как надо:** включать `VUEJS_DEBUG` и `VUEJS_LOCALIZATION_DEBUG` только на стенде разработки и удалять перед публикацией.

### ❌ Прямой импорт библиотеки без сборки расширения
```javascript
// ПЛОХО
import VueRouter from 'vue-router';
```
**Почему плохо:** сторонняя библиотека может подключить свой Vue и конфликтовать с единой версией BitrixVue.
**Как надо:** собирать библиотеку как Bitrix JS Extension с зависимостью от `ui.vue3` и экспортом нужных функций.

## Чек-лист

- [ ] Библиотека собрана как Bitrix JS Extension с зависимостью от `ui.vue3`?
- [ ] В комментарии указаны `@source` и `Modify list`?
- [ ] `VUEJS_DEBUG` и `VUEJS_LOCALIZATION_DEBUG` не определены на production?
- [ ] Библиотека импортируется через расширение, а не напрямую?
- [ ] Для отладки подключено расширение Vue.js Devtools?

## Связанные разделы

- @docs/advanced/vue/bitrixvue-overview.md — возможности и подключение.
- @docs/advanced/vue/routing.md — VueRouter как расширение.
- @docs/get-started/composer/composer-overview.md — управление зависимостями.
