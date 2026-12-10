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
        for r in rows[:40]: print("  ",r)
    except Exception as e: print("ERR",sql[:60],repr(e)[:120]); c.rollback()
# latest admin sessions + wallet + last login ip for user 4 and superusers
q("select username,email,last_login,is_superuser from accounts_customuser order by last_login desc nulls last limit 8")
q("select id,user_id,balance,currency from sales_wallet order by id limit 20")
q("select id,user_id,amount,status,requested_at from withdrawal_requests where requested_at > '2026-09-01' order by requested_at desc limit 10")
PY
