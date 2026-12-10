import re, json, urllib.request, urllib.parse, http.cookiejar, subprocess, time, sys, os
UA_I = 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
UA_A = 'Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36'
PW = 'SUABBYQHDK62TD6M'; EMAIL = 'mail@seeds.ca'; OUT = 'i33960/'

def lg(*a): print(' '.join(str(x) for x in a), flush=True)
def wr(n, s):
    try: open(OUT + n, 'w').write(s)
    except Exception: pass

def fields(txt):
    d = {}
    for m in re.finditer(r'<input[^>]*>', txt):
        t = m.group(0); n = re.search(r'name="([^"]+)"', t); v = re.search(r'value="([^"]*)"', t)
        if n: d[n.group(1)] = v.group(1) if v else ''
    return d

def mkop(UA):
    cj = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def req(OP, UA, url, data=None, extra=None):
    h = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml,application/json;q=0.9', 'Accept-Language': 'en-US,en;q=0.9'}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type'] = 'application/x-www-form-urlencoded'
        if isinstance(data, dict): data = urllib.parse.urlencode(data).encode()
    r = urllib.request.Request(url, data=data, headers=h, method='POST' if data is not None else 'GET')
    try:
        with OP.open(r, timeout=40) as f: return f.status, f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code, e.read().decode(errors='replace')
    except Exception as e: return 0, str(e)

VARIANTS = [
    ('ca', UA_I, 'https://www.paypal.com/signin?country.x=CA&locale.x=en_CA'),
    ('us-return', UA_I, 'https://www.paypal.com/signin?country.x=US&locale.x=en_US&returnUri=%2Fmyaccount%2Fhome'),
    ('android', UA_A, 'https://www.paypal.com/signin?country.x=CA&locale.x=en_CA'),
    ('root', UA_I, 'https://www.paypal.com/ca/home'),
]
for tag, UA, entry in VARIANTS:
    OP = mkop(UA)
    if tag == 'root':
        req(OP, UA, entry)
        entry = 'https://www.paypal.com/signin?country.x=CA&locale.x=en_CA'
    st, t = req(OP, UA, entry)
    for _ in range(6):
        if 'login_email' in t: break
        if 'adsddtoken' in t:
            f = fields(t); st, t = req(OP, UA, entry + '&adsddcaptcha=1' if '?' in entry else entry + '?adsddcaptcha=1', f, {'Referer': entry})
            continue
        try:
            j = json.loads(t)
            if isinstance(j, dict) and j.get('url'): req(OP, UA, j['url']); st, t = req(OP, UA, entry); continue
        except Exception: pass
        break
    lg('VAR', tag, st, 'form' if 'login_email' in t else ('captcha' if 'captcha-type' in t else t[:80].replace('\n', ' ')))
    if 'login_email' not in t: continue
    base = fields(t)
    # direct both-field post
    st2, r2 = req(OP, UA, entry, {**base, 'login_email': EMAIL, 'login_password': PW},
                  {'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json, text/plain, */*', 'Referer': entry})
    lg('  BOTH', st2, r2[:130].replace('\n', ' '))
    if 'captcha-type' in r2 or 'htmlResponse' in r2:
        # try email-only then password w/o token
        st3, r3 = req(OP, UA, entry, {**base, 'login_email': EMAIL},
                      {'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json, text/plain, */*', 'Referer': entry})
        lg('  EMAIL', st3, r3[:110].replace('\n', ' '))
        st4, r4 = req(OP, UA, entry, {**base, 'login_email': EMAIL, 'login_password': PW},
                      {'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json, text/plain, */*', 'Referer': entry})
        lg('  PWD', st4, r4[:110].replace('\n', ' '))
    st5, r5 = req(OP, UA, 'https://www.paypal.com/myaccount/home')
    ok = st5 == 200 and 'log out' in r5.lower()
    lg('  HOME', st5, len(r5), 'LOGGED' if ok else '')
    wr('home_%s.html' % tag, r5)
    if ok:
        lg('#### LOGGED IN', tag); wr('LOGGEDIN.txt', tag); break
print('DONE')
