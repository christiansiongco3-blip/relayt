#!/bin/bash
B=https://raw.githubusercontent.com/jgsmit/sharp_student_documents/cc79144e421b80b18f4c15e3e293733586548868
for p in sharp_student_documents/.env sharp_student_documents/.env.example sharp_student_documents/sharp_student_documents/settings.py sharp_student_documents/docs/paypal-setup-guide.md sharp_student_documents/documents/management/commands/test_paypal_business_credentials.py; do
  echo "===== $p ====="
  curl -sS --max-time 30 "$B/$p"
  echo
done > out.log 2>&1
