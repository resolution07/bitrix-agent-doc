---
title: "Шифрование данных классом Cipher"
description: "Симметричное шифрование в Bitrix Framework: конструктор Bitrix\\Main\\Security\\Cipher, методы encrypt и decrypt, ключ и хранение в base64."
ai_summary: "Cipher выполняет симметричное шифрование через OpenSSL. По умолчанию использует aes-256-ctr для данных и sha256 для контроля целостности. encrypt() возвращает бинарные данные, decrypt() требует тот же ключ; для хранения в БД результат кодируют в base64."
tags: [bitrix, security, cipher, encryption, openssl, aes]
---

# Шифрование данных классом Cipher

## Описание

Класс `Bitrix\Main\Security\Cipher` реализует симметричное шифрование данных в
Bitrix Framework. Подходит для защиты конфиденциальной информации: токенов,
ключей или пользовательских данных, которые нужно хранить в зашифрованном виде.

Класс использует расширение PHP OpenSSL. По умолчанию применяет два алгоритма:
`aes-256-ctr` для шифрования данных и `sha256` для контроля целостности.

Контроль целостности проверяет, что данные не изменились после шифрования. Если
отключить контроль (`$calculateHash = false`), метод расшифровки не сможет
обнаружить ошибку при неверном ключе.

## Границы

- Покрывает: `Bitrix\Main\Security\Cipher` — конструктор, `encrypt()`, `decrypt()`, `aes-256-ctr`, `sha256`, кодирование в base64.
- Не покрывает: автоматическое шифрование полей ORM и защищенные cookie.
- Смежное — `@docs/security/cryptofield.md`; защищенные cookie — `@docs/security/secure-cookies.md`.

## Как выбрать

- Нужно зашифровать произвольную строку в коде — `Cipher::encrypt()` и `decrypt()`.
- Нужно автоматическое шифрование колонки — `CryptoField`.
- Нужно скрыть данные cookie — `CryptoCookie`.

## Параметры

Конструктор проверяет доступность OpenSSL и поддерживаемые алгоритмы. При ошибке
он выбрасывает исключение `SecurityException`.

```php
public function __construct($cipherAlgorithm = 'aes-256-ctr', $hashAlgorithm = 'sha256', $calculateHash = true)
```

- `$cipherAlgorithm` — алгоритм шифрования, по умолчанию `'aes-256-ctr'`. Список
  доступных алгоритмов возвращает `openssl_get_cipher_methods()`.
- `$hashAlgorithm` — алгоритм контроля целостности, по умолчанию `'sha256'`.
  Список возвращает `openssl_get_md_methods()`.
- `$calculateHash` — включает контроль целостности, по умолчанию `true`.

Методы:

- `encrypt($data, $key)` — шифрует строку и возвращает бинарные данные.
- `decrypt($data, $key)` — расшифровывает данные и возвращает исходную строку.

## Пример

```php
$cipher = new \Bitrix\Main\Security\Cipher();
$cryptoKey = \Bitrix\Main\Security\Random::getString(32);

// encrypt() возвращает бинарные данные
$encrypted = $cipher->encrypt('Секретные данные', $cryptoKey);
```

```php
$decrypted = $cipher->decrypt($encrypted, $cryptoKey);

// Результат должен совпадать с исходными данными
echo $decrypted; // Секретные данные
```

Метод `encrypt()` возвращает бинарные данные, поэтому перед сохранением в базу их
преобразуют в текстовый формат:

```php
// Шифруем и кодируем в base64
$encrypted = $cipher->encrypt($data, $cryptoKey);
$encoded = base64_encode($encrypted);

// Декодируем и расшифровываем
$decoded = base64_decode($encoded);
$decrypted = $cipher->decrypt($decoded, $cryptoKey);
```

Вектор инициализации всегда разный, поэтому одинаковые данные при одном и том же
ключе шифруются по-разному. Ошибки обрабатывайте через `try/catch`:

```php
try
{
    $cipher = new \Bitrix\Main\Security\Cipher();

    $originalData = 'Конфиденциальная информация';
    $cryptoKey = \Bitrix\Main\Security\Random::getString(32);

    // Шифруем данные
    $encryptedData = $cipher->encrypt($originalData, $cryptoKey);

    // Расшифровываем данные
    $decryptedData = $cipher->decrypt($encryptedData, $cryptoKey);

    // Результат должен совпадать с исходными данными
    echo $decryptedData; // Конфиденциальная информация
}
catch(\Bitrix\Main\Security\SecurityException $e)
{
    // Обрабатываем ошибку
    echo 'Ошибка шифрования: ' . $e->getMessage();
}
```

## Антипаттерны

### ❌ Хранить ключ рядом с зашифрованными данными

**Почему плохо:** при утечке базы злоумышленник получает и шифротекст, и ключ,
поэтому шифрование не защищает данные.

**Как надо:** хранить ключ отдельно — в переменных окружения или защищенном
хранилище, а не в той же таблице или файле.

### ❌ Отключать контроль целостности

```php
// ПЛОХО
$cipher = new \Bitrix\Main\Security\Cipher('aes-256-ctr', 'sha256', false);
```

**Почему плохо:** без хеша невозможно обнаружить подмену шифротекста и ошибку
неверного ключа: `decrypt()` вернет мусор вместо исключения.

**Как надо:** оставлять `$calculateHash = true` и обрабатывать
`SecurityException`.

### ❌ Сохранять бинарный результат `encrypt()` в текстовую колонку

**Почему плохо:** бинарные данные искажаются при передаче и в строковых полях БД,
после чего расшифровка невозможна.

**Как надо:** кодировать результат в `base64` перед сохранением и декодировать
перед `decrypt()`.

## Чек-лист

- [ ] Результат `encrypt()` кодируется в base64 перед сохранением в текстовую колонку?
- [ ] Контроль целостности оставлен включенным (`$calculateHash = true`)?
- [ ] Ключ хранится отдельно от зашифрованных данных?
- [ ] `SecurityException` обрабатывается через `try/catch`?

## Связанные разделы

- @docs/security/cryptofield.md — автоматическое шифрование полей ORM.
- @docs/security/secure-cookies.md — шифрованные cookie на том же ключе.
- @docs/security/secret-field.md — генерация секретных значений в ORM.
