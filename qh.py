import subprocess,re,time
GB="https://api-3t.paypal.com/nvp"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
def bal():
    return subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(U,P,S)],capture_output=True,text=True).stdout
print("BAL0",bal()[:220])
print("=== MASSPAY USD 9.00 ===")
r=subprocess.run(["curl","-sS","-m","30",GB,"--data-urlencode","USER="+U,"--data-urlencode","PWD="+P,"--data-urlencode","SIGNATURE="+S,"--data-urlencode","METHOD=MassPay","--data-urlencode","VERSION=93","--data-urlencode","RECEIVERTYPE=EmailAddress","--data-urlencode","CURRENCYCODE=USD","--data-urlencode","EMAILSUBJECT=yanobeauty 9usd","--data-urlencode","L_EMAIL0=support@yanobeauty.com","--data-urlencode","L_AMT0=9.00","--data-urlencode","L_CURRENCY0=USD","--data-urlencode","L_NOTE0=adaptive-rail"],capture_output=True,text=True).stdout
print(r[:1000])
time.sleep(20)
print("BAL1",bal()[:220])
print("END")
