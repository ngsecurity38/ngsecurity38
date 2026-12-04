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
4. **Rythme vidéo** : un changement visuel au moins **toutes les 6 secondes** ; accroche dans la
   première phrase, question pour les commentaires à la fin. Formats : voir « Formats et rétention ».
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
Adapter le ton au public cible indiqué dans la demande (voir `modeles/public_cible.md`) ; s'il n'est pas
indiqué, le demander.

## Formats et rétention
| Format | Durée | Rôle | Contenu type |
|---|---|---|---|
| Short | 3 min max (viser 30-60 s) | Découverte, test d'idées | Une expression culte, un extrait commenté (si autorisé), une anecdote |
| Vidéo longue | 10 à 20 min | Fidélité, temps de visionnage, monétisation | L'histoire d'un artiste ou d'une époque |

Rythme de publication visé : **1 vidéo longue par semaine**, puis **2 à 4 Shorts** tirés de ses moments forts.

Règles d'écriture :
- **Titre** : 100 caractères maximum, clair, décrit ce qu'on va voir. Proposer une idée de miniature cohérente.
- **Les 10 premières secondes confirment le titre et la miniature** ; sinon, changer le titre ou l'accroche.
- **Pas de logo, pas de présentation, pas de long contexte au début.** Ouvrir directement sur l'accroche.
- **30 premières secondes = promesse → preuve → chemin** (ce qu'on va voir, un premier élément concret, le plan).
- **Boucle ouverte** : annoncer tôt un moment qui arrive plus tard (« le troisième sketch a fait scandale »),
  et le tenir — uniquement avec un fait présent dans les fiches.
- **Séquences qui montent** : chaque partie ajoute une preuve, une surprise ou un enjeu ; aucun temps mort.
- **Structure vidéo longue** : accroche → enjeu → boucle ouverte → développement → chute → appel à voir la vidéo suivante
  (détail dans `modeles/structure_video.md`, accroches dans `modeles/accroches.md`).
- S'appuyer sur la rubrique « Moments forts » des fiches pour l'accroche et les Shorts.
- Après publication, noter la rétention dans `suivi/retention.csv` ; à chaque nouveau script, relire les
  points de décrochage notés et couper ce qui y ressemble.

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
| `python3 outils/generer_script.py <fiche> [--format short\|long] [--public "…"]` | Brouillon de script au format fixe (partie / durée / image / voix off / texte écran / son), titre ≤ 100 car. et idée de miniature |
| `python3 outils/rythme.py <script ou texte> [--corriger]` | Phrases trop longues, passages sans changement visuel, durée orale |
| `python3 outils/sous_titres.py <script>` | Génère le .srt et un article de blog |
| `python3 outils/droits.py` | Contrôle le tableau des sources et droits |

Après toute modification de fiche : relancer `verifier_fiches.py` puis `glossaire.py`.
