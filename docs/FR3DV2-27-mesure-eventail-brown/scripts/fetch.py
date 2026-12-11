"""Download Brown BDR subject zips (Combined Motion collection) into ../dl/s<id>/ and extract.
Usage: python -I fetch.py <bdr_pid> ...   (e.g. bdr:698280)
"""
import sys, os, json, zipfile, hashlib, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dl")
H = {"User-Agent": "Mozilla/5.0"}
for pid in sys.argv[1:]:
    meta = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://repository.library.brown.edu/api/items/{pid}/", headers=H), timeout=60))
    subj = meta["primary_title"].split()[1]
    d = os.path.join(ROOT, "s" + subj); os.makedirs(d, exist_ok=True)
    z = os.path.join(d, pid.replace(":", "_") + ".zip")
    if not os.path.exists(z):
        data = urllib.request.urlopen(urllib.request.Request(
            f"https://repository.library.brown.edu/storage/{pid}/ZIP/", headers=H), timeout=600).read()
        open(z, "wb").write(data)
    zipfile.ZipFile(z).extractall(os.path.join(d, "x"))
    print(pid, subj, meta.get("mods_id_doi_ssi"), meta.get("mods_note_sex_ssim"),
          os.path.getsize(z), hashlib.sha256(open(z, "rb").read()).hexdigest())
