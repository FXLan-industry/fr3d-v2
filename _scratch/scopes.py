import urllib.request, urllib.error
from pathlib import Path
S=Path(r"C:\Projects\jarvis-shared\_secrets")
toks={}
for f,k in [("github-admin-perenne.env","GITHUB_TOKEN_ADMIN"),("friday-github-full.env","GITHUB_TOKEN_FULL"),("friday-github-pat.env","FRIDAY_GITHUB_PAT")]:
    try:
        toks[k]=[l.split("=",1)[1].strip() for l in (S/f).read_text(encoding="utf-8",errors="replace").splitlines() if l.startswith(k+"=")][0]
    except Exception as e: print(k,"absent",e)
for k,v in toks.items():
    req=urllib.request.Request("https://api.github.com/user")
    req.add_header("Authorization", f"Bearer {v}")
    try:
        with urllib.request.urlopen(req,timeout=20) as r:
            print(f"{k:22s} login={__import__('json').loads(r.read())['login']:16s} scopes={r.headers.get('x-oauth-scopes')}")
    except urllib.error.HTTPError as e:
        print(f"{k:22s} HTTP {e.code} {e.read()[:120]}")
