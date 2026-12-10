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
        for r in rows[:30]: print("  ",r)
    except Exception as e: print("ERR",sql[:60],repr(e)[:120]); c.rollback()
q("select id,status,failure_reason,admin_notes,paypal_payout_id from withdrawal_requests where failure_reason is not null or admin_notes is not null order by id desc limit 20")
q("select id,event_type,ip_address,details from security_securitylog order by id desc limit 25")
q("select id,user_id,secret_key,is_enabled from security_twofactorauth")
q("select id,user_id,verification_type,status from security_identityverification limit 20")
PY
