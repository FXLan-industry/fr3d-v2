import json, urllib.request
from pathlib import Path
tok=[l.split("=",1)[1].strip() for l in Path(r"C:\Projects\jarvis-shared\_secrets\friday-github-full.env").read_text(encoding="utf-8",errors="replace").splitlines() if l.startswith("GITHUB_TOKEN_FULL=")][0]
req=urllib.request.Request("https://api.github.com/repos/FXLan-industry/fr3d-v2/rulesets/23700858")
for k,v in {"Authorization":f"Bearer {tok}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}.items(): req.add_header(k,v)
d=json.load(urllib.request.urlopen(req,timeout=25))
print(json.dumps(d.get("bypass_actors"),indent=1))
print("target_refs:", d.get("conditions"))
