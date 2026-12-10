import json, re, sys
import requests
requests.packages.urllib3.disable_warnings()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept": "text/html,application/json,*/*"})
def log(*a): print(*a, flush=True)
def get(url, timeout=20, **kw):
    try: return S.get(url, timeout=timeout, verify=False, allow_redirects=True, **kw)
    except Exception as e: return e
def post(url, data=None, timeout=20):
    try: return S.post(url, data=data, timeout=timeout, verify=False, allow_redirects=True)
    except Exception as e: return e
PATHS = ["/","/robots.txt","/sitemap.xml","/feed/","/wp-json/","/wp-json/wp/v2/users",
 "/wp-login.php","/xmlrpc.php","/.git/config","/.git/HEAD","/.env","/.env.bak",
 "/wp-config.php.bak","/wp-config.php~","/wp-content/debug.log","/wp-content/uploads/",
 "/.well-known/security.txt","/readme.html","/license.txt","/composer.json",
 "/wp-json/wc/store","/wp-json/woocommerce-paypal-payments","/wp-content/plugins/",
 "/checkout/","/shop/","/my-account/","/cart/","/?rest_route=/","/wp-sitemap.xml",
 "/seeds_def1.php","/_config/seeds_def1.php","/config/seeds_def1.php","/app/","/office/",
 "/login/","/seedfinder/","/phpinfo.php","/info.php","/.htaccess","/package.json",
 "/wp-json/wp/v2/pages","/wp-json/wp/v2/posts","/wp-json/ppcp/v1/","/?wc-ajax=ppc-sdk-v6-client-token"]
def summarize(r, save_body=False):
    body = r.text or ""
    mt = re.search(r"<title>(.*?)</title>", body, re.S)
    marks=[]
    for m in ["wp-content","wp-json","WordPress","WooCommerce","shopify","ppcp","paypal","client_secret","client_id","SQL syntax","Index of","Drupal","seeds.ca2"]:
        if m.lower() in body.lower(): marks.append(m)
    rec={"s":r.status_code,"len":len(body),"ct":r.headers.get("content-type","")[:60],
         "title":(mt.group(1).strip()[:150] if mt else ""),
         "marks":marks,
         "head":body[:400].replace("\n"," ")}
    if save_body: rec["body"]=body[:4000]
    return rec
def probe(host):
    res={}
    for p in PATHS:
        url=host+p
        r=get(url)
        if isinstance(r,Exception):
            res[p]={"err":str(r)[:100]}; log("ERR",url,str(r)[:90]); continue
        rec=summarize(r, save_body=(p in ("/","/robots.txt","/wp-json/","/.env","/wp-config.php.bak","/_config/seeds_def1.php")))
        res[p]=rec
        log("GET",url,rec["s"],rec["len"],"|",rec["title"][:70],"|",",".join(rec["marks"]))
    # targeted POSTs
    for p in ["/?wc-ajax=ppc-sdk-v6-client-token","/?wc-ajax=ppc-sdk-v6-client-token&_locale=user"]:
        r=post(host+p,data={"nonce":""})
        if isinstance(r,Exception):
            res["POST "+p]={"err":str(r)[:100]}; log("PERR",host+p,str(r)[:90]); continue
        rec=summarize(r, save_body=True); rec["head"]=r.text[:1500]
        res["POST "+p]=rec
        log("POST",host+p,rec["s"],rec["len"],"|",",".join(rec["marks"]))
    return res
allres={}
for h in ["https://seeds.ca","https://www.seeds.ca"]:
    allres[h]=probe(h)
json.dump(allres, open("seeds1_out.json","w"), indent=1)
log("DONE seeds1")
