"""Rassemble toutes les expressions des fiches dans un glossaire trié et sans doublons.

Usage : python3 outils/glossaire.py
Écrit :  glossaire-central/glossaire.md et glossaire.csv (tous pays)
         pays/<Pays>/glossaire/glossaire.md (par pays)
Doublon = même expression + même langue + même sens (sans tenir compte des majuscules) :
les sources et fiches sont alors fusionnées, et la certitude la plus prudente est gardée.
"""
import csv
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fiches import RACINE, lire_fiche, normaliser_certitude, toutes_les_fiches

ORDRE_PRUDENCE = {"incertain": 0, "témoignage unique": 1, "confirmé": 2}
COLONNES = ["Expression", "Langue", "Sens", "Exemple", "Pays", "Époque", "Certitude", "Sources", "Fiches"]


def cle_tri(texte):
    sans_accents = unicodedata.normalize("NFD", texte).encode("ascii", "ignore").decode()
    return sans_accents.lower()


def collecter():
    entrees = {}
    for chemin in toutes_les_fiches():
        f = lire_fiche(chemin)
        titres = {s.get("N°", ""): s.get("Titre", "") for s in f["tables"].get("Sources", [])}
        for g in f["tables"].get("Glossaire", []):
            if not g.get("Expression"):
                continue
            cle = (cle_tri(g["Expression"]), cle_tri(g.get("Langue", "")), cle_tri(g.get("Sens", "")))
            refs = [r.strip() for r in g.get("Source", "").replace(";", ",").split(",") if r.strip()]
            sources = {f"{titres.get(r, r)}" for r in refs}
            certitude = normaliser_certitude(g.get("Certitude", "")) or "incertain"
            e = entrees.setdefault(cle, {
                "Expression": g["Expression"], "Langue": g.get("Langue", ""), "Sens": g.get("Sens", ""),
                "Exemple": g.get("Exemple", ""), "Pays": set(), "Époque": set(), "Certitude": certitude,
                "Sources": set(), "Fiches": set()})
            e["Pays"].add(f["entete"].get("pays", ""))
            e["Époque"].add(f["entete"].get("epoque", ""))
            e["Sources"] |= sources
            e["Fiches"].add(Path(chemin).name)
            if ORDRE_PRUDENCE[certitude] < ORDRE_PRUDENCE[e["Certitude"]]:
                e["Certitude"] = certitude
    lignes = []
    for e in entrees.values():
        lignes.append({k: ("; ".join(sorted(x for x in v if x)) if isinstance(v, set) else v) for k, v in e.items()})
    return sorted(lignes, key=lambda l: (cle_tri(l["Expression"]), cle_tri(l["Langue"])))


def ecrire_md(chemin, lignes, titre):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    out = [f"# {titre}", "", "_Fichier généré par `python3 outils/glossaire.py` — ne pas modifier à la main :"
           " corriger les fiches puis relancer._", "", f"{len(lignes)} expression(s).", "",
           "| " + " | ".join(COLONNES) + " |", "|" + "---|" * len(COLONNES)]
    for l in lignes:
        out.append("| " + " | ".join(l[c].replace("|", "/") for c in COLONNES) + " |")
    chemin.write_text("\n".join(out) + "\n", encoding="utf-8")


def main():
    lignes = collecter()
    central = RACINE / "glossaire-central"
    ecrire_md(central / "glossaire.md", lignes, "Glossaire central — tous pays")
    with open(central / "glossaire.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNES)
        w.writeheader()
        w.writerows(lignes)
    par_pays = defaultdict(list)
    for l in lignes:
        for p in l["Pays"].split("; "):
            par_pays[p].append(l)
    for dossier in sorted((RACINE / "pays").iterdir()):
        if dossier.is_dir():
            ecrire_md(dossier / "glossaire" / "glossaire.md", par_pays.get(dossier.name, []),
                      f"Glossaire — {dossier.name}")
    print(f"{len(lignes)} expression(s) unique(s) → glossaire-central/glossaire.md (+ .csv) et glossaires par pays.")


if __name__ == "__main__":
    main()
