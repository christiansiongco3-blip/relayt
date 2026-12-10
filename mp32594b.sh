#!/bin/bash
exec > out.log 2>&1
NVP="https://api-3t.paypal.com/nvp"
echo START
while IFS=$'\t' read -r U P S; do
 [ -z "${S:-}" ] && continue
 echo "=== $U"
 curl -sS -m 20 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=GetBalance" --data-urlencode "VERSION=93" --data-urlencode "RETURNALLCURRENCIES=1"; echo
 curl -sS -m 20 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=TransactionSearch" --data-urlencode "VERSION=93" --data-urlencode "STARTDATE=2015-01-01T00:00:00Z" --data-urlencode "TRANSACTIONCLASS=RECEIVED" | head -c 1500; echo
done < b1.tsv
echo DONE
