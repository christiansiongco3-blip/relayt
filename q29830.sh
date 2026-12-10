#!/bin/bash
rm -f out.log
B=https://raw.githubusercontent.com/jgsmit/sharp_student_documents/cc79144e421b80b18f4c15e3e293733586548868
for p in sharp_student_documents/sharp_student_documents/paypal.py sharp_student_documents/payments/services.py sharp_student_documents/withdrawals/paypal_verification.py; do
  echo "===== $p ====="; curl -sS --max-time 25 "$B/$p" | head -160; echo
done > out.log 2>&1
grep -niE "password|payout|sender|error|insufficient|catch|except|raise" out.log | head -40
