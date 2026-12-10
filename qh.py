import subprocess,re,json
B="https://www.jewelenvy.ca"
def curl(path):
    return subprocess.run(["curl","-sS","-L","-m","40","-A","Mozilla/5.0",B+path],capture_output=True,text=True).stdout
j=curl("/wp-json/")
try:
    d=json.loads(j)
except Exception as e:
    print("parsefail",e,len(j)); d={}
print("namespaces:",d.get("namespaces"))
routes=list((d.get("routes") or {}).keys())
print("nRoutes",len(routes))
for r in routes:
    if re.search(r'paypal|ppcp|payment|checkout|wc/',r,re.I): print("R",r)
print("=== users ===")
print(curl("/wp-json/wp/v2/users")[:800])
print("END")
