"""Génère un brouillon de script vidéo au format fixe à partir d'une fiche.

Usage : python3 outils/generer_script.py <fiche.md> [--format short|long] [--public "jeunes curieux"] [--sortie f.md]
Tableau : # | Partie | Début | Durée | Image | Voix off | Texte à l'écran | Son
Règles appliquées (CLAUDE.md) :
  - phrases de 12 mots max, un changement visuel toutes les 6 s max ;
  - pas de logo ni de présentation : on ouvre sur l'accroche, tirée des « Moments forts » ;
  - faits « confirmé » tels quels, « témoignage unique » précédés de « Selon une source », « incertain » exclus ;
  - short : accroche → moment fort → faits → expression → question ;
  - long : accroche → promesse/preuve/chemin → enjeu → boucle ouverte → développement → chute → appel.
Les passages marqués [À ÉCRIRE] sont à rédiger par l'humain ou par Claude à partir des fiches.
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fiches import RACINE, lire_fiche, normaliser_certitude
from texte import CHANGEMENT_MAX_S, MOTS_PAR_SECONDE, mots, phrases, raccourcir

UTILISABLES = ("confirmé", "témoignage unique")
TITRE_MAX = 100


def formuler(texte, certitude):
    texte = texte.strip().rstrip(".")
    if certitude == "témoignage unique":
        return "Selon une source, " + texte[0].lower() + texte[1:] + "."
    return texte + "."


def duree(phrase):
    if phrase.startswith("[À ÉCRIRE"):
        return CHANGEMENT_MAX_S
    return max(2, min(CHANGEMENT_MAX_S, math.ceil(len(mots(phrase)) / MOTS_PAR_SECONDE)))


def matiere(fiche):
    t = fiche["tables"]
    faits, exclus = [], []
    for c in t.get("Certitude", []):
        niveau = normaliser_certitude(c.get("Certitude", ""))
        if not c.get("Affirmation"):
            continue
        (faits if niveau in UTILISABLES else exclus).append(c)
    moments = [m for m in t.get("Moments forts", [])
               if m.get("Moment") and normaliser_certitude(m.get("Certitude", "")) in UTILISABLES]
    exclus += [{"Affirmation": f"(moment fort) {m['Moment']}", "Certitude": m.get("Certitude", "")}
               for m in t.get("Moments forts", [])
               if m.get("Moment") and normaliser_certitude(m.get("Certitude", "")) not in UTILISABLES]
    vues, glossaire = set(), []
    for g in t.get("Glossaire", []):
        cle = g.get("Expression", "").strip().lower()
        if cle and cle not in vues and normaliser_certitude(g.get("Certitude", "")) in UTILISABLES:
            vues.add(cle)
            glossaire.append(g)
    return faits, exclus, moments, glossaire


def accroche(fiche, moments, faits):
    e = fiche["entete"]
    ville, nom = e.get("ville", ""), e.get("nom", "?")
    par_type = {m.get("Type", "").lower(): m for m in moments}
    if "phrase culte" in par_type:
        m = par_type["phrase culte"]
        return [f"Cette phrase, tout {ville} la connaît.", formuler(m["Moment"], normaliser_certitude(m["Certitude"])),
                "Mais d'où vient-elle ?"], m
    if moments:
        m = moments[0]
        return [formuler(m["Moment"], normaliser_certitude(m["Certitude"]))], m
    if faits:
        return [formuler(faits[0]["Affirmation"], normaliser_certitude(faits[0]["Certitude"]))], None
    return [f"[À ÉCRIRE : accroche sur {nom} — aucun moment fort ni fait utilisable dans la fiche]"], None


def titre_propose(fiche, fmt, moment):
    e = fiche["entete"]
    nom = e.get("nom", "?")
    if fmt == "long":
        titre = f"L'histoire de {nom} : {e.get('ville', '')}, {e.get('epoque', '')}"
    elif moment:
        titre = f"{nom} : {moment['Moment'].rstrip('.')}"
    else:
        titre = f"{nom} — la petite histoire"
    return titre if len(titre) <= TITRE_MAX else titre[:TITRE_MAX - 1].rstrip() + "…"


def construire(fiche, fmt, public):
    e = fiche["entete"]
    nom = e.get("nom", "?")
    faits, exclus, moments, glossaire = matiere(fiche)
    ouverture, moment_accroche = accroche(fiche, moments, faits)
    autres_moments = [m for m in moments if m is not moment_accroche]
    plan = []  # (partie, voix off, image, texte écran, son)

    def ajouter(partie, texte, image, ecran="", son=""):
        for i, p in enumerate(raccourcir(texte) if not texte.startswith("[À ÉCRIRE") else [texte]):
            plan.append((partie, p, image if i == 0 else image + " — nouvel angle", ecran if i == 0 else "",
                         son if i == 0 else ""))

    for i, p in enumerate(ouverture):
        ajouter("Accroche", p, f"[À créer] Moment fort : « {' '.join(mots(p)[:6])}… »",
                nom.upper() if i == 0 else "", "Musique rumba" if i == 0 else "")

    if fmt == "short":
        for c in faits[:3]:
            for p in phrases(formuler(c["Affirmation"], normaliser_certitude(c["Certitude"]))):
                ajouter("Développement", p, f"[À créer] Illustrer : « {' '.join(mots(p)[:6])}… »")
        for g in glossaire[:1]:
            ajouter("Chute", f"« {g['Expression']} », ça veut dire : {g.get('Sens', '')}.",
                    "[À créer] Tonton Mbote explique", f"« {g['Expression']} » = {g.get('Sens', '')}", "Effet « ding »")
        ajouter("Appel", f"Et toi, tu te souviens de {nom} ?", "[À créer] Tonton Mbote clin d'œil",
                "Dis-le en commentaire 👇", "Ba-dum-tss")
    else:
        ajouter("Promesse", f"Dans cette vidéo, l'histoire de {nom}.", "[À créer] Titre animé sur archives dessinées")
        if faits:
            c = faits[0]
            ajouter("Preuve", formuler(c["Affirmation"], normaliser_certitude(c["Certitude"])),
                    "[À créer] Illustration du premier fait")
        ajouter("Chemin", "[À ÉCRIRE : le plan de la vidéo en une phrase]", "[À créer] Sommaire visuel")
        ajouter("Enjeu", f"[À ÉCRIRE : pourquoi {nom} compte pour le public « {public} »]", "[À créer] Tonton Mbote face caméra")
        boucle = next((m for m in autres_moments if m.get("Type", "").lower() in ("fait inattendu", "anecdote de coulisses")),
                      autres_moments[0] if autres_moments else None)
        if boucle:
            ajouter("Boucle ouverte", f"Et à la fin, tu sauras pourquoi : [À ÉCRIRE : teaser de « {boucle['Moment']} »]",
                    "[À créer] Image mystère floutée")
        else:
            ajouter("Boucle ouverte", "[À ÉCRIRE : aucun moment fort pour la boucle ouverte — en ajouter un dans la fiche]",
                    "[À créer] Image mystère")
        for n, c in enumerate(faits[1:], 1):
            for p in phrases(formuler(c["Affirmation"], normaliser_certitude(c["Certitude"]))):
                ajouter(f"Développement {n}", p, f"[À créer] Illustrer : « {' '.join(mots(p)[:6])}… »")
            ajouter(f"Développement {n}", "[À ÉCRIRE : preuve, surprise ou enjeu qui fait monter la séquence]",
                    "[À créer] Plan de relance")
        for g in glossaire[:3]:
            ajouter("Développement — mots", f"« {g['Expression']} », ça veut dire : {g.get('Sens', '')}.",
                    "[À créer] Bulle de texte", f"« {g['Expression']} »")
        if boucle:
            ajouter("Chute", formuler(boucle["Moment"], normaliser_certitude(boucle["Certitude"])),
                    "[À créer] Révélation du moment promis", "", "Ba-dum-tss")
        ajouter("Appel", "[À ÉCRIRE : invitation à la vidéo suivante, liée à celle-ci]",
                "[À créer] Écran de fin avec la vidéo suivante", "Quelle troupe ensuite ? 👇")
    lignes, debut = [], 0
    for partie, voix, image, ecran, son in plan:
        d = duree(voix)
        lignes.append((partie, debut, d, image, voix, ecran, son))
        debut += d
    return lignes, faits, exclus, titre_propose(fiche, fmt, moment_accroche)


def rendre(fiche, fmt, public, lignes, faits, exclus, titre):
    sources = {x.get("N°"): x for x in fiche["tables"].get("Sources", [])}
    total = sum(l[2] for l in lignes)
    out = [f"# Script — {fiche['entete'].get('nom', '?')} ({fmt})", "",
           f"_Brouillon généré par `outils/generer_script.py` depuis `{Path(fiche['chemin']).relative_to(RACINE)}`._",
           f"_Public : {public} · durée du squelette : {total} s · vérifier avec `python3 outils/rythme.py`._", "",
           f"**Titre proposé** ({len(titre)}/{TITRE_MAX} car.) : {titre}", "",
           "**Miniature** : [À CRÉER] visage expressif de Tonton Mbote + 3 mots maximum, cohérents avec le titre "
           "et les 10 premières secondes.", "",
           "| # | Partie | Début | Durée | Image | Voix off | Texte à l'écran | Son |", "|---|---|---|---|---|---|---|---|"]
    for i, (partie, debut, d, image, voix, ecran, son) in enumerate(lignes, 1):
        out.append(f"| {i} | {partie} | {debut // 60}:{debut % 60:02d} | {d} s | {image} | {voix} | {ecran} | {son} |")
    out += ["", "## Vérifications avant tournage", "", "| Fait utilisé | Certitude | Sources |", "|---|---|---|"]
    for c in faits:
        refs = ", ".join(f"{r.strip()} ({sources.get(r.strip(), {}).get('Titre', '?')})"
                         for r in c.get("Sources", "").split(",") if r.strip())
        out.append(f"| {c['Affirmation']} | {c['Certitude']} | {refs} |")
    if exclus:
        out += ["", "**Exclus (incertains) — à vérifier avant usage :**"] + [f"- {c['Affirmation']}" for c in exclus]
    if fmt == "short" and total > 180:
        out += ["", f"⚠ {total} s : un Short dure 3 min maximum (viser 30-60 s)."]
    if fmt == "long":
        out += ["", "⚠ Vidéo longue visée : 10 à 20 min. Compléter les passages [À ÉCRIRE] et ajouter des faits "
                "dans la fiche si le développement est trop court. Prévoir 2 à 4 Shorts tirés des moments forts."]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fiche")
    ap.add_argument("--format", choices=["short", "long"], default="short")
    ap.add_argument("--public", default="à préciser (voir modeles/public_cible.md)")
    ap.add_argument("--sortie")
    args = ap.parse_args()
    fiche = lire_fiche(args.fiche)
    lignes, faits, exclus, titre = construire(fiche, args.format, args.public)
    pays = fiche["entete"].get("pays") or "RDC"
    nom_fichier = f"{Path(args.fiche).stem}_{args.format}.md"
    sortie = Path(args.sortie) if args.sortie else RACINE / "pays" / pays / "scripts" / nom_fichier
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(rendre(fiche, args.format, args.public, lignes, faits, exclus, titre), encoding="utf-8")
    print(f"Script écrit : {sortie.relative_to(RACINE)} ({len(lignes)} plans, {sum(l[2] for l in lignes)} s) — titre : {titre}")


if __name__ == "__main__":
    main()
