#!/usr/bin/env bash
mkdir -p out8
exec > >(tee out8.log) 2>&1
echo "start $(date -u) ip=$(curl -sS -m 10 https://api.ipify.org)"
UA='Mozilla/5.0 (Linux; Android 13) Chrome/124 Mobile'
n=0
while read -r e; do
  [ -z "$e" ] && continue
  n=$((n+1)); [ $n -gt 60 ] && break
  for base in "https://pay.coupang.com" "https://pay.coupang.com/join"; do
    code=$(curl -sS -m 15 -A "$UA" -o "out8/b$(echo "$base$e"|md5sum|cut -c1-8).body" -w '%{http_code} %{size_download}' "$base/$e" || echo FAIL)
    echo "$base/$e -> $code"
  done
done <<'L'
v1
v2
v3
beta
alpha
latest
stable
legacy
internal
external
public
private
open
closed
api
rest
graphql
grpc
soap
xmlrpc
jsonrpc
openapi.json
swagger.json
swagger-ui
api-docs
docs
redoc
graphiql
playground
altair
voyager
introspection
schema
schemas
metadata
discovery
health
healthz
ready
live
ping
status
version
info
config
settings
metrics
traces
users
user
usersearch
accounts
account
profiles
profile
sessions
tokens
auth
login
logout
L
echo "--- non403 ---"
grep -vE ' -> 403 ' out8.log | grep -E ' -> ' | head -40
echo "--- grep secret in out8 ---"
grep -rniE 'paypal|client_secret|adyen|stripe|sk_live|linepay|token' out8/ --include='*.body' 2>/dev/null | head -40
echo done $(date -u)
