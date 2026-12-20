# Plan de travail réel — projet IA embarquée GitHub

Objectif : un repo public qui prouve, chiffres mesurés sur cible, que
Houssam fait tourner de l'IA en temps réel sur du hardware embarqué.
Règle d'or : aucun chiffre sur GitHub/LinkedIn/CV avant mesure sur la carte.
Aucun code/donnée LCIS publié sans accord du superviseur.

## État au 20 décembre 2026 (vérifié)
- `uno-q-edge-ai-vision/` : code prêt, 6/6 tests unitaires OK (hôte),
  benchmark dry-run OK, checklists déploiement/mesures écrites.
- `dpc-stm32-benchmark/` : simulation PID/MPC/DPC faite (étiquetée
  simulation), inférence C pure testée sur hôte (sorties exactes),
  checklist flash écrite.
- Pas encore : compte GitHub, cartes en main, mesures sur cible, vidéos.

## Semaine 1 — 22-28 déc. 2026 (sans matériel, Mac seulement)
1. **Créer le compte GitHub** (Houssam, 10 min) : username pro type
   `houssam-ardem`, photo LinkedIn actuelle, bio courte IA embarquée.
2. Créer le repo public `embedded-ai-stm32`, pousser ce dossier tel quel
   (README honnête = déjà crédible : statut, tests, simulation étiquetée).
3. Installer Arduino App Lab + STM32CubeIDE sur le Mac.
4. Télécharger le modèle de détection, tester sur images sur le Mac,
   noter les chiffres Mac **comme chiffres Mac** (jamais comme cible).
5. Écrire à l'école : demande de prêt Nucleo F4/G4/H7 + câble USB
   (+ moteur DC avec encodeur si possible), confirmer durée prêt UNO Q
   + caméra USB. Noter modèles exacts dès réception.

## Semaine 2 — dès réception du matériel (cible : rentrée janvier)
### Projet 2 d'abord (le plus rapide à prouver : 1 journée)
1. Projet CubeIDE pour le modèle exact de Nucleo, ajouter
   `dpc_inference.c/.h` + `dpc_weights.h`.
2. Boucle fixe 100 Hz, vitesse simulée ou moteur+encodeur, commande PWM/log UART.
3. Mesurer : inférence µs via DWT (moyenne/max, 1 000 appels), RAM/Flash
   via `.map`, tenue 100 Hz. Flasher via ST-Link, vérifier moniteur série.
4. Remplir le tableau résultats du README depuis les logs, vidéo 60 s,
   push GitHub, ligne CV avec chiffres réels.

### Projet 1 ensuite (2-3 jours)
1. UNO Q + caméra : exemple officiel d'abord (valide les 2 processeurs).
2. Déployer le repo côté Linux, modèle TFLite, test image fixe puis caméra.
3. Boucle temps réel STM32U585 : messages bridge horodatés, LED matrix /
   servo, watchdog état sûr si heartbeat perdu.
4. Mesurer : inférence moyenne/p95 (200+ itérations, CSV dans `results/`),
   FPS caméra bout-en-bout, latence frame→action, période/jitter STM32,
   mémoire. Remplir README depuis les logs uniquement.
5. Vidéo 60 s : carte + caméra, détection live, action temps réel,
   chiffres mesurés à l'écran. Push, post LinkedIn, ligne CV.

## Semaine 3 — valorisation
- README final avec photos d'architecture et tableaux remplis.
- Post LinkedIn (vidéo + chiffres + lien repo), CV IA embarquée mis à jour
  avec les 2 lignes mesurées, lien GitHub ajouté au CV et au profil LinkedIn.
- Relances recruteurs LinkedIn avec le lien repo comme preuve.
- Rendre le matériel propre, avec remerciements ; garder repo et logs.

## Étapes restantes qui dépendent de Houssam
1. Créer le compte GitHub (identité/email/mot de passe = lui seul).
2. Récupérer UNO Q + caméra USB à l'école ; demander Nucleo + câble
   (+ moteur/encodeur si possible) ; noter modèles exacts et durée de prêt.
3. Valider le CV IA embarquée principal (en attente depuis le 17 déc.).
4. Filmer les vidéos 60 s une fois les mesures faites.

## Garde-fous
- Simulation/Mac toujours étiquetés comme tels ; hostname enregistré dans
  les logs benchmark pour éviter toute confusion.
- Aucun achat sans accord explicite ; vérifier d'abord ce qui est prêtable.
- Pas de publication LCIS sans accord ; ce repo est une réimplémentation propre.
- Anglais B2 jamais gonflé dans README/CV/LinkedIn.
