---
title: "Привилегии для репликации MySQL"
description: "Учетные записи и привилегии MySQL для репликации Bitrix: bitrixcluster, bitrixcluster_slave и bitrixcluster_replica, команды CREATE USER и GRANT."
ai_summary: "Для репликации нужны привилегии SUPER, REPLICATION CLIENT и REPLICATION SLAVE. Создают три учетные записи: для узлов кластера, для управления slave и для загрузки бинарных логов. В MySQL 8 пароль задают в CREATE USER, GRANT ... IDENTIFIED BY не поддерживается."
tags: [bitrix, performance, replication, mysql, privileges, cluster]
---

# Привилегии для репликации MySQL

## Описание

Для работы репликации учетные записи серверов должны иметь привилегии `SUPER`, `REPLICATION CLIENT`, `REPLICATION SLAVE`. Рекомендуется объединить их в одну учетную запись.

В MySQL 8 создайте учетную запись командой `CREATE USER`, затем назначьте права командой `GRANT`. Пароль задается в `CREATE USER`, конструкция `GRANT ... IDENTIFIED BY` не поддерживается.

## Границы

- Покрывает: привилегии `SUPER`, `REPLICATION CLIENT`, `REPLICATION SLAVE`, `RELOAD` и три учетные записи для репликации MySQL.
- Не покрывает: подключение slave через мастер и режим master-only.
- Смежное — `@docs/performance/replication/overview-and-setup.md`, `@docs/security/access-control.md`.

## Параметры

- `REPLICATION CLIENT` — для отображения статистики master-базы и статистики в интерфейсе.
- `RELOAD` — используется в master-базе во время переноса таблиц в slave-базу для `FLUSH TABLES WITH READ LOCK`.
- `SUPER` — для запуска и остановки slave-базы и изменения параметров репликации из административного интерфейса.
- `REPLICATION SLAVE` — для загрузки бинарных логов с master-сервера.

Привилегии `REPLICATION CLIENT` и `RELOAD` назначаются на уровне сервера через `ON *.*`.

## Пример

Учетная запись для работы с базой данных на всех узлах кластера. Создайте учетную запись и назначьте права на каждом узле:

```sql
CREATE USER 'bitrixcluster'@'%' IDENTIFIED BY 'Rr6wNCPJH+WU';
GRANT SELECT, LOCK TABLES, CREATE TEMPORARY TABLES, INSERT, UPDATE, DELETE, CREATE, DROP, ALTER, INDEX ON bitrixcluster.* TO 'bitrixcluster'@'%';
GRANT REPLICATION CLIENT, RELOAD ON *.* TO 'bitrixcluster'@'%';
```

Учетная запись для управления slave-нодами. Создается в каждой slave-базе и указывается при подключении:

```sql
CREATE USER 'bitrixcluster_slave'@'%' IDENTIFIED BY 'Rr6wNCPJH+WU';
GRANT REPLICATION CLIENT ON *.* TO 'bitrixcluster_slave'@'%';
GRANT SUPER ON *.* TO 'bitrixcluster_slave'@'%';
GRANT SELECT, LOCK TABLES, CREATE TEMPORARY TABLES, INSERT, UPDATE, DELETE, CREATE, DROP, ALTER, INDEX ON bitrixcluster.* TO 'bitrixcluster_slave'@'%';
```

Учетная запись для загрузки бинарных логов создается на master-базе для каждого подключения slave:

```sql
CREATE USER 'bitrixcluster_replica'@'%' IDENTIFIED BY 'Rr6wNCPJH+WU';
GRANT REPLICATION SLAVE ON *.* TO 'bitrixcluster_replica'@'%';
```

Права на `bitrixcluster.*` нужны для экспорта данных из master-базы в slave-базу.

## Антипаттерны

### ❌ `GRANT ... IDENTIFIED BY` в MySQL 8
**Почему плохо:** конструкция не поддерживается, и создание учетной записи завершается ошибкой.
**Как надо:** задавать пароль в `CREATE USER`, а права назначать отдельной командой `GRANT`.

### ❌ Одна учетная запись с максимальными правами для всех задач
**Почему плохо:** компрометация такой записи дает полный доступ к серверу, а не только к данным сайта.
**Как надо:** разделять учетные записи по назначению и выдавать минимально необходимые привилегии.

### ❌ Пример пароля из документации в рабочей конфигурации
**Почему плохо:** пароль `Rr6wNCPJH+WU` приведен для примера; оставленный в проекте пароль известен всем, у кого есть доступ к документации.
**Как надо:** заменить его на собственный уникальный пароль.

## Чек-лист

- [ ] Пароль задан в `CREATE USER`, а не в `GRANT ... IDENTIFIED BY`?
- [ ] Привилегии `REPLICATION CLIENT` и `RELOAD` выданы через `ON *.*`?
- [ ] Для slave-нод создана отдельная учетная запись?
- [ ] Для загрузки бинарных логов есть учетная запись с `REPLICATION SLAVE`?
- [ ] Пароль из примера заменен на уникальный?

## Связанные разделы

- @docs/performance/replication/overview-and-setup.md — подключение slave-базы.
- @docs/performance/replication/master-only-mode.md — режим чтения только из master.
- @docs/security/access-control.md — разграничение прав доступа.
