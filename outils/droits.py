"""Contrôle le tableau de suivi des sources et des droits (suivi/droits.csv).

Usage : python3 outils/droits.py
Colonnes : video, statut_video, extrait, source, auteur, lien, duree_utilisee_s, statut_autorisation,
           date_demande, preuve, notes
statut_video        : en préparation | publiée
statut_autorisation : autorisé | demandé | refusé | non demandé | création originale
Signale tout extrait d'œuvre tierce utilisé dans une vidéo publiée sans autorisation,
les autorisations sans preuve, et les champs obligatoires vides.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fiches import RACINE

FICHIER = RACINE / "suivi" / "droits.csv"
OBLIGATOIRES = ["video", "statut_video", "extrait", "source", "auteur", "duree_utilisee_s", "statut_autorisation"]
STATUTS = {"autorisé", "demandé", "refusé", "non demandé", "création originale"}


def main():
    with open(FICHIER, encoding="utf-8") as fh:
        lignes = list(csv.DictReader(fh))
    alertes, bloquants = [], []
    par_video = defaultdict(float)
    for n, l in enumerate(lignes, 2):
        ou = f"ligne {n} ({l.get('video', '?')} / {l.get('extrait', '?')})"
        for c in OBLIGATOIRES:
            if not (l.get(c) or "").strip():
                alertes.append(f"{ou} : « {c} » vide")
        statut = (l.get("statut_autorisation") or "").strip()
        if statut and statut not in STATUTS:
            alertes.append(f"{ou} : statut « {statut} » inconnu ({', '.join(sorted(STATUTS))})")
        try:
            duree = float((l.get("duree_utilisee_s") or "0").replace(",", "."))
        except ValueError:
            duree = 0
            alertes.append(f"{ou} : durée illisible")
        par_video[l.get("video", "?")] += duree if statut != "création originale" else 0
        publiee = (l.get("statut_video") or "").strip() == "publiée"
        if publiee and statut not in ("autorisé", "création originale") and duree > 0:
            bloquants.append(f"{ou} : extrait de {duree:g} s dans une vidéo PUBLIÉE sans autorisation ({statut or 'vide'})")
        if statut == "autorisé" and not (l.get("preuve") or "").strip():
            alertes.append(f"{ou} : autorisé mais aucune preuve archivée (e-mail, contrat…)")
    print(f"{len(lignes)} ligne(s) dans suivi/droits.csv")
    for v, d in sorted(par_video.items()):
        print(f"  · {v} : {d:g} s d'extraits tiers")
    for b in bloquants:
        print(f"  ✗ BLOQUANT {b}")
    for a in alertes:
        print(f"  ⚠ {a}")
    if not bloquants and not alertes:
        print("✓ Aucun problème de droits détecté.")
    return 1 if bloquants else 0


if __name__ == "__main__":
    sys.exit(main())
