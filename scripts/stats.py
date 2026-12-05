"""Weekly: pull per-post stats and rank hashtags -> builder/stats.csv, builder/tag_rank.csv"""
import json,os,re,urllib.parse,urllib.request,csv,collections
G="https://graph.facebook.com/v27.0";T=__import__("igtok").get();IG=os.environ.get("IG_ID","17841472809833189")
def get(path,**p):
    p["access_token"]=T;return json.load(urllib.request.urlopen(f"{G}/{path}?{urllib.parse.urlencode(p)}",timeout=60))
rows=[];url=None;res=get(f"{IG}/media",fields="id,caption,like_count,comments_count,timestamp",limit=50)
while True:
    for m in res.get("data",[]):
        views=reach=shares=saves=""
        try:
            ins=get(f"{m['id']}/insights",metric="views,reach,shares,saved")
            d={x["name"]:x["values"][0]["value"] for x in ins.get("data",[])};views,reach,shares,saves=d.get("views",""),d.get("reach",""),d.get("shares",""),d.get("saved","")
        except Exception: pass
        rows.append(dict(id=m["id"],time=m.get("timestamp",""),likes=m.get("like_count",0),comments=m.get("comments_count",0),views=views,reach=reach,shares=shares,saves=saves,tags=" ".join(re.findall(r"#\w+",m.get("caption","")))))
    nxt=res.get("paging",{}).get("next")
    if not nxt or len(rows)>=500: break
    res=json.load(urllib.request.urlopen(nxt,timeout=60))
with open("builder/stats.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def score(r):
    v=r["views"] if r["views"]!="" else None
    return float(v) if v is not None else r["likes"]*20+r["comments"]*40
agg=collections.defaultdict(list)
for r in rows:
    for t in r["tags"].split(): agg[t.lower()].append(score(r))
avg=sum(score(r) for r in rows)/max(len(rows),1)
with open("builder/tag_rank.csv","w",newline="") as f:
    w=csv.writer(f);w.writerow(["tag","posts","avg_score","vs_page_avg"])
    for t,v in sorted(agg.items(),key=lambda x:-sum(x[1])/len(x[1])):
        if len(v)>=3: w.writerow([t,len(v),round(sum(v)/len(v)),round(sum(v)/len(v)/avg,2)])
print("posts",len(rows),"avg",round(avg))
