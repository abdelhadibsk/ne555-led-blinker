# Clignotant LED 1 Hz à NE555

Carte électronique qui fait clignoter une LED environ une fois par seconde, alimentée en 5 V.
58 × 40 mm, 2 couches, composants traversants uniquement : elle se soude à la main.

Schéma et carte sous **KiCad 11**, simulation sous **LTspice**.

![Vue 3D de la carte](captures/carte_3d_perspective.png)

> La carte n'a pas encore été fabriquée ni testée physiquement. Tous les résultats ci-dessous viennent de la simulation et des contrôles logiciels.

## Fonctionnement

![Schéma électrique](captures/schema_kicad.png)

Le NE555 est monté en oscillateur astable. C1 se charge à travers R1 + R2, puis se décharge à travers R2, entre 1/3 et 2/3 de la tension d'alimentation :

`f = 1,44 / ((R1 + 2 × R2) × C1) = 1,44 / ((82 k + 2 × 680 k) × 1 µF) ≈ 1,00 Hz`

La LED est reliée entre le +5 V et la sortie : elle est allumée quand la sortie est à l'état **bas**.

## Résultats

| Contrôle | Objectif | Résultat |
|---|---|---|
| Fréquence simulée | 0,9 à 1,1 Hz | **0,9987 Hz** |
| LED éteinte / allumée | – | 0,530 s / 0,471 s |
| Courant dans la LED | – | 6,64 mA |
| ERC (schéma) | 0 erreur | 0 erreur, 0 avertissement |
| DRC (carte) | 0 erreur | 0 erreur, 0 avertissement |
| Netlist KiCad / LTspice / carte | identiques | 26 broches, 0 écart |

Avec C1 à ± 5 % et R1, R2 à ± 1 %, la simulation donne de 0,942 à 1,062 Hz.
La dispersion interne du NE555 peut élargir cette plage : 0,762 à 1,246 Hz aux limites de la datasheet.

### Simulation

![Courbes LTspice](captures/ltspice_courbes.png)

En vert, la sortie du NE555 ; en bleu, la tension aux bornes de C1.

![Schéma LTspice](captures/ltspice_schema.png)

## La carte

Pistes du dessus en rouge, plan de masse du dessous en bleu.

![Routage dans KiCad](captures/kicad_routage.png)

| Vue 3D dans KiCad | Dessous (côté soudures) |
|---|---|
| ![Vue 3D](captures/kicad_vue_3d.png) | ![Dessous](captures/carte_3d_dessous.png) |

## Composants

| Repère | Valeur | Référence |
|---|---|---|
| U1 | NE555 | NE555P (TI) |
| R1 | 82 kΩ | MBB02070C8202FCT00 (Vishay) |
| R2 | 680 kΩ | MBB02070C6803FCT00 (Vishay) |
| R3 | 470 Ω | MBB02070C4700FCT00 (Vishay) |
| C1 | 1 µF film | R82DC4100DQ60J (KEMET) |
| C2, C3 | 100 nF | K104K15X7RF53H5 (Vishay) |
| C4 | 100 µF | UVR1H101MPD (Nichicon) |
| D1 | LED rouge 5 mm | WP7113ID (Kingbright) |
| J1 | Bornier à vis 2 points | 1715721 (Phoenix Contact) |

## Fabriquer et monter

1. Envoyer [`fabrication/blink_v1.0_gerber.zip`](fabrication/blink_v1.0_gerber.zip) au fabricant de PCB, après avoir comparé ses règles à celles de la carte.
2. Commander les composants de [`fabrication/BOM.csv`](fabrication/BOM.csv), en vérifiant les stocks.
3. Souder du plus bas au plus haut : résistances, U1, C2 et C3, LED, C1, C4, bornier.
4. Respecter le sens de U1 (encoche), D1 (méplat) et C4 (bande = moins).
5. Alimenter en 5 V. **Il n'y a pas de protection contre l'inversion : respecter + et −.**

## Contenu du dépôt

| Dossier ou fichier | Contenu |
|---|---|
| `kicad/` | Schéma et carte |
| `sim/` | Simulation LTspice |
| `fabrication/` | Gerber, perçage, BOM |
| `verif/` | Rapports ERC, DRC et comparaison des netlists |
| `captures/`, `apercu/` | Images |
| `scripts/` | Génération et contrôles automatiques |
| `datasheets/` | Documents des fabricants, qui en gardent les droits |
| [`BROCHAGES.md`](BROCHAGES.md) | Brochages vérifiés, avec la page de datasheet |
| [`RAPPORT.md`](RAPPORT.md) | Rapport détaillé : choix, mesures, incertitudes |
