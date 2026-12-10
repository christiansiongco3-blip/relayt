#!/bin/bash
set -x
exec >out.log 2>&1
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
B=https://www.jewelenvy.ca
rm -f cj.txt
curl -sS -k -m 25 -A "$UA" -c cj.txt -b cj.txt -L "$B/?add-to-cart=16448" -o /dev/null 2>/dev/null
curl -sS -k -m 30 -A "$UA" -c cj.txt -b cj.txt -L "$B/checkout/" -o co.html 2>/dev/null
echo "=== broad client/merchant/sdk grep ==="
grep -oaE '.{40}(clientId|client_id|client-id|merchantId|merchant_id|merchant-id|"sdk"|payer-id|payerId).{80}' co.html | head -30
echo "--- nonce values"
grep -oaE '"create_order":\{"endpoint":"[^"]+","nonce":"[^"]+"|"ppc-sdk-v6-client-token":\{"endpoint":"[^"]+","nonce":"[^"]+"' co.html | head
echo "=== ppc-sdk-v6-client-token ==="
CN=$(grep -oaE 'sdk-v6-client-token":\{"endpoint":"[^"]+","nonce":"[^"]+"' co.html | grep -oE '[a-f0-9]{10}' | head -1)
echo "cn=$CN"
curl -sS -k -m 25 -A "$UA" -b cj.txt -X POST "$B/?wc-ajax=ppc-sdk-v6-client-token" --data "nonce=$CN" 2>/dev/null | head -c 1500; echo
echo "=== ppc-get-order (latest order 16472) ==="
curl -sS -k -m 25 -A "$UA" -b cj.txt "$B/?wc-ajax=ppc-get-order&order_id=16472" 2>/dev/null | head -c 1500; echo
echo "=== ppc-frontend-log echo test ==="
curl -sS -k -m 25 -A "$UA" -b cj.txt -X POST "$B/?wc-ajax=ppc-frontend-log" --data 'test=1' 2>/dev/null | head -c 400; echo
echo "=== boot.js clientId source ==="
curl -sS -k -m 20 -A "$UA" "$B/wp-content/plugins/woocommerce-paypal-payments/assets/ppcp-sdk-v6-js-boot.js" -o boot.js 2>/dev/null
grep -oaE 'clientId[^,;})]{0,60}|merchantId[^,;})]{0,60}|sdk\.client[^,;})]{0,40}|getClientId[^,;})]{0,40}' boot.js | sort -u | head -20
echo "=== ppcpConfig full if present ==="
grep -oaE 'ppcpConfig[^;]{0,2000}' co.html | head -c 3000
echo end $(date -u)
