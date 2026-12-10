import subprocess,re
def sh(args): return subprocess.run(args,capture_output=True,text=True).stdout
g=sh(["curl","-sS","-L","-m","30","-b","ck.txt","-c","ck.txt","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}","https://www.paypal.com/cgi-bin/webscr?cmd=_ap-payment&paykey=AP-2Y722145HW8878107"])
print("HTTP tail",g[-30:])
low=g.lower()
for kw in ['log in','login_email','password','agree','pay now','continue','9.00','yanobeauty','sign in','one-time','paypal.me']:
    i=low.find(kw); print(kw,"->",("YES" if i>=0 else "no"), (g[max(0,i-40):i+80].replace("\n"," ") if i>=0 else ""))
print("=== forms ===")
for m in re.finditer(r'<form[^>]*>',g): print(m.group(0)[:200])
print("=== inputs ===")
for m in re.finditer(r'<input[^>]*>',g): print(m.group(0)[:160])
print("END")
