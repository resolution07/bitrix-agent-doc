---
title: "Вычисляемые SEO-свойства и наследование шаблонов"
description: "Шаблоны ELEMENT_META_TITLE и SECTION_META_TITLE, наследование инфоблок → раздел → элемент через InheritedProperty и сброс кеша clearValues."
ai_summary: "SEO-свойства не хранятся как обычные свойства: значения вычисляются по шаблонам и наследуются по цепочке инфоблок → раздел → элемент. Шаблоны задают классами InheritedProperty, значения читают через ElementValues::getValues, а после изменения вызывают clearValues()."
tags: [bitrix, iblock, seo, inherited-property, cache]
---

# Вычисляемые SEO-свойства и наследование шаблонов

## Описание

Свойства SEO — заголовок, ключевые слова, описание — не хранятся как обычные
свойства. Их значения вычисляются динамически по шаблонам:
`{=this.NAME} — Новости` превращается в `Обновление безопасности — Новости`.

Шаблоны наследуются по цепочке `инфоблок → раздел → элемент`:

- если у элемента нет своего шаблона, он использует шаблон раздела;
- если у раздела нет шаблона, он берет шаблон инфоблока;
- шаблон можно переопределить на любом уровне.

ORM не работает с полями SEO напрямую. Для управления шаблонами и чтения
вычисленных значений используют классы из пространства
`Bitrix\Iblock\InheritedProperty`: `IblockTemplates`, `SectionTemplates`,
`ElementTemplates`, а для чтения — `IblockValues`, `SectionValues`,
`ElementValues`.

Вычисление происходит один раз и кешируется. Чтобы изменения вступили в силу,
вызывают `clearValues()`. Без этого элементы продолжат использовать
закешированные значения даже после перезагрузки страницы.

Шаблоны при создании элемента через `CIBlockElement::Add()` передают
в параметре `IPROPERTY_TEMPLATES`; ORM-метод `save()` этот параметр
не поддерживает.

## Границы

- Покрывает: шаблоны `ELEMENT_META_TITLE` и `SECTION_META_TITLE`, наследование инфоблок → раздел → элемент, классы `InheritedProperty` и `clearValues()`.
- Не покрывает: обычные свойства элементов и общее кеширование инфоблоков.
- Обновление элементов — `@docs/modules/iblocks/api/elements-update-delete.md`; ручные операции ORM — `@docs/modules/iblocks/architecture/compatibility.md`; кеш — `@docs/modules/iblocks/performance/cache.md`.

## Как выбрать

- Общий шаблон для группы — уровень инфоблока или раздела.
- Исключение для одного элемента — переопределение на уровне элемента.
- Элемент создается через ORM — шаблоны через `InheritedProperty`; через классическое API — `IPROPERTY_TEMPLATES`.

## Параметры

- `ELEMENT_META_TITLE`, `SECTION_META_TITLE` — ключи шаблонов.
- `IblockTemplates`, `SectionTemplates`, `ElementTemplates` — установка шаблонов.
- `ElementValues::getValues()` — чтение вычисленных значений.
- `clearValues()` — сброс кеша значений.
- `IPROPERTY_TEMPLATES` — шаблоны при создании через классическое API.

## Пример

```php
use Bitrix\Iblock\InheritedProperty;

$templates = new InheritedProperty\IblockTemplates($iblockId);
$templates->set([
    'ELEMENT_META_TITLE' => '{=this.NAME} — #SITE_NAME#',
    'SECTION_META_TITLE' => '{=this.NAME} — Новости',
]);
```

Чтение значения с учетом наследования:

```php
$values = new InheritedProperty\ElementValues($iblockId, $elementId);
$seo = $values->getValues();

echo $seo['ELEMENT_META_TITLE'];
```

## Антипаттерны

### ❌ Ожидание немедленного применения нового шаблона
**Почему плохо:** значения кешируются, поэтому после `set()` старый заголовок
останется на страницах.
**Как надо:** после изменения вызывать `clearValues()` у соответствующего
уровня (`IblockValues`, `SectionValues`, `ElementValues`).

### ❌ `IPROPERTY_TEMPLATES` в `$element->save()`
**Почему плохо:** ORM-метод не поддерживает этот параметр, шаблоны
не сохранятся.
**Как надо:** задавать шаблоны через `InheritedProperty` или создавать элемент
классическим API.

### ❌ Дублирование SEO-шаблона на каждом элементе
**Почему плохо:** наследование перестает работать, при смене шаблона инфоблока
приходится править все элементы.
**Как надо:** задавать общий шаблон на уровне инфоблока или раздела,
а переопределять только исключения.

## Чек-лист

- [ ] Задан ли шаблон на уровне инфоблока или раздела вместо каждого элемента?
- [ ] Вызывается ли `clearValues()` после изменения шаблона?
- [ ] Читаются ли значения через `ElementValues::getValues()` с учетом наследования?
- [ ] Не передается ли `IPROPERTY_TEMPLATES` в `$element->save()`?

## Связанные разделы

- @docs/modules/iblocks/api/elements-update-delete.md — обновление элементов.
- @docs/modules/iblocks/architecture/compatibility.md — ручные операции ORM.
- @docs/modules/iblocks/performance/cache.md — кеширование.
