"""FR3DV2-36 : un lot en échec ne tue plus le lanceur en laissant des orphelins. À la première défaillance, les lots en
attente ne partent pas, l'arbre de processus de chaque lot en cours est arrêté, le registre `lots/<étiquette>_processus.json`
nomme chaque PID lancé. Sans Blender : la commande d'un lot est injectée (`executer(..., commande=...)`), un faux calcul
Python qui écrit son PID (et celui d'un petit-fils) puis dort."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

from fr3d.blender import enveloppes_lancer as el

SOMMEIL = 20.0   # durée d'un lot « long » : le lanceur doit sortir bien avant

FAUX = r'''
import subprocess, sys, time
from pathlib import Path
pids, mode = Path(sys.argv[1]), sys.argv[2]
args = sys.argv[3:]
i = int(Path(args[args.index("--taches") + 1]).stem.rsplit("_", 1)[1])
if mode == "ok":
    (pids / f"{i}.pid").write_text(f"{__import__('os').getpid()}")
    sys.exit(0)
if i % 2:                       # un lot sur deux : échec rapide
    (pids / f"{i}.pid").write_text(f"{__import__('os').getpid()}")
    time.sleep(0.3)
    sys.exit(3)
fils = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(SOMMEIL)"])   # un descendant, comme Blender
(pids / f"{i}.pid").write_text(f"{__import__('os').getpid()} {fils.pid}")
time.sleep(SOMMEIL)
'''


def vivant(pid: int) -> bool:
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000 | 0x00100000, False, pid)   # QUERY_LIMITED_INFORMATION | SYNCHRONIZE
        if not h:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(k.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259   # STILL_ACTIVE
        finally:
            k.CloseHandle(h)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def tuer(pid: int):
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


class LanceurOrphelins(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.pids = self.t / "pids"
        self.pids.mkdir()
        self.faux = self.t / "faux_calcul.py"
        self.faux.write_text(FAUX.replace("SOMMEIL", str(SOMMEIL)), encoding="utf-8")
        self.cache = self.t / "cache"
        (self.cache / "resultats").mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.t, ignore_errors=True)
        self.addCleanup(self.nettoyer)   # filet : sur l'ancien code, les faux calculs survivent au lanceur

    def nettoyer(self):
        for p in self.pids_ecrits().values():
            for pid in p:
                if vivant(pid):
                    tuer(pid)

    def pids_ecrits(self) -> dict[int, list[int]]:
        return {int(f.stem): [int(x) for x in f.read_text().split()] for f in self.pids.glob("*.pid")}

    def commande(self, mode):
        return lambda args: [sys.executable, str(self.faux), str(self.pids), mode, *args]

    @staticmethod
    def taches(n, cout=lambda j: 1.0):
        return [{"type": "niveau", "cle": f"a{j} / b", "k": 0, "tranche": 0, "cout": cout(j)} for j in range(n)]

    def test_rouge_echec_arrete_tout_sans_orphelin(self):
        a = SimpleNamespace(cache=str(self.cache), processus=2)   # 4 tâches égales -> 4 lots ; 0 et 1 partent
        t0 = time.time()
        with self.assertRaises(SystemExit) as cm:
            el.executer(self.taches(4), a, "essai", commande=self.commande("echec"), attente=0.05)
        duree = time.time() - t0
        ecrits = self.pids_ecrits()
        vivants = [pid for p in ecrits.values() for pid in p if vivant(pid)]
        # le lanceur sort VITE, sans attendre le lot long, et ne laisse aucun processus derrière lui
        self.assertLess(duree, SOMMEIL / 2, f"le lanceur a attendu les lots en cours ({duree:.1f} s)")
        self.assertEqual(vivants, [], "processus lancés encore vivants après la sortie du lanceur")
        # le message nomme le lot, le code et le journal
        msg = str(cm.exception.code)
        self.assertIn("lot essai_1", msg)
        self.assertIn("code 3", msg)
        self.assertIn(str(self.cache / "lots" / "essai_1.log"), msg)
        # les lots en attente ne sont pas partis
        self.assertEqual(sorted(ecrits), [0, 1], "des lots en attente ont été lancés après la défaillance")
        # le registre nomme chaque PID lancé, et aucun n'est vivant
        reg = json.loads((self.cache / "lots" / "essai_processus.json").read_text(encoding="utf-8"))
        par_lot = {e["lot"]: e for e in reg["lots"]}
        self.assertEqual(sorted(par_lot), [0, 1])
        for i in (0, 1):
            self.assertEqual(par_lot[i]["pid"], ecrits[i][0])
            self.assertEqual(par_lot[i]["journal"], str(self.cache / "lots" / f"essai_{i}.log"))
            self.assertTrue(par_lot[i]["debut"] and par_lot[i]["commande"])
            self.assertFalse(vivant(par_lot[i]["pid"]))
        self.assertEqual((par_lot[1]["etat"], par_lot[1]["code"]), ("échec", 3))
        self.assertEqual(par_lot[0]["etat"], "arrêté")

    def test_nominal_tous_les_lots_reprise_et_ordre(self):
        taches = self.taches(6, cout=lambda j: float(j + 1))
        # une tâche déjà faite (son résultat existe) n'est pas relancée
        (self.cache / "resultats" / "a5__b__k0__t0.json").write_text("{}", encoding="utf-8")
        a = SimpleNamespace(cache=str(self.cache), processus=2)
        el.executer(taches, a, "niveaux", commande=self.commande("ok"), attente=0.05)
        reg = json.loads((self.cache / "lots" / "niveaux_processus.json").read_text(encoding="utf-8"))
        n = len(reg["lots"])
        self.assertTrue(n >= 1 and all(e["etat"] == "fini" and e["code"] == 0 for e in reg["lots"]))
        self.assertEqual(sorted(self.pids_ecrits()), list(range(n)))
        lots = [json.loads((self.cache / "lots" / f"niveaux_{i}.json").read_text(encoding="utf-8")) for i in range(n)]
        cles = [t["cle"] for lot in lots for t in lot]
        self.assertNotIn("a5 / b", cles)
        self.assertEqual(cles, [f"a{j} / b" for j in (4, 3, 2, 1, 0)])   # les plus coûteuses d'abord

    def test_rien_a_faire_aucun_lancement(self):
        (self.cache / "resultats" / "a0__b__k0__t0.json").write_text("{}", encoding="utf-8")
        a = SimpleNamespace(cache=str(self.cache), processus=2)
        el.executer(self.taches(1), a, "niveau3", commande=self.commande("ok"))
        self.assertEqual(self.pids_ecrits(), {})


if __name__ == "__main__":
    unittest.main()
