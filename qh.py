import subprocess,re
U="mail_api1.seeds.ca"; P="SUABBYQHDK62TD6M"
def sh(args):
    return subprocess.run(args,capture_output=True,text=True).stdout
# legacy login
out=sh(["curl","-sS","-i","-m","30","-c","ck.txt","-A","Mozilla/5.0","-e","https://www.paypal.com/","-d","cmd=_login-submit&login_email="+U+"&login_password="+P+"&login.x=50&login.y=10&dispatch=5885d80a13c0db1f","-o","-","-w","\nHTTP=%{http_code}","https://www.paypal.com/cgi-bin/webscr"])
print("LOGIN tail:",out[-400:].replace("\n"," "))
print("--- cookies ---")
try: print(open("ck.txt").read()[:800])
except: print("no ck")
# GET adaptive approval URL with cookies
g=sh(["curl","-sS","-L","-m","30","-b","ck.txt","-c","ck.txt","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}","https://www.paypal.com/cgi-bin/webscr?cmd=_ap-payment&paykey=AP-2Y722145HW8878107"])
print("APPR len",len(g),"tail",g[-300:].replace("\n"," "))
for kw in ['Agree','Pay Now','_ap-payment','paykey','form','Continue','login']:
    if kw.lower() in g.lower(): print(" has",kw)
# find forms
for m in re.finditer(r'<form[^>]*action="([^"]*)"[^>]*>',g): print(" FORM",m.group(1)[:160])
print("END")
