# Vérification des brochages

Pages = numéro de page du PDF rangé dans `datasheets/`. Le NE555 est contrôlé par
`python scripts/check_pinout.py` (texte de la datasheet ↔ symbole KiCad ↔ symbole LTspice) ;
les autres composants ont été vérifiés en regardant les dessins cotés.

## U1 : NE555P (TI SLFS022K, `NE555_TI.pdf`), page 3, table 4-1, boîtier P (PDIP)

| Broche | Datasheet p. 3 | Symbole KiCad | Symbole LTspice | Net sur la carte |
|---|---|---|---|---|
| 1 | GND | GND | GND | GND |
| 2 | TRIG | TRIG | TRIG | TIMING |
| 3 | OUT | OUT | OUT | OUT |
| 4 | RESET | RST | RST | VCC (reset inutilisé relié à VCC : p. 13, § 6.4) |
| 5 | CONT | CONT | CV | CTRL (condensateur vers GND : p. 12, fig. 6-5, note A) |
| 6 | THRES | THRES | THRS | TIMING |
| 7 | DISCH | DISCH | DIS | DISCH |
| 8 | VCC | VCC | Vcc | VCC |

Montage astable : page 12, figure 6-5, mêmes numéros de broches pour le boîtier P.

## Autres composants

| Réf. | Pièce | Ce que dit la datasheet | Empreinte KiCad |
|---|---|---|---|
| D1 | Kingbright WP7113ID | **p. 1**, dessin coté : cathode = patte courte, côté méplat ; pas 2,54 mm ; trou conseillé Ø0,9 | LED_D5.0mm : pastille 1 = K (carrée, côté méplat), pastille 2 = A, trous Ø0,9 |
| C4 | Nichicon UVR1H101MPD | **p. 1**, « Radial Lead Type » : + = patte longue ; Ø8 → pas 3,5 mm. **p. 3** : 100 µF 50 V, 8 × 11,5 | CP_Radial_D8.0mm_P3.50mm : pastille 1 = + |
| C1 | KEMET R82DC4100DQ60J | **p. 9** : 1,0 µF 63 V, T × H × L = 5,0 × 10,0 × 7,2, pas 5 mm. **p. 2** : fils Ø0,5. **p. 1** : codage de la référence, J = 5 % ; film PET, aucune polarité indiquée | C_Rect_L7.2mm_W5.0mm_P5.00mm |
| C2, C3 | Vishay K104K15X7RF53H5 | **p. 2** : taille 15, style H5, pas 5 mm, fils Ø0,5. **p. 4** : référence 100 nF 50 V ; céramique, non polarisé | C_Disc_D5.0mm_W2.5mm_P5.00mm |
| R1, R2, R3 | Vishay MBB0207 1 % | **p. 13** : corps max. 6,5 × 2,5, fils Ø0,6, entraxe min. 10,0 mm. **p. 4** : codage de la référence ; non polarisé | R_Axial_DIN0207 P10.16mm |
| J1 | Phoenix MKDS 1,5/2-5,08 (1715721) | **p. 5** : pas 5,08, trou Ø1,3, broche à 4,6 mm de la face avant. Pas de polarité propre : c'est la sérigraphie de la carte qui fixe 1 = +5 V et 2 = GND | TerminalBlock_Phoenix_MKDS-1,5-2-5.08 |
