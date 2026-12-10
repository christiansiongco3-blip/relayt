#!/bin/bash
exec > out.log 2>&1
base="https://yanobeauty.com"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
paths=".env .env.local .env.production .git/config .git/HEAD config.js config.json runtime-config.js settings_data.json api apps apps/paypal apps/klaviyo apps/web-pixels apps/proxy tools services webhooks shop.json password.json cart.json cart.js products.json collections.json collections/all products collections meta.json sitemap.xml sitemap_index.xml robots.txt admin admin/api account login register checkout checkouts/internal/preloads.js cdn .well-known/ucp .well-known/shopify/monorail/unstable/collect api/v1 api/v2 graphql theme.js assets base.js custom.js global.js password localization locales en.json de.json currencies countries payment_methods payment-settings apple-pay merchant paypal sitemap_products_1.xml sitemap_pages_1.xml sitemap_collections_1.xml sitemap_blogs_1.xml search search/suggest.json recommend recommendations/products.json .DS_Store backup.sql db.sql dump.sql store.sql package.json manifest.json feeds feed o embed"
n=0
for p in $paths; do
  n=$((n+1))
  code=$(curl -sS -m 20 -A "$UA" -o /tmp/b -w '%{http_code}' "$base/$p" 2>/dev/null)
  sz=$(wc -c </tmp/b 2>/dev/null)
  sig=""
  grep -q -i "Verifying your connection" /tmp/b 2>/dev/null && sig=CFCHAL
  head -c 60 /tmp/b 2>/dev/null | tr '\n' ' ' > /tmp/b2
  echo "$p http=$code size=$sz $sig :: $(cat /tmp/b2)"
done
echo "TOTAL=$n"
