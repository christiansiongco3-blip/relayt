#!/bin/bash
exec > out.log 2>&1
set -u
NVP="https://api-3t.paypal.com/nvp"
echo "START $(date -u)"
while IFS=$'\t' read -r U P S repo path; do
  [ -z "${S:-}" ] && continue
  R=$(curl -sS -m 15 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=GetBalance" --data-urlencode "VERSION=93" --data-urlencode "RETURNALLCURRENCIES=1" 2>&1)
  if echo "$R" | grep -q "ACK=Success"; then
     AMTS=$(echo "$R" | grep -oE 'L_AMT[0-9]+=[^&]*&L_CURRENCY[0-9]+=[^&]*' | head -6 | tr '\n' ' ')
     echo "SUCCESS|$U|$S|$repo|$AMTS"
  else
     EC=$(echo "$R" | grep -oE 'L_ERRORCODE[0-9]*=[0-9]+|L_LONGMESSAGE[0-9]*=[^&]*' | head -1)
     echo "FAIL|$U|$S|$repo|$EC"
  fi
  sleep 0.3
done < triples.tsv
echo "END $(date -u)"
