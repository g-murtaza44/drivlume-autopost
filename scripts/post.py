import json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

G = "https://graph.facebook.com/v27.0"
import igtok; TOKEN = igtok.get()
IGID = os.environ.get("IG_ID", "17841472809833189")
REPO_RAW = "https://raw.githubusercontent.com/g-murtaza44/drivlume-autopost/main/"

def call(method, path, params):
    params = dict(params, access_token=TOKEN)
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(f"{G}/{path}?{data.decode()}")
    else:
        req = urllib.request.Request(f"{G}/{path}", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        print("ERROR", path, e.read().decode()); sys.exit(1)

def pick_audio(mood):
    p = {"audio_type": "music", "user_id": IGID}
    if mood: p["search_query"] = mood
    res = call("GET", "ig_audio", p)
    items = res.get("data") or res.get("audio") or []
    if not items and mood:
        res = call("GET", "ig_audio", {"audio_type": "music", "user_id": IGID}); items = res.get("data") or res.get("audio") or []
    if not items:
        print("No audio found", str(res)[:300]); sys.exit(1)
    a = items[0]
    print("Audio:", a.get("title"), "-", a.get("display_artist") or a.get("artist"))
    return a.get("audio_id") or a.get("id")

def seasonal(caption):
    # New-year tags around the year change (PKT)
    now = datetime.now(timezone(timedelta(hours=5)))
    y = now.year + 1 if now.month == 12 else now.year
    if (now.month == 12 and now.day >= 24) or (now.month == 1 and now.day <= 7):
        caption = caption.replace("#carsofinstagram", f"#newyear{y}", 1)
    return caption

def cap5(caption):
    # Instagram allows max 5 hashtags per post (Dec 2025). Keep the first 5.
    import re
    seen=[]
    def keep(m):
        seen.append(m.group(0)); return m.group(0) if len(seen)<=5 else ""
    out=re.sub(r"#\w+",keep,caption)
    return re.sub(r"[ ]{2,}"," ",out).rstrip()

def post(folder):
    video = REPO_RAW + f"{folder}/reel.mp4"
    caption = cap5(seasonal(open(f"{folder}/caption.txt", encoding="utf-8").read().strip()))
    import safe, glob
    txts = [open(f, encoding="utf-8").read() for f in glob.glob(f"{folder}/*.txt")]
    bad = safe.check(*txts)
    if bad:
        raise SystemExit(f"BLOCKED (politics words {bad}): {folder}")
    mood = open(f"{folder}/mood.txt").read().strip() if os.path.exists(f"{folder}/mood.txt") else ""
    aid = pick_audio(mood)
    c = call("POST", f"{IGID}/media", {"media_type": "REELS", "video_url": video, "caption": caption,
             "audio_configuration": json.dumps({"audio_id": aid})})
    cid = c["id"]
    for _ in range(40):
        time.sleep(15)
        s = call("GET", cid, {"fields": "status_code,status"})
        print("status:", s.get("status_code"))
        if s.get("status_code") == "FINISHED": break
        if s.get("status_code") == "ERROR": print(s); sys.exit(1)
    p = call("POST", f"{IGID}/media_publish", {"creation_id": cid})
    print("PUBLISHED", p)
    story(video)
    try:
        import threads; threads.post(video, caption, folder)
    except Exception as e: print('Threads skipped:', e)

def story(video):
    # Also share the reel video as a Story. Never fails the run.
    if os.environ.get("NO_STORY") == "1": return
    try:
        params = dict(media_type="STORIES", video_url=video, access_token=TOKEN)
        req = urllib.request.Request(f"{G}/{IGID}/media", data=urllib.parse.urlencode(params).encode(), method="POST")
        sid = json.load(urllib.request.urlopen(req, timeout=60))["id"]
        for _ in range(30):
            time.sleep(10)
            q = urllib.parse.urlencode({"fields": "status_code", "access_token": TOKEN})
            st = json.load(urllib.request.urlopen(f"{G}/{sid}?{q}", timeout=60)).get("status_code")
            if st == "FINISHED": break
            if st == "ERROR": print("Story container error"); return
        req = urllib.request.Request(f"{G}/{IGID}/media_publish", data=urllib.parse.urlencode({"creation_id": sid, "access_token": TOKEN}).encode(), method="POST")
        print("STORY PUBLISHED", json.load(urllib.request.urlopen(req, timeout=60)))
    except urllib.error.HTTPError as e:
        print("Story failed (reel is fine):", e.read().decode()[:300])
    except Exception as e:
        print("Story failed (reel is fine):", e)

from datetime import datetime, timedelta, timezone
PKT = timezone(timedelta(hours=5))
SLOTS = [(9,17),(12,17),(15,17),(18,17),(21,17)]

def log_entries():
    out = []
    if os.path.exists("posted.log"):
        for line in open("posted.log").read().splitlines():
            parts = line.split()
            if not parts: continue
            ts = datetime.fromisoformat(parts[1]) if len(parts) > 1 else None
            out.append((parts[0], ts))
    return out

def is_due():
    now = datetime.now(PKT)
    due = sum(1 for h, m in SLOTS if now >= now.replace(hour=h, minute=m, second=0, microsecond=0))
    ents = [t for _, t in log_entries() if t]
    today = sum(1 for t in ents if t.astimezone(PKT).date() == now.date())
    last = max(ents) if ents else None
    if last and now - last < timedelta(minutes=25):
        print("Last post too recent:", last); return False
    print(f"PKT {now:%H:%M} due={due} posted_today={today}")
    return today < due

def next_folder():
    done = set(f for f, _ in log_entries())
    if not os.path.isdir("posts"): return None
    for f in sorted(os.listdir("posts")):
        path = f"posts/{f}"
        if path not in done and os.path.exists(f"{path}/reel.mp4"):
            import safe, glob
            bad = safe.check(*[open(x, encoding="utf-8").read() for x in glob.glob(f"{path}/*.txt")])
            if bad: print("SKIPPED politics", path, bad); continue
            return path
    return None

if __name__ == "__main__":
    manual = len(sys.argv) > 1 and sys.argv[1]
    if not manual and os.environ.get("FORCE") != "1" and not is_due():
        print("Nothing due now."); sys.exit(0)
    folder = sys.argv[1] if manual else next_folder()
    if not folder:
        print("Queue empty, nothing to post."); sys.exit(0)
    post(folder)
    with open("posted.log", "a") as f: f.write(folder + " " + datetime.now(PKT).isoformat(timespec="seconds") + "\n")
    print("Logged", folder)
