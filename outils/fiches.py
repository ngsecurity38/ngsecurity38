"""Lecture des fiches au format modeles/fiche.md (module partagé par les outils)."""
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CERTITUDES = {"confirmé", "témoignage unique", "incertain"}
CHAMPS_ENTETE = ["type", "nom", "pays", "ville", "epoque", "support", "langues"]
SECTIONS = ["Contexte", "Résumé", "Glossaire", "Certitude", "Sources", "Droits"]


def _sans_commentaires(texte):
    return re.sub(r"<!--.*?-->", "", texte, flags=re.S)


def lire_fiche(chemin):
    """Retourne {'entete': {..}, 'sections': {titre: texte}, 'tables': {titre: [dict, ...]}}."""
    brut = Path(chemin).read_text(encoding="utf-8")
    entete, corps = {}, brut
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", brut, flags=re.S)
    if m:
        for ligne in m.group(1).splitlines():
            if ":" in ligne:
                cle, val = ligne.split(":", 1)
                entete[cle.strip()] = val.strip()
        corps = m.group(2)
    corps = _sans_commentaires(corps)
    sections, tables = {}, {}
    for bloc in re.split(r"^## ", corps, flags=re.M)[1:]:
        titre, _, texte = bloc.partition("\n")
        titre = titre.strip()
        sections[titre] = texte.strip()
        tables[titre] = lire_tableau(texte)
    return {"chemin": str(Path(chemin).resolve()), "entete": entete, "sections": sections, "tables": tables}


def lire_tableau(texte):
    """Lit le premier tableau Markdown d'un texte (lignes « | » contiguës) ; ignore les lignes vides du tableau."""
    lignes = []
    for l in texte.splitlines():
        if l.strip().startswith("|"):
            lignes.append(l.strip())
        elif lignes:
            break
    if len(lignes) < 2:
        return []
    cellules = lambda l: [c.strip() for c in l.strip("|").split("|")]
    entetes = cellules(lignes[0])
    lignes_donnees = []
    for l in lignes[2:]:
        valeurs = cellules(l)
        if not any(valeurs):
            continue
        valeurs += [""] * (len(entetes) - len(valeurs))
        lignes_donnees.append(dict(zip(entetes, valeurs)))
    return lignes_donnees


def toutes_les_fiches():
    return sorted(p for p in RACINE.glob("pays/*/fiches/*.md") if not p.name.startswith("ancienne_"))


def normaliser_certitude(valeur):
    v = valeur.strip().lower()
    return v if v in CERTITUDES else None
