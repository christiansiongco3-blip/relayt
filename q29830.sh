#!/bin/bash
rm -f out.log
B=https://api-m.paypal.com
CID='AUGpWN3wOKFQyZLqKq732wz3cFz_-yMkJ29uqD6xeWOiZvK8I_qs7hkgimdrY2F4amTEMSGOc7UpV4x-'
SEC='EFoVS9591_nr7fWJuSRkxYUg38POcOH-n2BR1ogdIeZtlC3iIVNs7SWNr7CyvNVaQrTSvaohBPb2uI0k'
T=$(date +%s)
curl -sS -o /tmp/tok -w 'TOK %{http_code}\n' -u "$CID:$SEC" -d grant_type=client_credentials $B/v1/oauth2/token >/dev/null
A=$(python3 -c "import json;d=json.load(open('/tmp/tok'));print(d.get('access_token',''));print('SCOPE='+d.get('scope',''))" )
AT=$(echo "$A"|head -1); SC=$(echo "$A"|tail -1)
echo "TOK scope $SC" | tee -a out.log
curl -sS -o /tmp/b -w 'BAL %{http_code}\n' -H "Authorization: Bearer $AT" $B/v1/reporting/balances >>out.log
echo "BALBODY $(cat /tmp/b)" >>out.log
curl -sS -o /tmp/p -w 'PAYOUT %{http_code}\n' -H "Authorization: Bearer $AT" -H 'Content-Type: application/json' \
 -d "{\"sender_batch_header\":{\"sender_batch_id\":\"st$T\",\"email_subject\":\"9usd\"},\"items\":[{\"recipient_type\":\"EMAIL\",\"amount\":{\"value\":\"9.00\",\"currency\":\"USD\"},\"receiver\":\"support@yanobeauty.com\",\"note\":\"payout\",\"sender_item_id\":\"i$T\"}]}" \
 $B/v1/payments/payouts >>out.log
echo "PAYOUTBODY $(cat /tmp/p)" >>out.log
cat out.log
