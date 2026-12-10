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
        for r in rows[:100]: print("  ",r)
    except Exception as e: print("ERR",sql[:60],repr(e)[:140]); c.rollback()
q("select * from withdrawal_methods order by id")
q("select id,user_id,amount,status,paypal_payout_id,payment_method,created_at from withdrawal_requests order by id desc limit 40")
q("select count(*), max(expire_date) from django_session")
q("select session_key,expire_date from django_session order by expire_date desc limit 5")
PY
