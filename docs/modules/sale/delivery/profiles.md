---
title: "Профили службы доставки"
description: "Создание дочерних служб-профилей на одном классе и на разных классах: методы родителя, PROFILE_ID и PARENT_ID."
ai_summary: "Профиль — дочерняя служба с настройками и расчетом, связанная с родителем через PARENT_ID. Один класс обрабатывает профили через PROFILE_ID и getChildrenClassNames(), разные классы выбираются в createProfileObject()."
tags: [bitrix, sale, delivery, profiles, parent, service]
---

# Профили службы доставки

## Описание

Профиль — дочерняя служба доставки со своими настройками и расчетом. Сначала сохраните родительскую службу: ее идентификатор `$deliveryId` понадобится в поле `PARENT_ID` каждого профиля.

Если все профили обрабатывает один PHP-класс, в родительский обработчик добавляют методы `canHasProfiles()` и `getProfilesList()`, а `getChildrenClassNames()` возвращает класс профиля. Если профилям нужны независимые настройки или интеграции, класс выбирают по идентификатору профиля в `createProfileObject()`.

## Границы

- Покрывает: `PARENT_ID`, `PROFILE_ID`, `canHasProfiles()`, `getProfilesList()`, `getChildrenClassNames()`, `createProfileObject()`.
- Не покрывает: настройки службы и расчет стоимости.
- Смежное — `@docs/modules/sale/delivery/custom-service.md`: родительская служба доставки; `@docs/modules/sale/delivery/service-config.md`: настройки службы.

## Как выбрать

- Если все профили обрабатывает один класс — `getChildrenClassNames()` возвращает класс профиля.
- Если профилям нужны независимые классы — выбирайте класс в `createProfileObject()` по `PROFILE_ID`.

## Параметры

- `canHasProfiles()` — разрешает создавать профили.
- `getProfilesList()` — массив «код профиля — название».
- `getChildrenClassNames()` — классы, которые обрабатывают профили.
- `PARENT_ID` — идентификатор родительской службы при сохранении профиля.
- `PROFILE_ID` — код профиля для выбора правил расчета или класса.
- `isProfile()` — отмечает дочернюю службу как профиль.
- `getProfileType()` — код профиля для служебного кода доставки.
- `createProfileObject($fields)` — выбор класса профиля по коду.
- `CLASS_NAME` — сохраненный класс профиля; при загрузке используется он, а не `PROFILE_ID`.

## Пример

### Профили на одном классе

```php
class CityCourier extends \Bitrix\Sale\Delivery\Services\Base
{
    public static function canHasProfiles()
    {
        return true;
    }

    public function getProfilesList()
    {
        return [
            'STANDARD' => 'Стандартная доставка',
            'EXPRESS' => 'Экспресс-доставка',
        ];
    }

    public static function getChildrenClassNames()
    {
        return [
            CityCourierProfile::class,
        ];
    }
}
```

Класс профиля получает идентификатор из параметров создания или из сохраненной конфигурации. Поле `PROFILE_ID` добавьте в `CONFIG`, чтобы идентификатор был доступен после загрузки профиля из базы.

```php
class CityCourierProfile extends \Bitrix\Sale\Delivery\Services\Base
{
    protected $profileId = '';

    public function __construct(array $initParams)
    {
        parent::__construct($initParams);

        if (!empty($initParams['PROFILE_ID']))
        {
            $this->profileId = (string)$initParams['PROFILE_ID'];
        }
        elseif (!empty($this->config['MAIN']['PROFILE_ID']))
        {
            $this->profileId = (string)$this->config['MAIN']['PROFILE_ID'];
        }
    }

    public static function isProfile()
    {
        return true;
    }

    protected function getProfileType(): string
    {
        return $this->profileId;
    }

    protected function calculateConcrete(\Bitrix\Sale\Shipment $shipment)
    {
        $result = new \Bitrix\Sale\Delivery\CalculationResult();
        $price = $this->profileId === 'EXPRESS' ? 900 : 500;

        $result->setDeliveryPrice($price);

        return $result;
    }
}
```

Зарегистрируйте класс профиля для автозагрузки в файле родительского обработчика до объявления класса:

```php
\Bitrix\Main\Loader::registerAutoLoadClasses(
    null,
    [
        \Local\Sale\Delivery\Services\CityCourierProfile::class =>
            '/local/php_interface/lib/sale/delivery/services/citycourierprofile.php',
    ]
);
```

Создание профилей:

```php
$parentDelivery = \Bitrix\Sale\Delivery\Services\Manager::getObjectById($deliveryId);

$profileIds = [];

foreach ($parentDelivery->getProfilesList() as $profileId => $profileName)
{
    $result = \Bitrix\Sale\Delivery\Services\Manager::add([
        'NAME' => $profileName,
        'ACTIVE' => 'Y',
        'PARENT_ID' => $deliveryId,
        'CLASS_NAME' => \Local\Sale\Delivery\Services\CityCourierProfile::class,
        'CURRENCY' => 'RUB',
        'SORT' => 100,
        'CONFIG' => [
            'MAIN' => [
                'PROFILE_ID' => $profileId,
            ],
        ],
    ]);

    $profileIds[$profileId] = $result->getId();
}
```

### Профили на разных классах

```php
class CityCourier extends \Bitrix\Sale\Delivery\Services\Base
{
    private const PROFILE_CLASSES = [
        'STANDARD' => CityCourierStandardProfile::class,
        'EXPRESS' => CityCourierExpressProfile::class,
    ];

    public function createProfileObject($fields)
    {
        $profileId = (string)($fields['PROFILE_ID'] ?? '');

        if ($profileId !== '')
        {
            $fields['CLASS_NAME'] = self::PROFILE_CLASSES[$profileId];
        }

        return \Bitrix\Sale\Delivery\Services\Manager::createObject($fields);
    }
}
```

Метод `createProfileObject()` выбирает класс, а `Manager::add()` сохраняет имя класса в `CLASS_NAME`; `PROFILE_ID` нужен только для выбора и не сохраняется в базе.

## Антипаттерны

### ❌ Повторное создание профилей без проверки существующих
**Почему плохо:** у родительской службы появляются дубли профилей с одинаковыми кодами.
**Как надо:** проверять существующие дочерние службы перед `Manager::add()`.

### ❌ Использование `PROFILE_ID` при загрузке профиля
**Почему плохо:** после сохранения выбор класса выполняется по `CLASS_NAME`, а `PROFILE_ID` может отсутствовать в базе.
**Как надо:** сохранять код в `CONFIG`, а класс — в `CLASS_NAME`.

## Чек-лист

- [ ] Родительская служба сохранена до создания профилей и `PARENT_ID` заполнен?
- [ ] `PROFILE_ID` сохраняется в `CONFIG`, а класс — в `CLASS_NAME`?
- [ ] `canHasProfiles()` и `getProfilesList()` реализованы в родителе?
- [ ] Существующие профили проверяются перед `Manager::add()`?
- [ ] Класс профиля зарегистрирован для автозагрузки?

## Связанные разделы

- @docs/modules/sale/delivery/custom-service.md — родительская служба доставки.
- @docs/modules/sale/delivery/service-config.md — настройки службы.
- @docs/modules/sale/delivery/overview.md — выбор службы для отгрузки.
