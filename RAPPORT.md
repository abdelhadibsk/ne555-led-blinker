# Rapport : clignotant LED 1 Hz à NE555

Carte 58 × 40 mm, 2 couches, 10 composants traversants, alimentation 5 V sur bornier à vis.
Aperçus dans `apercu/`, schéma dans `kicad/schema.pdf`.

Rien n’a été fabriqué ni mesuré sur une vraie carte : tous les résultats viennent de la simulation et des contrôles logiciels.

## Résultat par critère

| Critère | Résultat | Preuve |
|---|---|---|
| Simulation entre 0,9 et 1,1 Hz | **0,9987 Hz** (tH 0,530 s, tL 0,471 s) | `sim/blink.log`, `sim/resultats.json` |
| ERC | **0 erreur, 0 avertissement** | `verif/erc.rpt` |
| DRC | **0 erreur, 0 avertissement**, 0 connexion manquante, 0 écart schéma/carte | `verif/drc.rpt` |
| Netlist KiCad = netlist simulée | **26 broches sur 26 identiques**, valeurs comprises ; les pastilles de la carte aussi | `verif/comparaison_netlist.txt` |
| Brochages vérifiés | 10 composants, page de datasheet citée pour chacun | `BROCHAGES.md`, `datasheets/` |
| Gerber, perçage, BOM | Exportés puis relus : 26 trous métallisés, 4 non métallisés, contour 58 × 40 mm | `fabrication/` |

Aucun avertissement ne reste à expliquer. KiCad ignore par défaut 4 contrôles ERC et 7 contrôles DRC : je les ai tous activés, et aucune sévérité n'a été abaissée. J'ai aussi injecté des erreurs volontaires (broches permutées, valeur changée, piste coupée, court-circuit) : elles ont toutes été détectées.

Dans la comparaison des netlists, la source 5 V de la simulation (`VJ1`) tient la place du bornier J1 : + sur la broche 1, − sur la broche 2.

## Choix

- **Tout en composants traversants**, pastilles de 1,5 mm ou plus, freins thermiques sur la masse : c'est le plus simple à souder à la main. Les valeurs sont imprimées sous les composants.
- **R1 = 82 kΩ, R2 = 680 kΩ, C1 = 1 µF** : f = 1,44 / ((R1 + 2·R2)·C1) = 1,00 Hz (datasheet TI p. 12). C1 est un film à 5 % plutôt qu'un électrolytique à 20 %, qui aurait pu sortir de la plage à lui seul.
- **LED entre VCC et OUT**, allumée quand OUT est bas. À 5 V, TI garantit la tension de sortie basse à 5 et 8 mA (p. 6), donc le courant est bien défini : 6,6 mA simulés pour 30 mA max.
- **C3 = 100 nF contre le NE555 et C4 = 100 µF à l'entrée** absorbent les appels de courant de la sortie. C2 = 100 nF filtre la broche CONT.
- **Masse** : plan continu au dos. Pistes de 1 mm pour l'alimentation, 0,5 mm ailleurs, isolement de 0,3 mm.

## Ce qui a échoué puis a été corrigé

1. **C1 = 2,2 µF WIMA, premier choix** : simulation et DRC étaient bons, mais la pièce est signalée obsolète et sans stock. J'ai redimensionné avec 1 µF et tout revérifié.
2. **DRC, 5 avertissements au premier passage** : sérigraphie de J1 au bord de la carte (bornier décalé de 0,8 mm) et attribut « exclu de la simulation » mal réglé sur les 4 trous de fixation.
3. **Valeur de U1** : « NE555P » au schéma, « NE555 » en simulation. J'ai corrigé le schéma ; NE555P reste la référence à commander.
4. **C4 en 10 µF, Ø5 mm** : absent du catalogue Nichicon actuel, remplacé par un 100 µF, Ø8 mm.

Aucun critère n'a été modifié.

## Ce dont je ne suis pas sûr

**La fréquence réelle.** C'est le point principal. Le modèle LTspice du 555 est idéalisé.

| Cas simulé | Fréquence |
|---|---|
| C1 ±5 % et R ±1 % | 0,94 à 1,06 Hz |
| Idem, plus courants d'entrée maximaux du NE555 | 0,92 Hz |
| Seuils internes du NE555 aux limites de la datasheet (CONT de 2,6 à 4,0 V, p. 6) | **0,76 à 1,25 Hz** |

Une puce typique devrait rester proche de 1 Hz, mais TI ne le garantit pas. La figure 5-6 (p. 8) suggère aussi une durée environ 3 % plus courte à 5 V qu'à 10 V. Si la fréquence mesurée ne convient pas, changez R2 : la période lui est presque proportionnelle.

**Autres points :**

- **Pas de protection contre l'inversion d'alimentation** : inverser + et − peut détruire U1 et C4. Une diode série aurait pu faire passer U1 sous ses 4,5 V minimum.
- **LED éteinte** : la sortie réelle plafonne vers 3,7 V, il reste donc quelques µA dans la LED (moins de 10 µA calculés). Une très faible lueur dans le noir est possible.
- **Disponibilité** : relevée par recherche web le 31/12/2026, pas en direct. Je n'ai pas trouvé d'annonce pour la référence exacte de R2 (MBB02070C6803FCT00). Toute résistance 680 kΩ 1 % de taille 0207 convient.
- **Bornier J1** : la datasheet est une copie de 2016 hébergée par Farnell, le site Phoenix Contact ne répondait pas.
- **KiCad 11.0.0-rc1** est une version candidate, et une version plus ancienne n'ouvrira pas ces fichiers. Regardez l'aperçu Gerber du fabricant avant de payer.
- **Règles de fabrication** : valeurs courantes (perçage min. de la carte 0,75 mm), non comparées aux règles d'un fabricant précis.
- **Modèle de la LED** : ajusté à la main sur la courbe de la page 3 ; il influe sur le courant, pas sur la fréquence.

## Commander et monter

1. Envoyer `fabrication/blink_v1.0_gerber.zip` : 2 couches, 58 × 40 mm, FR4 1,6 mm, cuivre 35 µm, finition au choix.
2. Commander les pièces de `fabrication/BOM.csv`.
3. Souder du plus bas au plus haut : résistances, U1, C2 et C3, LED, C1, C4, J1.
4. Trois sens à respecter : encoche de U1 vers C3 ; patte courte de la LED (cathode) dans la pastille carrée ; patte longue de C4 côté « + ».
5. Avant de brancher, vérifier à l'ohmmètre qu'il n'y a pas de court-circuit entre +5V et GND.

## Refaire les vérifications

Dans Git Bash : `bash scripts/tout.sh` (simulation, ERC, DRC, netlists), puis `bash scripts/export_fab.sh`.
Attention : `tout.sh` régénère le schéma et la carte depuis les scripts et écrase donc toute retouche faite à la main dans KiCad.
