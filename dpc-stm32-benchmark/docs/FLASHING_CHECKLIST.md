# Projet 2 — flasher le DPC sur un STM32 classique : checklist

Objectif : prouver, chiffres mesurés sur la carte, qu'un réseau de neurones
de contrôle prédictif (DPC) tourne en C temps réel à 100 Hz sur un
microcontrôleur STM32 — sans Linux, sans allocation dynamique.
Aucun chiffre n'est publié avant mesure sur cible.

## Ce qui est déjà prêt (17 déc. 2026, sans matériel)
- `sim/benchmark.py` : simulation PID / MPC / DPC (résultats simulation
  uniquement, dans `results/simulation_results.csv`).
- `firmware/dpc_inference.c` + `dpc_weights.h` : inférence C pure, corrigée
  le 17 déc. (l'ancien header déclarait `DPC_W1[1]` alors que le code lit
  16 poids — lecture hors limites sur cible).
- `tests/host_test.c` : test sur Mac/Linux, vérifié le 17 déc. — la sortie C
  correspond exactement au modèle Python (0→12,000 V, 80→7,870 V,
  160→0,000 V) et reste dans [0, 12] V.

Commande sur ton Mac, dans le dossier du projet :
```bash
cc -I firmware tests/host_test.c firmware/dpc_inference.c -lm -o /tmp/host_test && /tmp/host_test
```

## À demander à l'école (prêt, 0 €)
1. Une carte STM32 classique type Nucleo (F4, G4 ou H7 de préférence) —
   noter le modèle exact écrit sur la carte.
2. Le câble USB adapté à la carte.
3. Si possible : un petit moteur DC + encodeur (sinon on simule la vitesse
   dans le firmware, ce qui suffit pour mesurer inférence/RAM/Flash).
4. La durée du prêt.

## Le jour où tu as la carte
1. Installer STM32CubeIDE sur le Mac, créer un projet pour le modèle exact.
2. Ajouter `dpc_inference.c`, `dpc_inference.h`, `dpc_weights.h`.
3. Boucle fixe 100 Hz (timer ou SysTick) : lire/simuler la vitesse,
   appeler `dpc_control(vitesse, 80.0f)`, envoyer la commande (PWM ou log UART).
4. Mesurer avec le compteur de cycles DWT : temps d'inférence en µs
   (moyenne et max sur 1 000 appels).
5. Lire RAM et Flash dans le fichier `.map` du linker.
6. Flasher via le ST-Link intégré (bouton Run/Debug de CubeIDE), vérifier
   sur le moniteur série que la commande évolue comme le test Mac.
7. Noter : modèle de carte, fréquence d'horloge, µs d'inférence, RAM, Flash,
   tenue de la boucle 100 Hz. Ce sont ces chiffres, et eux seuls, qui vont
   dans le README et sur le CV.

## Différence avec le projet 1 (UNO Q)
- Projet 1 : gros modèle vision sous Linux (Qualcomm) + décision temps réel
  STM32U585. On déploie le modèle, on ne le « flashe » pas comme un firmware.
- Projet 2 : petit réseau flashé dans la Flash d'un STM32 classique,
  exécuté en C déterministe. C'est le vrai « flash », et la compétence
  firmware temps réel que les recruteurs embarqué demandent.
- Les deux ensemble montrent edge AI Linux ET firmware microcontrôleur.
