"""Contrat commun à tous les modules d'articulation.

Un module d'articulation est un fichier `<code>_<slug>.py` de ce paquet qui expose :

- `FICHE` : une `Fiche` (identité, statut, os fixe et os mobile) ;
- `MOUVEMENTS` : la liste des `Mouvement` (axe, sens, amplitude cible) ;
- `pieces(cote) -> list[Piece]` : la géométrie au repos, en cm, repère squelette ;
- `centre(cote) -> Vec` : le centre de rotation dans le repère squelette ;
- `controles_propres(cote) -> list[str]` : les contrôles propres au module
  (jeux, tolérances) ; liste vide = conforme.
- `ECARTS_DECLARES` (facultatif) : les écarts d'amplitude acceptés et écrits (`EcartDeclare`).

La fiche lisible correspondante suit docs/MODULE.md.
"""
from __future__ import annotations

from dataclasses import dataclass

from fr3d.conventions import RE_OS, RE_PIECE
from fr3d.mesh.maillage import Maillage, Vec

STATUTS = ("provisoire", "livre")


@dataclass(frozen=True)
class Fiche:
    code: str          # A1..D2, cf. docs/FR3DV2-4-articulations.md
    slug: str          # nom court ascii : hanche, genou...
    titre: str
    statut: str        # provisoire : les écarts d'amplitude sont signalés ; livre (« validé ») : ils échouent, sauf
                       # un écart déclaré (`ECARTS_DECLARES`) dont la déclaration passe son contrôle
    os_fixe: str       # nom d'os sans préfixe ni côté : bassin
    os_mobile: str     # femur
    bilateral: bool = True

    def __post_init__(self):
        if self.statut not in STATUTS:
            raise ValueError(f"statut {self.statut!r} hors de {STATUTS}")


@dataclass(frozen=True)
class EcartDeclare:
    """Un écart d'amplitude ACCEPTÉ, écrit (FR3DV2-4, arbitrage technique de Friday du 2026-12-08 sur B2).

    `decide_par` porte le nom de celui qui a pris la décision, `nature_decision` dit de quoi il s'agit (« arbitrage
    technique », « jugement de design »…) : une décision d'ingénierie n'est pas attribuée à qui ne l'a pas prise.

    Un module peut exposer `ECARTS_DECLARES` (tuple d'`EcartDeclare`). Une butée sous la cible n'est admise que si
    elle est déclarée ici, et le contrôle (fr3d.checks.epaule.controle_ecarts_declares) refuse une déclaration
    absente, incomplète, ou incohérente avec les mesures : la butée déclarée est la butée mesurée, l'écart vaut
    cible − butée, la limite du corps est relue dans l'artefact de scène que cite `reference`.
    """
    mouvement: str
    cible_deg: float              # amplitude cible (FR3DV2-4)
    butee_deg: float              # butée retenue = butée mesurée par le build
    ecart_deg: float              # cible − butée
    nature_cible: str             # « norme de population » ; une « exigence fonctionnelle » ne se déclare pas
    raison: str                   # en clair : pourquoi la cible n'est pas tenue
    reference: str                # « artefact#/chemin/{cote}/… » : la mesure qui établit la limite du corps
    limite_corps_deg: float       # la valeur lue à cette référence (première collision du membre avec le corps)
    decide_par: str               # qui a pris la décision (pas qui l'a demandée ni qui en a vu le résultat)
    nature_decision: str          # « arbitrage technique », « jugement de design »…
    date: str                     # AAAA-MM-JJ


@dataclass(frozen=True)
class Mouvement:
    nom: str
    axe_gauche: Vec      # axe de rotation pour le côté L ; le côté R est son miroir
    cible_deg: float     # amplitude cible humaine (FR3DV2-4)
    # os (sans préfixe ni côté) entraînés par ce mouvement ; None = le seul os mobile de la fiche.
    # Sert aux modules à plusieurs étages (poignet : croisillon puis main ; prono-supination).
    os_mobiles: tuple[str, ...] | None = None

    def axe(self, cote: str) -> Vec:
        """Miroir d'un axe (vecteur axial) par le plan X=0 : (x, y, z) -> (x, -y, -z)."""
        x, y, z = self.axe_gauche
        return (x, y, z) if cote == "L" else (x, -y, -z)


@dataclass(frozen=True)
class Piece:
    nom: str        # FR2_sq_<module>_<piece>[.L|.R]
    os: str         # FR2_os_<os>[.L|.R] : une pièce est fixée à un seul os
    maillage: Maillage

    def __post_init__(self):
        if not RE_PIECE.match(self.nom):
            raise ValueError(f"nom de pièce non conforme : {self.nom!r}")
        if not RE_OS.match(self.os):
            raise ValueError(f"nom d'os non conforme : {self.os!r}")
