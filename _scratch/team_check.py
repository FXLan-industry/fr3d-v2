import json, urllib.request, urllib.error
from pathlib import Path
tok=[l.split("=",1)[1].strip() for l in Path(r"C:\Projects\jarvis-shared\_secrets\github-admin-perenne.env").read_text(encoding="utf-8",errors="replace").splitlines() if l.startswith("GITHUB_TOKEN_ADMIN=")][0]
def call(method,path,body=None):
    req=urllib.request.Request("https://api.github.com"+path, method=method)
    req.add_header("Authorization", f"Bearer {tok}")
    req.add_header("Accept","application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version","2022-11-28")
    data=json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req,data,timeout=25) as r: return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300].decode("utf-8","replace")
    except Exception as e:
        return "ERR", str(e)[:200]
s,d=call("GET","/orgs/FXLan-industry/teams")
print("teams:", s)
if isinstance(d,list):
    for t in d: print("  -", t["slug"], "|", t["name"], "| perm:", t.get("permission"))
else: print("  ", d)
