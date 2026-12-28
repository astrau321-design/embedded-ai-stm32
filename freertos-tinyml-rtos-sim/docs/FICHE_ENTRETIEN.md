# Fiche entretien — RTOS + TinyML
Phrase: "J'ai simulé une architecture FreeRTOS capteur 100Hz, queue bornée, inférence TinyML INT8 prioritaire, deadline 10ms et watchdog; en simulation déterministe 1000 échantillons sans drop ni miss, et le test surcharge montre les misses. Ce n'est pas une mesure STM32: sur carte je mesurerai DWT, stacks et jitter réel."
Exemples physiques: queue = file d'attente caisse, priorité = ambulance, watchdog = chien qui aboie si tâche bloquée, jitter = bus jamais exactement à l'heure.
Questions: pourquoi queue bornée? backpressure/drop vs bloquer capteur. Pourquoi INT8? mémoire/bande passante. Deadline miss? dégrader comms, jamais capteur.
