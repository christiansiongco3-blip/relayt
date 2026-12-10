#!/bin/bash
exec > out.log 2>&1
echo PROBE
timeout 45 curl -sS 'https://sourcegraph.com/.api/search/stream?q=context:global+%22X-PAYPAL-APPLICATION-ID%22+count:5&v=V3' -H 'Accept: text/event-stream' | head -c 3000
echo; echo RAWTEST
timeout 20 curl -sS -w ' HTTP=%{http_code}' https://raw.githubusercontent.com/laravel/framework/11.x/README.md | head -c 150
echo; echo DONE
