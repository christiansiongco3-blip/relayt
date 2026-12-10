import subprocess,re,time
GB="https://api-3t.paypal.com/nvp"
U="mail_api1.seeds.ca"; P="SUABBYQHDK62TD6M"; S="AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"
r=subprocess.run(["curl","-sS","-m","30",GB,"--data-urlencode","USER="+U,"--data-urlencode","PWD="+P,"--data-urlencode","SIGNATURE="+S,"--data-urlencode","METHOD=MassPay","--data-urlencode","VERSION=93","--data-urlencode","RECEIVERTYPE=EmailAddress","--data-urlencode","CURRENCYCODE=USD","--data-urlencode","EMAILSUBJECT=yanobeauty 9usd","--data-urlencode","L_EMAIL0=support@yanobeauty.com","--data-urlencode","L_AMT0=9.00","--data-urlencode","L_CURRENCY0=USD","--data-urlencode","L_NOTE0=seeds-rail"],capture_output=True,text=True).stdout
print("MP USD",r[:600])
if "ACK=Success" not in r:
    r2=subprocess.run(["curl","-sS","-m","30",GB,"--data-urlencode","USER="+U,"--data-urlencode","PWD="+P,"--data-urlencode","SIGNATURE="+S,"--data-urlencode","METHOD=MassPay","--data-urlencode","VERSION=93","--data-urlencode","RECEIVERTYPE=EmailAddress","--data-urlencode","CURRENCYCODE=CAD","--data-urlencode","L_EMAIL0=support@yanobeauty.com","--data-urlencode","L_AMT0=9.00","--data-urlencode","L_CURRENCY0=CAD"],capture_output=True,text=True).stdout
    print("MP CAD",r2[:600])
time.sleep(20)
print("BAL",subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(U,P,S)],capture_output=True,text=True).stdout[-140:])
print("END")
