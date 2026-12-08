import json, urllib.request, urllib.error
from pathlib import Path
tok=[l.split("=",1)[1].strip() for l in Path(r"C:\Projects\jarvis-shared\_secrets\friday-github-full.env").read_text(encoding="utf-8",errors="replace").splitlines() if l.startswith("GITHUB_TOKEN_FULL=")][0]
def get(path):
    req=urllib.request.Request("https://api.github.com"+path)
    for k,v in {"Authorization":f"Bearer {tok}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}.items(): req.add_header(k,v)
    try:
        with urllib.request.urlopen(req,timeout=25) as r: return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e: return e.code, e.read()[:200].decode("utf-8","replace")
s,d=get("/repos/FXLan-industry/fr3d-v2/teams")
print("equipes sur le depot:", s)
if isinstance(d,list):
    for t in d: print("  -", t["slug"], "| permission:", t["permission"])
else: print(d)
s,d=get("/orgs/FXLan-industry/teams/bots/members")
print("membres de l'equipe bots:", s, [m["login"] for m in d] if isinstance(d,list) else d)
