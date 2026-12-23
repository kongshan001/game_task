import urllib.request, urllib.error, http.cookiejar, urllib.parse, json, os, re, time

BASE = 'http://127.0.0.1:8790'
EVID = 'evidence'
os.makedirs(EVID, exist_ok=True)

class Client:
    def __init__(self, name='anon'):
        self.name = name
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.log = []

    def request(self, method, path, data=None, json_body=None, headers=None, save=None, raw_body=None):
        hdrs = dict(headers or {})
        body_bytes = None
        if json_body is not None:
            body_bytes = json.dumps(json_body).encode()
            hdrs.setdefault('Content-Type', 'application/json')
        elif raw_body is not None:
            body_bytes = raw_body if isinstance(raw_body, bytes) else raw_body.encode()
            hdrs.setdefault('Content-Type', 'application/x-www-form-urlencoded')
        elif data is not None:
            body_bytes = urllib.parse.urlencode(data).encode()
            hdrs.setdefault('Content-Type', 'application/x-www-form-urlencoded')
        req = urllib.request.Request(BASE + path, data=body_bytes, headers=hdrs, method=method)
        try:
            r = self.op.open(req, timeout=15)
            status, rh, body = r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            status, rh, body = e.code, dict(e.headers), e.read()
        text = body.decode('utf-8', 'replace')
        rec = {'who': self.name, 'method': method, 'path': path, 'req_headers': hdrs,
               'req_body': (body_bytes.decode('utf-8','replace') if body_bytes is not None else None),
               'status': status, 'resp_headers': rh, 'body': text}
        self.log.append(rec)
        if save:
            fn = os.path.join(EVID, save)
            with open(fn, 'w') as f:
                f.write(f"REQUEST: {method} {path}\n")
                f.write(f"REQUEST HEADERS: {json.dumps(hdrs)}\n")
                if body_bytes is not None:
                    f.write(f"REQUEST BODY: {body_bytes.decode('utf-8','replace')}\n")
                f.write(f"STATUS: {status}\n")
                f.write("RESPONSE HEADERS: " + json.dumps(rh) + "\n")
                f.write("RESPONSE BODY:\n" + text + "\n")
        return status, rh, text

    def get(self, path, **kw): return self.request('GET', path, **kw)
    def post(self, path, **kw): return self.request('POST', path, **kw)

def login(username='alice', password='alicepw123', save=None):
    c = Client(username)
    st, hd, body = c.post('/login', data={'username': username, 'password': password}, save=save)
    return c, st, body

def snippet(text, n=300):
    return text[:n].replace('\n', ' ')
