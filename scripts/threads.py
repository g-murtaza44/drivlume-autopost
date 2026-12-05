"""Post a reel video to Threads too. Never fails the run.
Token: builder-independent. Uses threads_token.enc (AES, key = secret THREADS_KEY) if present,
else secret THREADS_TOKEN. Refreshes the long-lived token every 7 days and saves it encrypted."""
import json, os, re, subprocess, time, urllib.parse, urllib.request
from datetime import datetime, timezone
API = "https://graph.threads.net/v1.0"
ENC = "threads_token.enc"
KEY = os.environ.get("THREADS_KEY", "")

def _ssl(args, data):
    return subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-a", "-A", "-pass", "env:THREADS_KEY"] + args,
                          input=data, capture_output=True, check=True).stdout

def load():
    if KEY and os.path.exists(ENC):
        try: return json.loads(_ssl(["-d"], open(ENC, "rb").read()))
        except Exception as e: print("Threads token decrypt failed:", e)
    t = os.environ.get("THREADS_TOKEN", "")
    return {"token": t, "saved": "2000-01-01T00:00:00+00:00"} if t else None

def save(d):
    if KEY: open(ENC, "wb").write(_ssl([], json.dumps(d).encode()))

def req(method, path, **p):
    data = urllib.parse.urlencode(p).encode()
    r = urllib.request.Request(f"{API}/{path}" + ("?" + data.decode() if method == "GET" else ""), data=None if method == "GET" else data, method=method)
    return json.load(urllib.request.urlopen(r, timeout=60))

def refresh(d):
    age = datetime.now(timezone.utc) - datetime.fromisoformat(d["saved"])
    if age.days < 7: return d
    try:
        r = req("GET", "refresh_access_token", grant_type="th_refresh_token", access_token=d["token"])
        d = {"token": r["access_token"], "saved": datetime.now(timezone.utc).isoformat()}
        save(d); print("Threads token refreshed")
    except Exception as e: print("Threads refresh failed:", e)
    return d

def text_from(caption):
    parts = [p.strip() for p in caption.split("\n\n") if p.strip()]
    body = [p for p in parts if not p.startswith("#") and not p.startswith("Pictured:")]
    txt = "\n\n".join(body[:3])
    tags = re.findall(r"#(\w+)", caption)
    topic = next((t for t in tags if t not in ("drivlume", "carsofinstagram", "cars")), "cars")
    txt = (txt[:440].rsplit(" ", 1)[0] + "…") if len(txt) > 450 else txt
    return txt + f"\n\n#{topic}"

def _read(folder, name):
    f = f"{folder}/{name}" if folder else ""
    return open(f, encoding="utf-8").read().strip()[:500] if f and os.path.exists(f) else ""

def post(video_url, caption, folder=None):
    """Main post = threads.txt (casual, text-first) or caption fallback. Then a reply from threads_reply.txt."""
    try:
        d = load()
        if not d: print("Threads: no token set, skipped"); return
        d = refresh(d); tok = d["token"]
        c = req("POST", "me/threads", media_type="VIDEO", video_url=video_url, text=_read(folder, "threads.txt") or text_from(caption), access_token=tok)
        cid = c["id"]
        for _ in range(30):
            time.sleep(10)
            st = req("GET", cid, fields="status,error_message", access_token=tok)
            if st.get("status") == "FINISHED": break
            if st.get("status") == "ERROR": print("Threads container error:", st); return
        r = req("POST", "me/threads_publish", creation_id=cid, access_token=tok)
        print("THREADS PUBLISHED", r)
        rep = _read(folder, "threads_reply.txt")
        if rep:
            time.sleep(20)
            c2 = req("POST", "me/threads", media_type="TEXT", text=rep, reply_to_id=r["id"], access_token=tok)
            time.sleep(5)
            print("THREADS REPLY", req("POST", "me/threads_publish", creation_id=c2["id"], access_token=tok))
    except urllib.error.HTTPError as e:
        print("Threads failed (reel is fine):", e.read().decode()[:300])
    except Exception as e:
        print("Threads failed (reel is fine):", e)
