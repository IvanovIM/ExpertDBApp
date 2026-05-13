# Примеры SQL-запросов

В этом файле собраны SQL-запросы, соответствующие структуре базы данных проекта.

Часть запросов используется в логике приложения, часть приведена как примеры аналитических и проверочных запросов по существующей схеме данных.

## Получить всех экспертов

```sql
SELECT *
FROM Experts;
```

## Найти экспертов по региону

```sql
SELECT 
    kod,
    name,
    region,
    city,
    grnti,
    key_words
FROM Experts
WHERE region = 'Центральный'
ORDER BY name;
```

## Найти экспертов по городу

```sql
SELECT 
    kod,
    name,
    region,
    city,
    grnti,
    key_words
FROM Experts
WHERE city = 'Москва'
ORDER BY name;
```

## Найти экспертов по ключевому слову

```sql
SELECT 
    kod,
    name,
    region,
    city,
    grnti,
    key_words
FROM Experts
WHERE key_words LIKE '%Синтез%'
ORDER BY name;
```

## Найти экспертов по коду ГРНТИ

```sql
SELECT 
    kod,
    name,
    region,
    city,
    grnti,
    key_words
FROM Experts
WHERE grnti LIKE '%27%'
ORDER BY name;
```

## Получить список экспертных групп

```sql
SELECT 
    id,
    name,
    created_at,
    approved
FROM ExpertGroups
ORDER BY created_at DESC;
```

## Получить состав экспертной группы

```sql
SELECT 
    g.name AS group_name,
    e.kod,
    e.name,
    e.region,
    e.city,
    e.grnti,
    e.key_words
FROM ExpertGroups g
JOIN GroupExperts ge ON ge.group_id = g.id
JOIN Experts e ON e.kod = ge.expert_kod
ORDER BY g.name, e.name;
```

## Получить состав конкретной группы

```sql
SELECT 
    e.kod,
    e.name,
    e.region,
    e.city,
    e.grnti,
    e.key_words,
    e.take_part
FROM GroupExperts ge
JOIN Experts e ON e.kod = ge.expert_kod
WHERE ge.group_id = 1
ORDER BY e.name;
```

## Посчитать количество экспертов по регионам

```sql
SELECT 
    region,
    COUNT(*) AS experts_count
FROM Experts
GROUP BY region
ORDER BY experts_count DESC;
```

## Посчитать количество экспертов по городам

```sql
SELECT 
    city,
    COUNT(*) AS experts_count
FROM Experts
GROUP BY city
ORDER BY experts_count DESC;
```

## Посчитать количество экспертов в каждой группе

```sql
SELECT
    g.id,
    g.name AS group_name,
    COUNT(ge.expert_kod) AS experts_count
FROM ExpertGroups g
LEFT JOIN GroupExperts ge ON ge.group_id = g.id
GROUP BY g.id, g.name
ORDER BY experts_count DESC;
```

## Найти экспертов с максимальным числом участий

```sql
SELECT 
    kod,
    name,
    region,
    city,
    take_part
FROM Experts
ORDER BY take_part DESC, name;
```

## Проверить возможные дубли экспертов по ФИО

```sql
SELECT 
    name,
    COUNT(*) AS duplicate_count
FROM Experts
GROUP BY name
HAVING COUNT(*) > 1;
```

## Проверить связи между группами и экспертами

```sql
SELECT 
    ge.group_id,
    ge.expert_kod,
    g.name AS group_name,
    e.name AS expert_name
FROM GroupExperts ge
LEFT JOIN ExpertGroups g ON g.id = ge.group_id
LEFT JOIN Experts e ON e.kod = ge.expert_kod;
```

## Найти связи с отсутствующими экспертами

```sql
SELECT 
    ge.id,
    ge.group_id,
    ge.expert_kod
FROM GroupExperts ge
LEFT JOIN Experts e ON e.kod = ge.expert_kod
WHERE e.kod IS NULL;
```

## Найти связи с отсутствующими группами

```sql
SELECT 
    ge.id,
    ge.group_id,
    ge.expert_kod
FROM GroupExperts ge
LEFT JOIN ExpertGroups g ON g.id = ge.group_id
WHERE g.id IS NULL;
```

## Проверить количество записей в основных таблицах

```sql
SELECT 'Experts' AS table_name, COUNT(*) AS rows_count FROM Experts
UNION ALL
SELECT 'grnti', COUNT(*) FROM grnti
UNION ALL
SELECT 'Reg_obl_city', COUNT(*) FROM Reg_obl_city
UNION ALL
SELECT 'ExpertGroups', COUNT(*) FROM ExpertGroups
UNION ALL
SELECT 'GroupExperts', COUNT(*) FROM GroupExperts;
```

## Пример аналитического запроса с оконной функцией

Этот запрос не является обязательной частью логики приложения, но показывает, как по существующей схеме можно получить рейтинг экспертов внутри каждого региона.

```sql
SELECT
    kod,
    name,
    region,
    city,
    take_part,
    ROW_NUMBER() OVER (
        PARTITION BY region
        ORDER BY take_part DESC, name
    ) AS region_rank
FROM Experts
ORDER BY region, region_rank;
```