"""Outils de texte pour l'oral (module partagé) : découpage en phrases courtes et durée estimée."""
import re

MOTS_MAX = 12          # règle CLAUDE.md : 12 mots maximum par phrase
MOTS_PAR_SECONDE = 2.5  # débit oral moyen en français (~150 mots/minute)
CHANGEMENT_MAX_S = 6    # un changement visuel au moins toutes les 6 secondes
# (séparateur, mot gardé au début de la 2e phrase) — par ordre de préférence
COUPURES = [(" ; ", ""), (" : ", ""), (", et ", "Et"), (", mais ", "Mais"), (" mais ", "Mais"),
            (", donc ", "Donc"), (" donc ", "Donc"), (", car ", "Car"), (" car ", "Car"),
            (", puis ", "Puis"), (" puis ", "Puis"), (" parce que ", "Parce que"), (", ", ""),
            (" quand ", "Quand"), (" pendant ", "Pendant"), (" avec ", "Avec"), (" pour ", "Pour"),
            (" dans ", "Dans"), (" et ", "Et"), (" qui ", "Ils")]


def mots(texte):
    return re.findall(r"[\wÀ-ÿ'’-]+", texte)


def phrases(texte):
    texte = re.sub(r"\s+", " ", texte.strip())
    morceaux = re.split(r"(?<=[.!?…])\s+(?=[«A-ZÀ-Ý0-9\"])", texte)
    return [m.strip() for m in morceaux if m.strip()]


def duree_orale(texte):
    return len(mots(texte)) / MOTS_PAR_SECONDE


def raccourcir(phrase, maxi=MOTS_MAX):
    """Coupe une phrase trop longue à une articulation naturelle, sinon au milieu. Retourne une liste."""
    if len(mots(phrase)) <= maxi:
        return [phrase]
    for coupure, debut in COUPURES:
        if coupure == " qui ":
            continue  # « qui » change le sens : laissé à la correction humaine
        idx = [m.start() for m in re.finditer(re.escape(coupure), phrase)]
        for i in sorted(idx, key=lambda i: abs(len(mots(phrase[:i])) - len(mots(phrase)) / 2)):
            gauche, droite = phrase[:i].strip(" ,;:"), phrase[i + len(coupure):].strip()
            if len(mots(gauche)) >= 3 and len(mots(droite)) >= 3:
                droite = (debut + " " + droite) if debut else droite
                gauche = gauche.rstrip(".") + "."
                droite = droite[0].upper() + droite[1:]
                return raccourcir(gauche, maxi) + raccourcir(droite, maxi)
    return [phrase]  # pas de coupure naturelle : signalé par rythme.py, à reformuler
