"""Vérifie que chaque fiche est complète (contexte, glossaire, sources, certitude) et signale les champs vides.

Usage : python3 outils/verifier_fiches.py            (toutes les fiches de pays/*/fiches)
        python3 outils/verifier_fiches.py fiche.md   (une ou plusieurs fiches)
Code de sortie 1 si au moins une fiche a une erreur.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fiches import CERTITUDES, CHAMPS_ENTETE, SECTIONS, lire_fiche, normaliser_certitude, toutes_les_fiches


def verifier(chemin):
    f = lire_fiche(chemin)
    erreurs, alertes = [], []
    for champ in CHAMPS_ENTETE:
        if not f["entete"].get(champ):
            erreurs.append(f"en-tête : champ « {champ} » vide")
    for s in SECTIONS:
        if s not in f["sections"]:
            erreurs.append(f"rubrique « ## {s} » absente")
        elif not f["sections"][s].strip(" |-\n"):
            erreurs.append(f"rubrique « {s} » vide")

    sources = f["tables"].get("Sources", [])
    numeros = {s.get("N°", "").strip() for s in sources}
    if not sources:
        erreurs.append("Sources : aucune source")
    for s in sources:
        for col in ("Titre", "Lien"):
            if not s.get(col):
                erreurs.append(f"Sources {s.get('N°', '?')} : colonne « {col} » vide")
        for col in ("Auteur", "Date"):
            if not s.get(col):
                alertes.append(f"Sources {s.get('N°', '?')} : « {col} » vide (écrire « inconnu » si besoin)")

    def verifier_refs(texte, ou):
        for ref in [r.strip() for r in texte.replace(";", ",").split(",") if r.strip()]:
            if ref not in numeros:
                erreurs.append(f"{ou} : renvoi « {ref} » absent du tableau Sources")

    certitudes = f["tables"].get("Certitude", [])
    if not certitudes:
        erreurs.append("Certitude : aucune affirmation évaluée")
    for i, c in enumerate(certitudes, 1):
        if not c.get("Affirmation"):
            erreurs.append(f"Certitude ligne {i} : affirmation vide")
        if not normaliser_certitude(c.get("Certitude", "")):
            erreurs.append(f"Certitude ligne {i} : « {c.get('Certitude', '')} » n'est pas {sorted(CERTITUDES)}")
        if not c.get("Sources"):
            erreurs.append(f"Certitude ligne {i} : aucune source indiquée")
        else:
            verifier_refs(c["Sources"], f"Certitude ligne {i}")

    moments = [m for m in f["tables"].get("Moments forts", []) if m.get("Moment")]
    if "Moments forts" not in f["sections"]:
        alertes.append("rubrique « ## Moments forts » absente (utile pour l'accroche et les Shorts)")
    elif not moments:
        alertes.append("Moments forts : aucun moment renseigné (phrase culte, scène drôle, fait inattendu, coulisses)")
    for i, m in enumerate(moments, 1):
        if m.get("Certitude") and not normaliser_certitude(m["Certitude"]):
            erreurs.append(f"Moments forts ligne {i} : certitude « {m['Certitude']} » invalide")
        if not m.get("Certitude") or not m.get("Source"):
            erreurs.append(f"Moments forts ligne {i} : certitude ou source manquante")
        elif m.get("Source"):
            verifier_refs(m["Source"], f"Moments forts ligne {i}")

    glossaire = f["tables"].get("Glossaire", [])
    if not glossaire:
        erreurs.append("Glossaire : aucune expression")
    for i, g in enumerate(glossaire, 1):
        for col in ("Expression", "Langue", "Sens", "Certitude", "Source"):
            if not g.get(col):
                erreurs.append(f"Glossaire ligne {i} : colonne « {col} » vide")
        if g.get("Certitude") and not normaliser_certitude(g["Certitude"]):
            erreurs.append(f"Glossaire ligne {i} : certitude « {g['Certitude']} » invalide")
        if g.get("Source"):
            verifier_refs(g["Source"], f"Glossaire ligne {i}")
        if not g.get("Exemple"):
            alertes.append(f"Glossaire ligne {i} : pas d'exemple d'usage")
    return erreurs, alertes


def main():
    chemins = [Path(a) for a in sys.argv[1:]] or toutes_les_fiches()
    if not chemins:
        print("Aucune fiche trouvée dans pays/*/fiches/.")
        return 0
    nb_ko = 0
    for c in chemins:
        erreurs, alertes = verifier(c)
        statut = "COMPLÈTE" if not erreurs else f"INCOMPLÈTE ({len(erreurs)} erreur(s))"
        print(f"\n== {c} : {statut}")
        for e in erreurs:
            print(f"  ✗ {e}")
        for a in alertes:
            print(f"  ⚠ {a}")
        nb_ko += bool(erreurs)
    print(f"\nRésumé : {len(chemins) - nb_ko}/{len(chemins)} fiche(s) complète(s).")
    return 1 if nb_ko else 0


if __name__ == "__main__":
    sys.exit(main())
