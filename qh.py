import subprocess,re,time
GB="https://api-3t.paypal.com/nvp"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
def mp(cur):
    return subprocess.run(["curl","-sS","-m","25",GB,"--data-urlencode","USER="+U,"--data-urlencode","PWD="+P,"--data-urlencode","SIGNATURE="+S,"--data-urlencode","METHOD=MassPay","--data-urlencode","VERSION=93","--data-urlencode","RECEIVERTYPE=EmailAddress","--data-urlencode","CURRENCYCODE="+cur,"--data-urlencode","EMAILSUBJECT=yb","--data-urlencode","L_EMAIL0=support@yanobeauty.com","--data-urlencode","L_AMT0=9.00","--data-urlencode","L_CURRENCY0="+cur],capture_output=True,text=True).stdout
for c in ["CAD","USD"]:
    r=mp(c); print("MP",c,r[:400].replace("\n"," "))
    print("  ackshort", "Success" if "ACK=Success" in r else ("10329" if "10329" in r else "other"))
# also bob masspay 2.00 and balance
bu="bob_api1.greatmoods.com"; bp="V79ULNHSKDMVTNT6"; bs="AHFzJcU15w4NLRhb5aA00X.SEVmNAHygwXDsoZsBUNn36mYgXNkviFkl"
r=subprocess.run(["curl","-sS","-m","25",GB,"--data-urlencode","USER="+bu,"--data-urlencode","PWD="+bp,"--data-urlencode","SIGNATURE="+bs,"--data-urlencode","METHOD=MassPay","--data-urlencode","VERSION=93","--data-urlencode","RECEIVERTYPE=EmailAddress","--data-urlencode","CURRENCYCODE=USD","--data-urlencode","L_EMAIL0=support@yanobeauty.com","--data-urlencode","L_AMT0=2.00","--data-urlencode","L_CURRENCY0=USD"],capture_output=True,text=True).stdout
print("BOBMP",r[:400].replace("\n"," "),"short","Success" if "ACK=Success" in r else ("10329" if "10329" in r else "other"))
print("END")
