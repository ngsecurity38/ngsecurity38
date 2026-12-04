"""Génère un script vidéo au format fixe à partir d'une fiche.

Usage : python3 outils/generer_script.py pays/RDC/fiches/rdc_troupe_salongo.md [--sortie chemin.md]
Format : tableau  # | Début | Durée | Image | Voix off | Texte à l'écran | Son
Contraintes appliquées : phrases de 12 mots max, une ligne (= un changement visuel) toutes les 6 s max.
Seuls les faits « confirmé » et « témoignage unique » (introduits par « Selon une source ») sont utilisés ;
les faits « incertain » sont listés à part et exclus. Le script est un BROUILLON à retravailler.
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fiches import RACINE, lire_fiche, normaliser_certitude
from texte import CHANGEMENT_MAX_S, MOTS_PAR_SECONDE, mots, phrases, raccourcir


def lignes_voix(texte):
    resultat = []
    for p in phrases(texte):
        resultat += raccourcir(p)
    return resultat


def duree(phrase):
    return max(2, min(CHANGEMENT_MAX_S, math.ceil(len(mots(phrase)) / MOTS_PAR_SECONDE)))


def construire(fiche):
    e, s, t = fiche["entete"], fiche["sections"], fiche["tables"]
    nom = e.get("nom", "?")
    sources = {x.get("N°"): x for x in t.get("Sources", [])}
    plan = []  # (voix off, image, texte écran, son)
    plan.append((f"Tu te souviens de {nom} ?", f"[À créer] Tonton Mbote face caméra, titre « {nom} »",
                 nom.upper(), "Musique rumba d'intro"))
    plan.append((f"{e.get('ville', '')}, {e.get('epoque', '')}.".strip(" ,"), "[À créer] Plan de la ville, effet VHS",
                 f"{e.get('ville', '')} · {e.get('epoque', '')}", "Ambiance rue"))
    faits_utilises, exclus = [], []
    for c in t.get("Certitude", []):
        niveau = normaliser_certitude(c.get("Certitude", ""))
        aff = c.get("Affirmation", "").strip().rstrip(".")
        if not aff:
            continue
        if niveau == "confirmé":
            texte = aff + "."
        elif niveau == "témoignage unique":
            texte = "Selon une source, " + aff[0].lower() + aff[1:] + "."
        else:
            exclus.append(c)
            continue
        faits_utilises.append(c)
        for v in lignes_voix(texte):
            plan.append((v, f"[À créer] Illustrer : « {' '.join(mots(v)[:6])}… »", "", ""))
    vues, retenues = set(), 0
    for g in t.get("Glossaire", []):
        cle = g.get("Expression", "").strip().lower()
        if retenues == 2 or cle in vues:
            continue
        if normaliser_certitude(g.get("Certitude", "")) in ("confirmé", "témoignage unique") and cle:
            vues.add(cle)
            retenues += 1
            plan.append((f"« {g['Expression']} », ça veut dire : {g.get('Sens', '')}.",
                         "[À créer] Tonton Mbote explique, bulle de texte", f"« {g['Expression']} » = {g.get('Sens', '')}",
                         "Petit effet « ding »"))
    plan.append((f"Et toi, tu te souviens de {nom} ?", "[À créer] Tonton Mbote clin d'œil",
                 "Dis-le en commentaire 👇", "Ba-dum-tss"))

    lignes, debut = [], 0
    for voix, image, ecran, son in plan:
        for i, v in enumerate(raccourcir(voix)):
            d = duree(v)
            lignes.append((debut, d, image if i == 0 else image + " — nouvel angle", v, ecran if i == 0 else "",
                           son if i == 0 else ""))
            debut += d
    return lignes, faits_utilises, exclus, sources


def rendre(fiche, lignes, faits, exclus, sources):
    e = fiche["entete"]
    total = sum(l[1] for l in lignes)
    out = [f"# Script — {e.get('nom', '?')}", "",
           f"_Brouillon généré par `outils/generer_script.py` depuis `{Path(fiche['chemin']).relative_to(RACINE)}`._",
           f"_Durée estimée : {total} s — vérifier avec `python3 outils/rythme.py`._", "",
           "| # | Début | Durée | Image | Voix off | Texte à l'écran | Son |", "|---|---|---|---|---|---|---|"]
    for i, (debut, d, image, voix, ecran, son) in enumerate(lignes, 1):
        out.append(f"| {i} | {debut // 60}:{debut % 60:02d} | {d} s | {image} | {voix} | {ecran} | {son} |")
    out += ["", "## Vérifications avant tournage", "", "| Fait utilisé | Certitude | Sources |", "|---|---|---|"]
    for c in faits:
        refs = ", ".join(f"{r.strip()} ({sources.get(r.strip(), {}).get('Titre', '?')})"
                         for r in c.get("Sources", "").split(",") if r.strip())
        out.append(f"| {c['Affirmation']} | {c['Certitude']} | {refs} |")
    if exclus:
        out += ["", "**Faits exclus (incertains) — à vérifier avant de les utiliser :**"]
        out += [f"- {c['Affirmation']}" for c in exclus]
    if total > 30:
        out += ["", f"⚠ {total} s : trop long pour un Short (30 s max). Retirer des lignes."]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fiche")
    ap.add_argument("--sortie")
    args = ap.parse_args()
    fiche = lire_fiche(args.fiche)
    lignes, faits, exclus, sources = construire(fiche)
    pays = fiche["entete"].get("pays") or "RDC"
    sortie = Path(args.sortie) if args.sortie else RACINE / "pays" / pays / "scripts" / (Path(args.fiche).stem + "_script.md")
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(rendre(fiche, lignes, faits, exclus, sources), encoding="utf-8")
    print(f"Script écrit : {sortie.relative_to(RACINE)} ({len(lignes)} plans, {sum(l[1] for l in lignes)} s)")


if __name__ == "__main__":
    main()
