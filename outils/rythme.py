"""Contrôle le rythme d'un script ou d'un texte destiné à l'oral.

Usage : python3 outils/rythme.py <script.md ou texte.txt> [--corriger]
Signale :
  - les phrases de plus de 12 mots ;
  - les passages de plus de 6 s sans changement visuel ;
  - la durée orale estimée (2,5 mots/s), et les plans trop courts pour leur voix off.
--corriger : écrit <fichier>_corrige.md avec les phrases longues coupées et les plans trop longs dédoublés.
Les corrections de fond (ton, humour, faits) restent à faire par l'humain ou par Claude sur demande.
"""
import argparse
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fiches import lire_tableau
from texte import CHANGEMENT_MAX_S, MOTS_MAX, MOTS_PAR_SECONDE, duree_orale, mots, phrases, raccourcir


def secondes(valeur):
    m = re.search(r"(\d+(?:[.,]\d+)?)", valeur or "")
    return float(m.group(1).replace(",", ".")) if m else None


def analyser_tableau(lignes):
    problemes, total_oral, total_prevu = [], 0, 0
    plan_courant, duree_plan, debut_plan = None, 0, 1
    for i, l in enumerate(lignes, 1):
        voix = l.get("Voix off", "")
        d = secondes(l.get("Durée", "")) or duree_orale(voix)
        oral = duree_orale(voix)
        total_oral += oral
        total_prevu += d
        for p in phrases(voix):
            if len(mots(p)) > MOTS_MAX:
                problemes.append(f"ligne {i} : phrase de {len(mots(p))} mots (max {MOTS_MAX}) : « {p} »")
        if oral > d + 0.5:
            problemes.append(f"ligne {i} : la voix off dure ~{oral:.1f} s mais le plan n'en a que {d:g}")
        image = (l.get("Image", "") or "").split("(suite")[0].strip()
        if image and image != plan_courant:
            plan_courant, duree_plan, debut_plan = image, 0, i
        duree_plan += d
        if duree_plan > CHANGEMENT_MAX_S:
            problemes.append(f"lignes {debut_plan}-{i} : {duree_plan:g} s sans changement visuel (max {CHANGEMENT_MAX_S})")
            plan_courant, duree_plan = None, 0
    return problemes, total_oral, total_prevu


def analyser_texte(texte):
    problemes, total = [], 0
    for n, paragraphe in enumerate([p for p in texte.split("\n\n") if p.strip()], 1):
        d = duree_orale(paragraphe)
        total += d
        if d > CHANGEMENT_MAX_S:
            problemes.append(f"paragraphe {n} : ~{d:.1f} s d'oral, prévoir au moins {math.ceil(d / CHANGEMENT_MAX_S)} plans")
        for p in phrases(paragraphe):
            if len(mots(p)) > MOTS_MAX:
                problemes.append(f"paragraphe {n} : phrase de {len(mots(p))} mots : « {p} »")
    return problemes, total


def corriger_tableau(brut, lignes):
    entetes = list(lignes[0].keys())
    nouvelles = []
    for l in lignes:
        morceaux = []
        for p in phrases(l.get("Voix off", "")) or [""]:
            morceaux += raccourcir(p)
        # regroupe les morceaux par plans de 6 s max
        groupe, groupes = [], []
        for m in morceaux:
            if groupe and duree_orale(" ".join(groupe + [m])) > CHANGEMENT_MAX_S:
                groupes.append(groupe)
                groupe = []
            groupe.append(m)
        groupes.append(groupe)
        for j, g in enumerate(groupes):
            ligne = dict(l)
            ligne["Voix off"] = " ".join(g)
            ligne["Durée"] = f"{max(2, math.ceil(duree_orale(ligne['Voix off'])))} s"
            if j:
                ligne["Image"] = (l.get("Image", "") + " (nouveau plan)").strip()
                for col in ("Texte à l'écran", "Son"):
                    if col in ligne:
                        ligne[col] = ""
            nouvelles.append(ligne)
    debut = 0
    for i, l in enumerate(nouvelles, 1):
        if "#" in l:
            l["#"] = str(i)
        if "Début" in l:
            l["Début"] = f"{debut // 60}:{debut % 60:02d}"
        debut += int(secondes(l["Durée"]))
    tableau = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    tableau += ["| " + " | ".join(l.get(c, "") for c in entetes) + " |" for l in nouvelles]
    lignes_brut = brut.splitlines()
    idx = [k for k, x in enumerate(lignes_brut) if x.strip().startswith("|")]
    return "\n".join(lignes_brut[:idx[0]] + tableau + lignes_brut[idx[-1] + 1:]) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fichier")
    ap.add_argument("--corriger", action="store_true")
    args = ap.parse_args()
    brut = Path(args.fichier).read_text(encoding="utf-8")
    lignes = [l for l in lire_tableau(brut) if "Voix off" in l]
    if lignes:
        problemes, oral, prevu = analyser_tableau(lignes)
        print(f"Script : {len(lignes)} plans · durée prévue {prevu:g} s · durée orale estimée {oral:.1f} s")
    else:
        problemes, oral = analyser_texte(brut)
        print(f"Texte : durée orale estimée {oral:.1f} s ({MOTS_PAR_SECONDE} mots/s)")
    if problemes:
        print(f"{len(problemes)} problème(s) :")
        for p in problemes:
            print(f"  ✗ {p}")
    else:
        print("✓ Rythme conforme (phrases ≤ 12 mots, changement visuel ≤ 6 s).")
    if args.corriger:
        if lignes:
            corrige = corriger_tableau(brut, lignes)
        else:
            corrige = "\n\n".join(" ".join(sum((raccourcir(p) for p in phrases(par)), []))
                                  for par in brut.split("\n\n") if par.strip()) + "\n"
        sortie = Path(args.fichier).with_name(Path(args.fichier).stem + "_corrige.md")
        sortie.write_text(corrige, encoding="utf-8")
        print(f"Version corrigée : {sortie}")
    return 1 if problemes else 0


if __name__ == "__main__":
    sys.exit(main())
