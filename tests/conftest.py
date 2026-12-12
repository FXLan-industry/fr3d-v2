"""Délai PAR TEST pour pytest (FR3DV2-27 § 21.3) : une suite qui n'atteint pas son terme ne dit rien.

`pytest-timeout` n'est pas installé dans l'environnement (Python 3.12 de la machine) et la CI passe par
`python build.py --sans-blender` (unittest, ce fichier n'y est pas lu) : ce délai ne coûte aucune dépendance et ne
change rien à la CI. Mécanisme : un minuteur injecte `DelaiDepasse` dans le fil principal
(`PyThreadState_SetAsyncExc`) ; les tests sont du Python pur (boucles de mesure), l'exception tombe à la prochaine
instruction Python, le test ÉCHOUE avec son nom et son temps, et la suite CONTINUE jusqu'au bout.

Réglage : `FR3D_DELAI_TEST` (secondes, défaut 1800 ; 0 = sans délai). Si `pytest-timeout` est installé, il prime
(`--timeout`) et ce délai s'efface.
"""
import ctypes
import os
import threading

import pytest

DELAI_DEFAUT_S = 1800.0


class DelaiDepasse(Exception):
    pass


def _delai() -> float:
    try:
        return float(os.environ.get("FR3D_DELAI_TEST", DELAI_DEFAUT_S))
    except ValueError:
        return DELAI_DEFAUT_S


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    d = _delai()
    if d <= 0 or item.config.pluginmanager.hasplugin("timeout"):
        yield
        return
    fil = threading.main_thread().ident

    def couper():
        ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(fil), ctypes.py_object(DelaiDepasse))

    t = threading.Timer(d, couper)
    t.daemon = True
    t.start()
    try:
        yield
    finally:
        t.cancel()
