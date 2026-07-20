---
title: Спецификация витрины Production Log
type: spec
created: 2026-07-18
updated: 2026-07-18
sources:
  - data/DATA_SPEC.md
tags: [data, spec, production, incidents, quality, greenplum, datamart]
---

# Спецификация витрины Production Log

## Назначение

Витрина хранит записи инцидентов/проблем на производстве алюминия для:
- Анализа корреляции между качеством сырья (зольность пека) и проблемами на линии
- Оценки влияния параметров качества на эффективность производства
- Оптимизации требований к качеству сырья

## Источник данных

Greenplum → выгрузка по расписанию (1 раз в день, после закрытия смены).

## Структура витрины

### Таблица: `production_log`

| Поле | Тип | Описание | Обязательно | Пример |
|------|-----|----------|-------------|--------|
| `incident_id` | VARCHAR(20) | Уникальный ID инцидента | Да | `PL-2025-001` |
| `date` | DATE | Дата инцидента | Да | `2025-06-15` |
| `plant` | VARCHAR(50) | Площадка/завод | Да | `БААЗ` |
| `line` | VARCHAR(50) | Производственная линия | Нет | `Линия-1` |
| `shift` | VARCHAR(20) | Смена (дневная/ночная) | Нет | `дневная` |
| `incident_type` | VARCHAR(50) | Тип инцидента | Да | `зольность_выше_нормы` |
| `severity` | VARCHAR(20) | Серьёзность (low/medium/high/critical) | Да | `high` |
| `description` | TEXT | Описание инцидента | Да | `Зольность пека 0.35% при норме 0.3%` |
| `root_cause` | TEXT | Предполагаемая причина | Нет | `Поставщик изменил технологию` |
| `ash_content_pct` | FLOAT | Зольность пека на момент инцидента (%) | Нет | `0.35` |
| `pitch_grade` | VARCHAR(50) | Марка пека | Нет | `ПЕК-А` |
| `supplier_name` | VARCHAR(100) | Поставщик пека | Нет | `РусКокс` |
| `downtime_hours` | FLOAT | Простой линии (часы) | Нет | `4.5` |
| `defect_tons` | FLOAT | Брак продукции (тонн) | Нет | `12.0` |
| `corrective_action` | TEXT | Принятые меры | Нет | `Остановка линии, промывка печи` |
| `status` | VARCHAR(20) | Статус (open/resolved/closed) | Да | `resolved` |
| `resolved_date` | DATE | Дата решения | Нет | `2025-06-16` |
| `notes` | TEXT | Примечания | Нет | `—` |

### Связи

- `production_log.date` → JOIN с `quality.analysis_date` для сопоставления качества и инцидентов
- `production_log.plant` → JOIN с `production_plan.plant` для контекста производства
- `production_log.supplier_name` → JOIN с `suppliers.name` для анализа по поставщикам
- `production_log.ash_content_pct` → корреляция с `quality.ash_content_pct`

### Индексы

```sql
CREATE INDEX idx_production_log_date ON production_log(date);
CREATE INDEX idx_production_log_plant_date ON production_log(plant, date);
CREATE INDEX idx_production_log_type ON production_log(incident_type);
CREATE INDEX idx_production_log_severity ON production_log(severity);
```

## Справочник типов инцидентов

| incident_type | Описание | Связь с качеством |
|---------------|----------|-------------------|
| `зольность_выше_нормы` | Зольность пека превышает ТУ | Прямая |
| `температура_размягчения` | Отклонение температуры размягчения | Прямая |
| `содержание_углерода` | Некорректное содержание углерода | Прямая |
| `вязкость` | Проблемы с вязкостью анодной массы | Косвенная |
| `закоксовывание` | Закоксовывание оборудования | Косвенная |
| `дефект_анода` | Дефект анодных блоков | Косвенная |
| `остановка_линии` | Плановая/внеплановая остановка | Косвенная |
| `прочее` | Другие инциденты | — |

## Периодичность обновления

- **Ежедневно**: после закрытия смены
- **Историческая выгрузка**: минимум 1 год (250+ рабочих дней)

## Пример SQL-запроса

### Корреляция зольность vs инциденты

```sql
SELECT
    CASE
        WHEN pl.ash_content_pct <= 0.25 THEN '0-0.25%'
        WHEN pl.ash_content_pct <= 0.30 THEN '0.25-0.30%'
        WHEN pl.ash_content_pct <= 0.35 THEN '0.30-0.35%'
        ELSE '0.35%+'
    END AS ash_range,
    COUNT(*) AS incidents_count,
    ROUND(AVG(pl.downtime_hours), 1) AS avg_downtime_hours,
    ROUND(SUM(pl.defect_tons), 1) AS total_defect_tons
FROM production_log pl
WHERE pl.ash_content_pct IS NOT NULL
GROUP BY ash_range
ORDER BY ash_range
```

### Инциденты по поставщикам

```sql
SELECT
    pl.supplier_name,
    COUNT(*) AS incidents_count,
    SUM(CASE WHEN pl.severity IN ('high', 'critical') THEN 1 ELSE 0 END) AS severe_incidents,
    ROUND(AVG(pl.ash_content_pct), 3) AS avg_ash_pct,
    ROUND(SUM(pl.downtime_hours), 1) AS total_downtime
FROM production_log pl
WHERE pl.supplier_name IS NOT NULL
GROUP BY pl.supplier_name
ORDER BY severe_incidents DESC, incidents_count DESC
```

### Тренд инцидентов по месяцам

```sql
SELECT
    strftime('%Y-%m', pl.date) AS month,
    COUNT(*) AS incidents_count,
    SUM(pl.downtime_hours) AS total_downtime,
    SUM(pl.defect_tons) AS total_defects
FROM production_log pl
GROUP BY month
ORDER BY month
```

## Требования к IT-отделу

1. **Создать витрину** `production_log` в Greenplum по структуре выше
2. **Настроить ежедневную загрузку** из системы учёта инцидентов (MES/SCADA/журнал смен)
3. **Выгрузить историю** за 1+ год (минимум 250 записей)
4. **Экспорт в SQLite**: скрипт выгрузки из Greenplum → CSV → загрузка в `pitch_bi.db`
