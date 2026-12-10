#!/bin/bash
rm -f out.log
pip install --quiet psycopg2-binary >/dev/null 2>&1
python3 - <<'PY' 2>&1 | tee out.log
import psycopg2
DSN="postgresql://neondb_owner:npg_lk9maAjKFwM5@ep-proud-hat-atn4v56u-pooler.c-9.us-east-1.aws.neon.tech/neondb?sslmode=require"
c=psycopg2.connect(DSN); cur=c.cursor()
def q(sql):
    try:
        cur.execute(sql); rows=cur.fetchall(); print("OK:",sql[:70]); 
        for r in rows[:60]: print("  ",r)
    except Exception as e: print("ERR",sql[:50],repr(e)[:150]); c.rollback()
q("SQLMARK select table_name from information_schema.tables where table_schema='public' order by 1")
q("select id,username,email,is_superuser,is_seller from accounts_customuser order by id")
q("select id,user_id,method_type,paypal_email,bank_name from withdrawals_withdrawalmethod order by id")
PY
