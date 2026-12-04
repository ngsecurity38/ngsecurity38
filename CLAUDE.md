# Projet : histoire de l'humour africain en vidéo (chaîne « Tonton Mbote »)

Ce fichier est relu par Claude Code à chaque session. Il fixe les règles du projet.

## Rôle de Claude
Claude organise, automatise et vérifie. Il n'apporte PAS de connaissances sur l'humour africain :
tout fait vient des fiches (`pays/*/fiches/`), validées par l'équipe et des témoins.

## Règles absolues
1. **N'inventer aucun fait** : ni date, ni nom, ni titre, ni expression, ni traduction.
   Si une information manque dans les fiches, écrire « Non trouvé dans les fiches » et dire quoi chercher.
2. **Toujours indiquer le niveau de certitude** de chaque fait utilisé, tel qu'il figure dans la fiche :
   - `confirmé` : au moins 2 sources indépendantes, ou un document d'époque fiable ;
   - `témoignage unique` : une seule source ou un seul témoin → dire « selon un témoin… » ;
   - `incertain` : à ne pas utiliser dans une vidéo publique, sauf sous forme de question.
   Ne jamais « monter » un niveau de certitude. Signaler les contradictions entre fiches.
3. **Écrire pour l'oral** : phrases de **12 mots maximum**, une idée par phrase, mots simples.
4. **Rythme vidéo** : un changement visuel au moins **toutes les 6 secondes** ; Shorts de 30 s max,
   accroche dans la première phrase, question pour les commentaires à la fin.
5. **Droits d'auteur** : ne jamais recopier les dialogues d'un sketch existant. Résumer, ou créer
   des scènes originales « dans l'esprit de ». Un extrait ou une adaptation fidèle n'est utilisé que si
   `suivi/droits.csv` indique `autorisé`.
6. **Langues africaines** : n'utiliser que les expressions du glossaire. Toute autre phrase en lingala,
   nouchi, etc. est marquée `À FAIRE ÉCRIRE PAR UN LOCUTEUR NATIF`.
7. **Mention IA** : chaque vidéo publiée déclare « images et voix réalisées avec l'aide de l'IA ».
8. Ne rien publier sur YouTube ou TikTok sans l'accord explicite de l'utilisateur.

## Style et ton
Humour bienveillant, respect des artistes et de leurs familles, ton d'un tonton qui raconte.
Personnages récurrents : Tonton Mbote (vieux, fier, roi de la punchline) et Kévino (neveu patient).

## Arborescence
```
CLAUDE.md                 ← ces règles
modeles/                  ← modèle de fiche, instructions projet Claude, grille de test
pays/<Pays>/
  fiches/                 ← une fiche par artiste, troupe ou sketch (format modeles/fiche.md)
  glossaire/              ← glossaire du pays (généré)
  sources/                ← notes de recherche, témoignages, listes
  scripts/                ← scripts vidéo (générés puis retravaillés)
  videos-publiees/        ← une note par vidéo publiée (lien, date, stats, corrections)
glossaire-central/        ← glossaire tous pays (généré)
suivi/droits.csv          ← extraits utilisés, auteurs, durée, statut d'autorisation
outils/                   ← scripts Python (aucune dépendance externe)
pilote-tonton-mbote/      ← épisodes pilotes, montage vidéo, plan de publication
```

## Outils (lancer depuis la racine du dépôt)
| Commande | Rôle |
|---|---|
| `python3 outils/verifier_fiches.py [fichier…]` | Vérifie que chaque fiche est complète, signale les champs vides |
| `python3 outils/glossaire.py` | Rassemble toutes les expressions en un glossaire trié, sans doublons |
| `python3 outils/generer_script.py <fiche>` | Produit un script au format fixe (durée / image / voix off / texte écran / son) |
| `python3 outils/rythme.py <script ou texte> [--corriger]` | Phrases trop longues, passages sans changement visuel, durée orale |
| `python3 outils/sous_titres.py <script>` | Génère le .srt et un article de blog |
| `python3 outils/droits.py` | Contrôle le tableau des sources et droits |

Après toute modification de fiche : relancer `verifier_fiches.py` puis `glossaire.py`.
