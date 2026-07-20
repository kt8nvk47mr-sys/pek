"""
Скрипт для исследования структуры Greenplum и поиска таблиц с LME данными.

Запуск:
    python scripts/explore_greenplum.py --host gp-host --port 5432 --db mydb --user myuser --password mypass

Или через переменные окружения:
    export GP_HOST=gp-host
    export GP_PORT=5432
    export GP_DB=mydb
    export GP_USER=myuser
    export GP_PASS=mypass
    python scripts/explore_greenplum.py
"""
import argparse
import os
import sys

try:
    import psycopg2
except ImportError:
    print("ERROR: psycopg2 не установлен. Выполните:")
    print("  pip install psycopg2-binary")
    sys.exit(1)


def explore(host, port, dbname, user, password):
    print(f"Подключение к Greenplum: {host}:{port}/{dbname}...")
    conn = psycopg2.connect(
        host=host, port=port, dbname=dbname, user=user, password=password
    )
    cur = conn.cursor()

    # 1. Поиск таблиц с LME / aluminum / алюминий
    print("\n=== Таблицы с ключевыми словами LME / aluminum / алюминий ===")
    cur.execute("""
        SELECT schemaname, tablename
        FROM pg_tables
        WHERE tablename ILIKE '%lme%'
           OR tablename ILIKE '%aluminum%'
           OR tablename ILIKE '%алюмин%'
           OR tablename ILIKE '%metal%'
           OR tablename ILIKE '%commodity%'
        ORDER BY schemaname, tablename
    """)
    rows = cur.fetchall()
    if rows:
        for schema, table in rows:
            print(f"  {schema}.{table}")
    else:
        print("  (не найдено)")

    # 2. Поиск столбцов с LME / price / цена
    print("\n=== Столбцы с ключевыми словами LME / price / цена ===")
    cur.execute("""
        SELECT schemaname, tablename, column_name, data_type
        FROM information_schema.columns
        WHERE column_name ILIKE '%lme%'
           OR column_name ILIKE '%aluminum%'
           OR column_name ILIKE '%алюмин%'
           OR column_name ILIKE '%price%'
           OR column_name ILIKE '%цена%'
        ORDER BY schemaname, tablename, ordinal_position
    """)
    rows = cur.fetchall()
    if rows:
        for schema, table, col, dtype in rows:
            print(f"  {schema}.{table}.{col} ({dtype})")
    else:
        print("  (не найдено)")

    # 3. Поиск представлений (views) с LME
    print("\n=== Представления (views) с LME ===")
    cur.execute("""
        SELECT schemaname, viewname
        FROM pg_views
        WHERE viewname ILIKE '%lme%'
           OR viewname ILIKE '%aluminum%'
           OR viewname ILIKE '%алюмин%'
        ORDER BY schemaname, viewname
    """)
    rows = cur.fetchall()
    if rows:
        for schema, view in rows:
            print(f"  {schema}.{view}")
    else:
        print("  (не найдено)")

    # 4. Показать все схемы
    print("\n=== Все схемы ===")
    cur.execute("""
        SELECT schema_name
        FROM information_schema.schemata
        WHERE schema_name NOT LIKE 'pg_%'
          AND schema_name != 'information_schema'
        ORDER BY schema_name
    """)
    for (schema,) in cur.fetchall():
        print(f"  {schema}")

    # 5. Показать все таблицы в основных схемах (public, dwh, ods, etc.)
    print("\n=== Таблицы в основных схемах ===")
    cur.execute("""
        SELECT schemaname, tablename
        FROM pg_tables
        WHERE schemaname IN ('public', 'dwh', 'ods', 'staging', 'mart', 'analytics', 'finance', 'trading')
        ORDER BY schemaname, tablename
        LIMIT 100
    """)
    rows = cur.fetchall()
    if rows:
        for schema, table in rows:
            print(f"  {schema}.{table}")
    else:
        print("  (нет таблиц в основных схемах)")

    cur.close()
    conn.close()
    print("\n=== Готово ===")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Исследование Greenplum")
    parser.add_argument("--host", default=os.getenv("GP_HOST"), help="Хост Greenplum")
    parser.add_argument("--port", default=os.getenv("GP_PORT", "5432"), help="Порт")
    parser.add_argument("--db", default=os.getenv("GP_DB"), help="Имя БД")
    parser.add_argument("--user", default=os.getenv("GP_USER"), help="Пользователь")
    parser.add_argument("--password", default=os.getenv("GP_PASS"), help="Пароль")
    args = parser.parse_args()

    if not all([args.host, args.db, args.user, args.password]):
        print("ERROR: Укажите все параметры подключения (--host, --db, --user, --password)")
        print("Или задайте переменные окружения: GP_HOST, GP_PORT, GP_DB, GP_USER, GP_PASS")
        sys.exit(1)

    explore(args.host, args.port, args.db, args.user, args.password)
