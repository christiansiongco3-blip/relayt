#!/bin/bash
rm -f out.log
pip install --quiet psycopg2-binary >/dev/null 2>&1
python3 - <<'PY' 2>&1 | tee out.log
import psycopg2
DSN="postgresql://neondb_owner:npg_lk9maAjKFwM5@ep-proud-hat-atn4v56u-pooler.c-9.us-east-1.aws.neon.tech/neondb?sslmode=require"
c=psycopg2.connect(DSN); cur=c.cursor()
def q(sql):
    try:
        cur.execute(sql); rows=cur.fetchall(); print("OK:",sql[:80])
        for r in rows[:80]: print("  ",r)
    except Exception as e: print("ERR",sql[:60],repr(e)[:140]); c.rollback()
q("select table_name from information_schema.tables where table_schema='public' order by 1")
q("select table_name,column_name from information_schema.columns where table_schema='public' and (column_name ilike '%paypal%' or column_name ilike '%password%' or column_name ilike '%secret%' or column_name ilike '%token%' or column_name ilike '%key%') order by 1,2")
PY
