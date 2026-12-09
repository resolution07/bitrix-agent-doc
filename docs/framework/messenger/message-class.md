---
title: "Класс сообщения очереди"
description: "Создание сообщения на базе AbstractMessage: публичные readonly-свойства, сериализация в JSON, переопределение jsonSerialize и createFromData."
ai_summary: "Сообщение наследует AbstractMessage и передает данные публичными свойствами. Для string, int, float, bool и массивов таких значений переопределять jsonSerialize() и createFromData() не нужно. Имена параметров конструктора должны совпадать с именами сохраненных полей."
tags: [bitrix, messenger, messages, abstractmessage, json]
---

# Класс сообщения очереди

## Описание

Сообщения — это контейнеры данных для передачи через очередь. Они должны реализовывать `\Bitrix\Main\Messenger\Entity\MessageInterface`, но лучше расширять класс `\Bitrix\Main\Messenger\Entity\AbstractMessage`.

Класс `AbstractMessage` передает публичные свойства для JSON-сериализации и восстанавливает объект перед обработкой. Для полей типов `string`, `int`, `float`, `bool` и массивов таких значений переопределять методы `jsonSerialize()` и `createFromData()` не нужно. Имена параметров конструктора должны совпадать с именами сохраненных полей.

Создайте файл класса в папке `lib/` модуля по правилам автозагрузки, например `/local/modules/vendor.module/lib/Public/Message/MyMessage.php`. Конструктор принимает данные и объявляет их публичными readonly-свойствами: так обработчик читает их напрямую.

Если данные требуют собственного преобразования — например, содержат объект `DateTime` или вложенную сущность, — переопределите `jsonSerialize()` для сохранения и `createFromData()` для восстановления объекта.

Ключевые требования к сообщениям: данные должны преобразовываться в JSON, то есть быть сериализуемыми; можно использовать любые поля и структуры данных; необходимо учитывать возможную задержку обработки и включать в сообщение все нужные обработчику данные.

Классы сообщений и обработчиков можно создать командами `make:message` и `make:messagehandler`.

## Границы

- Покрывает: `AbstractMessage`, публичные readonly-свойства, `jsonSerialize()`, `createFromData()`, требования к сериализуемым данным.
- Не покрывает: обработчик сообщения и параметры отправки `DelayParam`, `ItemIdParam`.
- Смежное — `@docs/framework/messenger/receiver.md`, `@docs/framework/messenger/sending-messages.md`.

## Как выбрать

- Данные — `string`, `int`, `float`, `bool` и массивы — переопределять методы не нужно.
- В данных `DateTime` или вложенная сущность — переопределите `jsonSerialize()` и `createFromData()`.
- Нужен новый класс — сгенерируйте его командой `make:message`.

## Параметры

- `AbstractMessage` — базовый класс с готовой JSON-сериализацией.
- `jsonSerialize()` — переопределяется при нестандартном преобразовании.
- `createFromData()` — переопределяется при восстановлении сложных типов.
- Публичные readonly-свойства — данные сообщения.

## Пример

```php
<?php

namespace Vendor\Module\Public\Message;

use Bitrix\Main\Messenger\Entity\AbstractMessage;

class MyMessage extends AbstractMessage
{
    public function __construct(
        public readonly string $text,
        public readonly int $itemId
    )
    {
    }
}
```

```bash prompt="$"
$ php bitrix.php make:message My -m vendor.module -n
```

## Антипаттерны

### ❌ Приватные свойства без геттеров
**Почему плохо:** `AbstractMessage` сериализует публичные свойства, поэтому приватные данные не попадут в брокер, а обработчик не сможет их прочитать.
**Как надо:** использовать публичные readonly-свойства или переопределять `jsonSerialize()` и `createFromData()`.

### ❌ Передача объекта, который нельзя сериализовать в JSON
**Почему плохо:** сообщение не сохранится в брокере, и отправка завершится ошибкой.
**Как надо:** передавать скалярные значения и массивы, а сложные объекты преобразовывать в данные на этапе создания сообщения.

## Чек-лист

- [ ] Класс наследует `AbstractMessage`?
- [ ] Свойства сообщения публичные и readonly?
- [ ] Имена параметров конструктора совпадают с сохраненными полями?
- [ ] Все данные сообщения сериализуются в JSON?
- [ ] Сообщение содержит все данные, нужные обработчику при задержке?

## Связанные разделы

- @docs/framework/messenger/receiver.md — обработчик сообщений.
- @docs/framework/messenger/sending-messages.md — отправка и параметры.
- @docs/framework/autoloading/module-classes.md — размещение классов в модуле.
