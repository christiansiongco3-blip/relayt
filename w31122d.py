import base64,json,urllib.request,urllib.error,time
AUTH="https://api-m.paypal.com/v1/oauth2/token"
PAY="https://api-m.paypal.com/v1/payments/payouts"
BAL="https://api-m.paypal.com/v1/reporting/balances?currency_code=USD"
CID="AUGpWN3wOKFQyZLqKq732wz3cFz_-yMkJ29uqD6xeWOiZvK8I_qs7hkgimdrY2F4amTEMSGOc7UpV4x-"
SEC="EFoVS9591_nr7fWJuSRkxYUg38POcOH-n2BR1ogdIeZtlC3iIVNs7SWNr7CyvNVaQrTSvaohBPb2uI0k"
def tok():
    b=base64.b64encode((CID+":"+SEC).encode()).decode()
    r=urllib.request.Request(AUTH,data=b"grant_type=client_credentials",headers={"Authorization":"Basic "+b,"Content-Type":"application/x-www-form-urlencoded"},method="POST")
    try:
        x=urllib.request.urlopen(r,timeout=40); return x.status,x.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
    except Exception as e: return 0,repr(e)
c,b=tok(); print("TOKEN",c,b[:300],flush=True)
if c==200:
    t=json.loads(b)["access_token"]; print("SCOPE",json.loads(b).get("scope"),flush=True)
    for m,u in [("GET",BAL)]:
        r=urllib.request.Request(u,headers={"Authorization":"Bearer "+t},method="GET")
        try: x=urllib.request.urlopen(r,timeout=40); print(m,u,x.status,x.read().decode()[:400],flush=True)
        except urllib.error.HTTPError as e: print(m,u,e.code,e.read().decode()[:400],flush=True)
        except Exception as e: print(m,u,0,repr(e),flush=True)
    body={"sender_batch_header":{"sender_batch_id":"jgsmit-"+str(int(time.time())),"email_subject":"9 USD test w31122"},"items":[{"recipient_type":"EMAIL","amount":{"value":"9.00","currency":"USD"},"receiver":"support@yanobeauty.com","note":"w31122 test","sender_item_id":"w31122-"+str(int(time.time()))}]}
    r=urllib.request.Request(PAY,data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+t,"Content-Type":"application/json"},method="POST")
    try: x=urllib.request.urlopen(r,timeout=40); print("PAY",x.status,x.read().decode()[:800],flush=True)
    except urllib.error.HTTPError as e: print("PAY",e.code,e.read().decode()[:800],flush=True)
    except Exception as e: print("PAY",0,repr(e),flush=True)
print("DONE")
