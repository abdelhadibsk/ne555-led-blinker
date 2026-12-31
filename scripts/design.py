"""Donnees communes au schema et a la carte (source unique des composants)."""
import uuid
NS = uuid.UUID("6f1d1c52-0555-4a11-9d0c-000000000555")
def uid(*k): return str(uuid.uuid5(NS, "/".join(map(str, k))))
SHEET = uid("sheet"); PROJECT = "blink"
SYM = r"C:\Program Files\KiCad\11.0\share\kicad\symbols"
FP = r"C:\Program Files\KiCad\11.0\share\kicad\footprints"
_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
_C = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
_RD = "https://www.vishay.com/docs/28766/mbxsma.pdf"; _CD = "https://www.vishay.com/docs/45171/kseries.pdf"
# ref: (symbole, valeur, empreinte, datasheet, description, fabricant, reference fabricant)
PARTS = {
 "U1": ("Timer:NE555P", "NE555", "Package_DIP:DIP-8_W7.62mm", "https://www.ti.com/lit/ds/symlink/ne555.pdf",
        "Timer 555 bipolaire, PDIP-8", "Texas Instruments", "NE555P"),
 "R1": ("Device:R", "56k", _R, _RD, "Resistance couche metal 1 %, 0207", "Vishay Beyschlag", "MBB02070C5602FCT00"),
 "R2": ("Device:R", "300k", _R, _RD, "Resistance couche metal 1 %, 0207", "Vishay Beyschlag", "MBB02070C3003FCT00"),
 "R3": ("Device:R", "470", _R, _RD, "Resistance couche metal 1 %, 0207", "Vishay Beyschlag", "MBB02070C4700FCT00"),
 "C1": ("Device:C", "2.2uF", "Capacitor_THT:C_Rect_L7.2mm_W7.2mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
        "https://www.wima.de/wp-content/uploads/media/e_WIMA_MKS_2.pdf", "Film PET 63 V 5 %, pas 5 mm (temporisation)", "WIMA", "MKS2C042201K00JSSD"),
 "C2": ("Device:C", "10nF", _C, _CD, "Ceramique X7R 50 V 10 %, pas 5 mm", "Vishay BCcomponents", "K103K15X7RF53H5"),
 "C3": ("Device:C", "100nF", _C, _CD, "Ceramique X7R 50 V 10 %, pas 5 mm", "Vishay BCcomponents", "K104K15X7RF53H5"),
 "C4": ("Device:C_Polarized", "100uF", "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",
        "https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uvr.pdf", "Electrolytique 50 V 20 %, 8 x 11,5 mm, pas 3,5 mm", "Nichicon", "UVR1H101MPD"),
 "D1": ("Device:LED", "WP7113ID", "LED_THT:LED_D5.0mm", "https://www.kingbrightusa.com/images/catalog/SPEC/WP7113ID.pdf",
        "LED rouge diffusante 5 mm", "Kingbright", "WP7113ID"),
 "J1": ("Connector:Screw_Terminal_01x02", "5V DC", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
        "https://www.farnell.com/datasheets/2138244.pdf", "Bornier a vis 2 poles, pas 5,08 mm (1 = +5 V, 2 = GND)", "Phoenix Contact", "1715721"),
 **{f"H{i}": ("Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", "", "Trou de fixation M3", "", "") for i in range(1, 5)},
}
