# Reprise — test des voix ElevenLabs (à lire au début de la nouvelle session)

État au 4 déc. 2026 : le connecteur ElevenLabs de claude.ai est connecté côté compte,
mais l'ancienne session gardait une connexion périmée (refusée). Nouvelle session nécessaire.

## À faire dans la nouvelle session
1. Vérifier que les outils `mcp__ElevenLabs__*` répondent (liste des voix, abonnement).
2. Test de 30 s, mêmes répliques pour chaque voix :
   - « Mbote Kévino ! » · « Eh Nzambe, c'est quoi ça ? » · « Tonton, c'est juste une télé. »
   - Voix à l'accent africain proposées : Tony (fsYODoWLWYJ5ai6CAN3M), Isac (SomyDQQmnE7TsltdiDgp)
     + éventuellement une voix « conçue » (vieil homme kinois, chaleureux, fier).
   - Pas d'autre lingala que le glossaire (règle 6 de CLAUDE.md).
3. Envoyer les échantillons à l'utilisateur → il choisit la voix de Tonton Mbote (et de Kévino).
4. Refaire l'ép. 3 `episode3/tonton_mbote_ep3.json` avec ces voix
   (`build/build_video.py`, dossier de voix 00.mp3…), vérifier par transcription VideoDB.
5. Sortie ép. 3 : décalage proposé du 9 au 16 déc. — à confirmer ; rien n'est publié sans accord.

## Nettoyage
- Connexions Composio ElevenLabs restées « en attente » (tonton-voix, tonton-voix-2) : à supprimer si inutiles.
- Clé API saisie dans le formulaire de secret réseau (api.elevenlabs.io) : refusée (« Invalid API key »), à remplacer ou supprimer.
