import subprocess,re
B="https://www.jewelenvy.ca"
def curl(path,extra=None):
    return subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}",B+path]+(extra or []),capture_output=True,text=True).stdout
c=curl("/cart/")
i=c.find('client-token')
print("CTX",c[max(0,i-1500):i+200])
print("=======")
for m in re.finditer(r'client',c):
    s=c[max(0,m.start()-30):m.start()+80].replace("\n"," ")
    if 'client' in s and ('id' in s or 'token' in s): print("|",s[:120])
print("=== post token ===")
t=curl("/?wc-ajax=ppc-sdk-v6-client-token",["-X","POST","-H","Content-Type: application/x-www-form-urlencoded"])
print(t[:600])
print("END")
