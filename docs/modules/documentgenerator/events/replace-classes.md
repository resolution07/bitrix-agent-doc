---
title: "Подмена провайдера и классов драйвера"
description: "onDataProviderManagerFillSubstitutionProviders и onDriverCollectClasses: карта замен, требования к наследникам и момент регистрации."
ai_summary: "Подмена провайдера возвращает EventResult с картой исходный класс => наследник и работает до первого создания DataProviderManager. onDriverCollectClasses заменяет Document, Template, UserPermissions, DataProviderManager и VirtualDocument, действует на весь модуль."
tags: [bitrix, documentgenerator, events, substitution, driver, provider]
---

# Подмена провайдера и классов драйвера

## Описание

Событие `documentgenerator:onDataProviderManagerFillSubstitutionProviders`
позволяет заменить зарегистрированный провайдер совместимым наследником.
Обработчик получает объект `Bitrix\Main\Event` без параметров и возвращает
успешный `EventResult`. В параметрах результата ключом служит исходный класс,
а значением — класс подмены.

Класс замены должен наследовать исходный класс. Менеджер сравнивает имена
исходных классов без учета регистра и пропускает несовместимый класс. Чтобы
один раз создать исходный класс без подмены, передайте `true` в опцию
`noSubstitution` метода `DataProviderManager::getDataProvider()`.

Событие `documentgenerator:onDriverCollectClasses` заменяет базовые классы,
которые создает `Driver`. Подмена действует на весь модуль, поэтому используйте
ее только для изменения общего поведения документов, шаблонов, прав или
провайдеров. Для одного сценария используйте обработчик события или собственный
провайдер.

Поддерживаемые ключи: `documentClassName`, `virtualDocumentClassName`,
`templateClassName`, `userPermissionsClassName`, `dataProviderManager`.
Значение должно быть именем класса-наследника. Драйвер проверяет наследование
и оставляет штатный класс, если ключ неизвестен, значение не является строкой
или класс несовместим.

## Границы

- Покрывает: `onDataProviderManagerFillSubstitutionProviders`, `onDriverCollectClasses`, карту замен, требования к наследникам и опцию `noSubstitution`.
- Не покрывает: регистрацию новых классов через реестры и события жизненного цикла.
- Смежное — `@docs/modules/documentgenerator/events/extension-events.md`; `@docs/modules/documentgenerator/data-providers/custom-provider.md`.

## Как выбрать

- Нужно расширить один провайдер — подмена через `onDataProviderManagerFillSubstitutionProviders`.
- Нужно изменить поведение всего модуля — `onDriverCollectClasses`.
- Нужен исходный класс без подмены — опция `noSubstitution`.

## Параметры

- `onDataProviderManagerFillSubstitutionProviders` — карта замен провайдеров.
- `onDriverCollectClasses` — карта замен базовых классов драйвера.
- `noSubstitution` — опция отказа от подмены для одного вызова.
- `EventResult::SUCCESS` — успешный результат с параметрами.
- Момент регистрации — до первого `DataProviderManager::getInstance()` или `Driver::getInstance()`.

## Пример

```php
use Bitrix\Main\Event;
use Bitrix\Main\EventResult;
use MyCompany\Orders\Document\OrderDataProvider;
use MyCompany\Orders\Document\OrderDataProviderExtension;

final class DocumentGeneratorExtensionHandlers
{
    public static function substituteProviders(Event $event): EventResult
    {
        return new EventResult(
            EventResult::SUCCESS,
            [
                OrderDataProvider::class => OrderDataProviderExtension::class,
            ],
            'mycompany.orders'
        );
    }
}
```

```php
use Bitrix\Main\Event;
use Bitrix\Main\EventResult;
use MyCompany\Documents\DocumentGenerator\CustomUserPermissions;

final class DocumentGeneratorExtensionHandlers
{
    public static function collectDriverClasses(Event $event): EventResult
    {
        return new EventResult(
            EventResult::SUCCESS,
            [
                'userPermissionsClassName' => CustomUserPermissions::class,
            ],
            'mycompany.documents'
        );
    }
}
```

## Антипаттерны

### ❌ Регистрация подмены после создания драйвера
**Почему плохо:** событие отправляется только при первом создании `Driver` в PHP-запросе. Поздняя регистрация не изменит уже созданный экземпляр.
**Как надо:** регистрировать обработчик при установке модуля или в загружаемом файле до обращения к API.

### ❌ Подмена класса драйвера ради одного сценария
**Почему плохо:** меняется поведение всего модуля, включая другие интеграции, права и удаление.
**Как надо:** использовать собственный провайдер или обработчик конкретного события.

## Чек-лист

- [ ] Подмена зарегистрирована до первого `Driver::getInstance()`?
- [ ] Класс замены наследует исходный класс?
- [ ] Для одного сценария использован `noSubstitution`, а не глобальная подмена?
- [ ] Ключ карты драйвера входит в поддерживаемый список?
- [ ] Подмена провайдера не применяется ко всему модулю без необходимости?

## Связанные разделы

- @docs/modules/documentgenerator/events/extension-events.md — реестры классов.
- @docs/modules/documentgenerator/data-providers/custom-provider.md — собственный провайдер.
- @docs/modules/documentgenerator/permissions/model.md — класс `UserPermissions`.
- @docs/modules/documentgenerator/architecture/object-model.md — роль `Driver`.
