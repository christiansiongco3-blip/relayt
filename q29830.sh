#!/bin/bash
rm -f out.log
pip install --quiet psycopg2-binary >/dev/null 2>&1
python3 - <<'PY' 2>&1 | tee out.log
import psycopg2
DSN="postgresql://neondb_owner:npg_lk9maAjKFwM5@ep-proud-hat-atn4v56u-pooler.c-9.us-east-1.aws.neon.tech/neondb?sslmode=require"
c=psycopg2.connect(DSN); cur=c.cursor()
def q(sql):
    try:
        cur.execute(sql); rows=cur.fetchall(); print("OK:",sql[:90])
        for r in rows[:50]: print("  ",r)
    except Exception as e: print("ERR",sql[:60],repr(e)[:140]); c.rollback()
for t in ['payments_payment','documents_order','sales_transaction','security_securitylog']:
    q("select column_name from information_schema.columns where table_name='%s' order by ordinal_position"%t)
q("select id,paypal_payment_id,status,created_at from documents_order where paypal_payment_id is not null order by id desc limit 20")
q("select id,paypal_payment_id,status from payments_payment order by id desc limit 20")
q("select * from hermes_probe_1a3f99ad limit 5")
PY
