"""One-off: delete the NY governor reel (IG) and its Threads posts. Prints results only."""
import json, os, sys, urllib.request, urllib.parse
sys.path.insert(0, "scripts")
import igtok, threads
G = "https://graph.facebook.com/v27.0"; IG = "17841472809833189"
def call(method, url):
    r = urllib.request.Request(url, method=method)
    try: return json.load(urllib.request.urlopen(r, timeout=60))
    except urllib.error.HTTPError as e: return {"error": e.read().decode()[:300]}
KEYS = ("Hochul", "Governor", "Gov.", "heated seats")
t = igtok.get()
media = call("GET", f"{G}/{IG}/media?fields=id,caption,timestamp&limit=30&access_token={t}")
for m in media.get("data", []):
    if any(k in (m.get("caption") or "") for k in KEYS):
        print("IG match", m["id"], m["timestamp"], "->", call("DELETE", f"{G}/{m['id']}?access_token={t}"))
d = threads.load(); tt = d["token"] if d else ""
th = call("GET", f"{threads.API}/me/threads?fields=id,text,timestamp&limit=50&access_token={tt}")
if "error" in th: print("Threads list error", th)
ids = [p["id"] for p in th.get("data", []) if any(k in (p.get("text") or "") for k in KEYS)]
rep = call("GET", f"{threads.API}/me/replies?fields=id,text&limit=50&access_token={tt}")
ids += [p["id"] for p in rep.get("data", []) if any(k in (p.get("text") or "") for k in KEYS)]
for i in dict.fromkeys(ids):
    print("Threads match", i, "->", call("DELETE", f"{threads.API}/{i}?access_token={tt}"))
print("done")
