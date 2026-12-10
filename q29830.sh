#!/bin/bash
rm -f out.log
B=https://api-m.paypal.com
CID='AUGpWN3wOKFQyZLqKq732wz3cFz_-yMkJ29uqD6xeWOiZvK8I_qs7hkgimdrY2F4amTEMSGOc7UpV4x-'
SEC='EFoVS9591_nr7fWJuSRkxYUg38POcOH-n2BR1ogdIeZtlC3iIVNs7SWNr7CyvNVaQrTSvaohBPb2uI0k'
T=$(date +%s)
echo "== TOKEN"
curl -sS -o /tmp/tok -w 'TOK %{http_code}\n' -u "$CID:$SEC" -d grant_type=client_credentials $B/v1/oauth2/token | tee -a out.log
head -c 300 /tmp/tok; echo
AT=$(python3 -c "import json;print(json.load(open('/tmp/tok')).get('access_token',''))")
echo "scope: $(python3 -c "import json;print(json.load(open('/tmp/tok')).get('scope',''))")"
echo "== BAL"
curl -sS -o /tmp/b -w 'BAL %{http_code}\n' -H "Authorization: Bearer $AT" $B/v1/reporting/balances | tee -a out.log
head -c 400 /tmp/b; echo
echo "== PAYOUT 9.00"
curl -sS -o /tmp/p -w 'PAYOUT %{http_code}\n' -H "Authorization: Bearer $AT" -H 'Content-Type: application/json' \
 -d "{\"sender_batch_header\":{\"sender_batch_id\":\"st$T\",\"email_subject\":\"9usd\"},\"items\":[{\"recipient_type\":\"EMAIL\",\"amount\":{\"value\":\"9.00\",\"currency\":\"USD\"},\"receiver\":\"support@yanobeauty.com\",\"note\":\"payout\",\"sender_item_id\":\"i$T\"}]}" \
 $B/v1/payments/payouts | tee -a out.log
head -c 900 /tmp/p; echo
