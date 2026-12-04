"""Génère les sous-titres (.srt) et un article de blog à partir d'un script au format fixe.

Usage : python3 outils/sous_titres.py pays/RDC/scripts/xxx_script.md
Écrit, à côté du script : xxx_script.srt et xxx_script_article.md
Les sous-titres suivent la colonne « Durée » ; chaque bloc fait au plus 2 lignes de 42 caractères.
"""
import re
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fiches import lire_tableau
from rythme import secondes
from texte import duree_orale


def horodatage(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def blocs_srt(lignes):
    blocs, t = [], 0.0
    for l in lignes:
        voix = l.get("Voix off", "").strip()
        d = secondes(l.get("Durée", "")) or max(2, duree_orale(voix))
        if voix:
            morceaux = textwrap.wrap(voix, 42)
            paquets = [morceaux[i:i + 2] for i in range(0, len(morceaux), 2)]
            part = d / len(paquets)
            for k, p in enumerate(paquets):
                blocs.append((t + k * part, t + (k + 1) * part - 0.05, "\n".join(p)))
        t += d
    return blocs


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    chemin = Path(sys.argv[1])
    brut = chemin.read_text(encoding="utf-8")
    lignes = [l for l in lire_tableau(brut) if "Voix off" in l]
    if not lignes:
        print("Aucun tableau avec une colonne « Voix off » trouvé.")
        return 1
    blocs = blocs_srt(lignes)
    srt = "\n".join(f"{i}\n{horodatage(a)} --> {horodatage(b)}\n{txt}\n" for i, (a, b, txt) in enumerate(blocs, 1))
    chemin.with_suffix(".srt").write_text(srt, encoding="utf-8")

    titre = re.search(r"^# (?:Script — )?(.+)$", brut, flags=re.M)
    titre = titre.group(1).strip() if titre else chemin.stem
    corps = " ".join(l.get("Voix off", "").strip() for l in lignes if l.get("Voix off"))
    verifs = brut.split("## Vérifications avant tournage", 1)
    sources = verifs[1].strip() if len(verifs) == 2 else "_Sources : voir la fiche._"
    article = (f"# {titre}\n\n"
               f"_Article tiré de la vidéo « {titre} » de la chaîne Tonton Mbote. "
               f"Images et voix réalisées avec l'aide de l'IA._\n\n"
               f"{corps}\n\n## Sources et niveau de certitude\n\n{sources}\n\n"
               f"---\n_Relire et enrichir avant publication : ce texte reprend la voix off mot pour mot._\n")
    chemin.with_name(chemin.stem + "_article.md").write_text(article, encoding="utf-8")
    print(f"{len(blocs)} sous-titres → {chemin.with_suffix('.srt').name} ; article → {chemin.stem}_article.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
