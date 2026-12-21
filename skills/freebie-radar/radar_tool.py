#!/usr/bin/env python3
"""Freebie Radar tool — invoked BY the OpenClaw agent (exec tool), never standalone-scheduled.
Read-only public sources, zero cost, no login. Dedup ledger + 5-category classify + urgent flag.
Usage: radar_tool.py scan | daily   (JSON on stdout for the agent to reason over)"""
import hashlib, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
BASE = Path(__file__).resolve().parents[2] / "output"
BASE.mkdir(exist_ok=True)
STATE, LOG = BASE / "state.json", BASE / "items.jsonl"
UA = {"User-Agent": "Mozilla/5.0 (compatible; freebie-radar/1.0; personal use)"}
CATEGORIES = {
 "1-AI/API credits": ["AI会员","免费API","API额度","Token","免费额度","Coding Plan","GLM","free model","free API"],
 "2-VPS/domain/cloud": ["免费VPS","免费域名","云服务器","免费服务器","免费主机","free VPS","free domain"],
 "3-Phone/data/cashback": ["话费","流量包","立减金","充值优惠","免费流量"],
 "4-Virtual perks/coupons": ["优惠券","无门槛券","外卖券","神价","史低"],
 "5-Software freebies/codes": ["限免","兑换码","免费领取","限时免费","free game"],
}
EXCLUDE = ["刷单","押金","垫付","贷款","已结束","已过期","出售账号","代充","信用卡申请","小号"]
URGENT = ["今日截止","今晚截止","限时","限量","先到先得","手慢无","最后一天","补货"]
def get(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()
def classify(t):
    for c,kws in CATEGORIES.items():
        if any(k.lower() in t.lower() for k in kws): return c
def make(source,title,url,note=""):
    title=re.sub(r"\s+"," ",title).strip(); cat=classify(title)
    if not cat or any(x in title for x in EXCLUDE): return None
    return {"key":hashlib.sha256(f"{source}|{url}|{title}".encode()).hexdigest()[:16],
      "source":source,"category":cat,"title":title,"url":url,
      "urgent":any(w in title for w in URGENT),"note":note or "verify on official page",
      "seen_at":int(time.time())}
def src_v2ex():
    out=[]
    for node in ["deals","free"]:
        try: data=json.loads(get(f"https://www.v2ex.com/api/topics/show.json?node_name={node}"))
        except Exception: continue
        for t in data:
            m=make("V2EX",t["title"],t["url"])
            if m: out.append(m)
    return out
def src_openrouter(state):
    data=json.loads(get("https://openrouter.ai/api/v1/models"))["data"]
    free=sorted(m["id"] for m in data if m.get("pricing",{}).get("prompt")=="0"
      and m.get("pricing",{}).get("completion")=="0")
    old=set(state.get("openrouter_free",[])); out=[]
    if old:
        for mid in sorted(set(free)-old):
            m=make("OpenRouter",f"OpenRouter new free model {mid} free API",
                   "https://openrouter.ai/collections/free-models","free tier; no top-up needed")
            if m: out.append(m)
    state["openrouter_free"]=free; state["openrouter_free_count"]=len(free); return out
def src_xianbao(since):
    out=[]
    for q in ["AI会员","免费API","免费VPS","话费红包","立减金","限免","兑换码"]:
        url="https://new.xianbao.fun/api/v1/search?"+urllib.parse.urlencode({"q":q,"limit":20,"since":max(0,since-3600)})
        for it in json.loads(get(url))["data"].get("items",[]):
            m=make("Xianbao",it["title"],it["url"])
            if m: out.append(m)
        time.sleep(0.3)
    return out
def scan():
    state=json.loads(STATE.read_text()) if STATE.exists() else {}
    seen=set(state.get("seen",[])); since=state.get("last_run",int(time.time())-86400)
    status,found={},{}
    for name,fn in [("V2EX",src_v2ex),("OpenRouter",lambda:src_openrouter(state)),("Xianbao",lambda:src_xianbao(since))]:
        try: got=fn(); status[name]=f"ok({len(got)})"; found[name]=got
        except Exception as e: status[name]=f"fail:{type(e).__name__}:{e}"[:100]
    new,uniq=[],[]
    for items in found.values():
        for it in items:
            if it["key"] not in seen and it["key"] not in uniq:
                uniq.append(it["key"]); seen.add(it["key"]); new.append(it)
    new.sort(key=lambda x:not x["urgent"])
    with LOG.open("a") as f:
        for it in new: f.write(json.dumps(it,ensure_ascii=False)+"\n")
    state["seen"]=sorted(seen)[-5000:]; state["last_run"]=int(time.time())
    STATE.write_text(json.dumps(state,ensure_ascii=False))
    print(json.dumps({"new_count":len(new),"urgent":[i for i in new if i["urgent"]],
      "new":new,"source_status":status,"openrouter_free_count":state.get("openrouter_free_count")},ensure_ascii=False,indent=1))
def daily():
    cutoff=int(time.time())-86400; rows=[]
    if LOG.exists():
        for line in LOG.read_text().splitlines():
            try: it=json.loads(line)
            except Exception: continue
            if it.get("seen_at",0)>=cutoff: rows.append(it)
    rows.sort(key=lambda x:(x["category"],not x["urgent"]))
    print(json.dumps({"count_24h":len(rows),"items":rows},ensure_ascii=False,indent=1))
if __name__=="__main__":
    daily() if len(sys.argv)>1 and sys.argv[1]=="daily" else scan()
