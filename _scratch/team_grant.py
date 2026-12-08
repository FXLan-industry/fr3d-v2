import json, urllib.request, urllib.error
from pathlib import Path
tok=[l.split("=",1)[1].strip() for l in Path(r"C:\Projects\jarvis-shared\_secrets\friday-github-full.env").read_text(encoding="utf-8",errors="replace").splitlines() if l.startswith("GITHUB_TOKEN_FULL=")][0]
def call(method,path,body=None):
    req=urllib.request.Request("https://api.github.com"+path, method=method)
    for k,v in {"Authorization":f"Bearer {tok}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}.items(): req.add_header(k,v)
    data=json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req,data,timeout=25) as r:
            raw=r.read(); return r.status,(json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e: return e.code, e.read()[:300].decode("utf-8","replace")
    except Exception as e: return "ERR", str(e)[:200]

print("PUT equipe bots ->", call("PUT","/orgs/FXLan-industry/teams/bots/repos/FXLan-industry/fr3d-v2",{"permission":"push"}))
s,d=call("GET","/orgs/FXLan-industry/teams/bots/repos/FXLan-industry/fr3d-v2")
print("verif bots sur le depot ->", s, d if not isinstance(d,dict) or "permissions" not in d else {k:d.get(k) for k in ("name","full_name","permissions","role_name")})
s2,d2=call("GET","/repos/FXLan-industry/fr3d-v2/collaborators")
print("collaborateurs directs ->", s2, [(u["login"], u.get("role_name")) for u in d2] if isinstance(d2,list) else d2)
