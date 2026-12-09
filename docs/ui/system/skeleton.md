---
title: "Скелетон загрузки: Line и Circle"
description: "Скелетон ui.system.skeleton: создание заглушек загрузки функциями Line и Circle, настройка ширины, высоты, радиуса и размера круга."
ai_summary: "Скелетон — визуальная заглушка области, где данные еще не загружены. Расширение ui.system.skeleton дает функции Line(width, height, radius) и Circle(size). Ширина по умолчанию 100%, высота 12px, радиус 8px, круг 18px. Скелетон не хранит состояние загрузки и не удаляется сам."
tags: [bitrix, ui, skeleton, javascript, loading]
---

# Скелетон загрузки: Line и Circle

## Описание

Скелетон загрузки — это визуальная заглушка для области интерфейса, в которой данные еще не готовы к показу. Компонент выводит анимированную линию или круг и помогает сохранить структуру страницы во время загрузки списка, карточки или аватара.

В Bitrix Framework за скелетон отвечает расширение `ui.system.skeleton`. В нем доступны функции `Line`, `Circle` и `renderSkeleton`. Для Vue-компонентов используется отдельное расширение `ui.system.skeleton.vue`.

Если вы подключаете компонент из PHP, загрузите расширение `ui.system.skeleton`.

```php
\Bitrix\Main\UI\Extension::load('ui.system.skeleton');
```

Если вы работаете в модульном JavaScript, импортируйте функции из `ui.system.skeleton`.

```js
import { Line, Circle, renderSkeleton } from 'ui.system.skeleton';
```

## Границы

- Покрывает: `Line(width, height, radius)` и `Circle(size)` из `ui.system.skeleton`, значения по умолчанию и правило передачи `null`.
- Не покрывает: `renderSkeleton()` и HTML-шаблоны, Vue-компоненты скелетона.
- Смежное — `@docs/ui/system/skeleton-template.md`; Vue-вариант — `@docs/ui/system/skeleton-vue.md`.

## Как выбрать

- Если нужна заглушка строки текста — `Line(width, height, radius)`.
- Если нужна заглушка аватара — `Circle(size)`.
- Если нужна заглушка с версткой из шаблона — `renderSkeleton()`.

## Параметры

- `Line(width, height, radius)` — создает линию скелетона.
  - `width` — ширина в пикселях. Если параметр не передан или равен `null`, линия занимает `100%` ширины контейнера.
  - `height` — высота в пикселях, по умолчанию `12px`.
  - `radius` — радиус скругления в пикселях, по умолчанию `8px`.
- `Circle(size)` — создает круглый скелетон; размер по умолчанию `18px`.

Чтобы оставить значение по умолчанию для одного из параметров, передайте `null`. Например, `Line(null, 16, 8)` создаст линию со стандартной шириной.

## Пример

```js
import { Line, Circle } from 'ui.system.skeleton';

const container = document.getElementById('profile-placeholder');

container.append(
    Circle(40),
    Line(180, 14, 8),
    Line(120, 12, 8),
);
```

Элементы, созданные через `Line()` и `Circle()`, можно сразу добавить в контейнер или заменить ими загружаемый блок. Отдельные вызовы настраивают заголовок и аватар:

```js
import { Line } from 'ui.system.skeleton';

const titleSkeleton = Line(240, 18, 6);
```

```js
import { Circle } from 'ui.system.skeleton';

const avatarSkeleton = Circle(48);
```

## Антипаттерны

### ❌ Ожидание, что скелетон исчезнет сам
```js
const container = document.getElementById('task-title');
container.append(Line(200, 16, 8));
// данные загрузились, но заглушка осталась
```
**Почему плохо:** скелетон не хранит состояние загрузки и не заменяет данные автоматически, поэтому после ответа сервера на странице останутся и заглушка, и контент.
**Как надо:** сохранить узел в переменную и после получения данных вызвать `skeleton.remove()` или заменить контейнер содержимым.

### ❌ Скелетон как строка разметки
```js
// ПЛОХО
container.innerHTML = 'Line(180, 14, 8)';
```
**Почему плохо:** `Line()` и `Circle()` — функции, возвращающие DOM-узлы. В строке разметки они не выполняются, и пользователь увидит текст вместо заглушки.
**Как надо:** вызывать функции и вставлять результат: `container.append(Line(180, 14, 8))`. Строковая запись работает только внутри HTML-шаблона для `renderSkeleton()`.

## Чек-лист

- [ ] Вызываются ли `Line()` и `Circle()` как функции, а не как строка разметки?
- [ ] Передается ли `null` для параметра со значением по умолчанию?
- [ ] Сохраняется ли узел скелетона, чтобы удалить его после загрузки данных?
- [ ] Загружено ли расширение `ui.system.skeleton`?
- [ ] Не ожидается ли, что скелетон исчезнет сам?

## Связанные разделы

- @docs/ui/system/skeleton-template.md — отрисовка скелетона из HTML-шаблона.
- @docs/ui/system/skeleton-vue.md — Vue-компоненты `BLine` и `BCircle`.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue в Bitrix Framework.
