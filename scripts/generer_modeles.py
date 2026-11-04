"""Modeles geometriques de depart, distincts de l'apprentissage utilisateur.
N'ecrase jamais les fichiers existants : les gestes appris sont conserves.
"""
import math
from pathlib import Path
import struct

DOSSIER = Path(__file__).resolve().parents[1] / "outils/OneDollarIvy/data/templates"
TRACES = {
    "rectangle": [(100,70),(300,70),(300,200),(100,200),(100,70)],
    "losange": [(200,40),(300,130),(200,220),(100,130),(200,40)],
    "deplacer": [(80,130),(300,130),(250,80),(300,130),(250,180)],
    "cercle": [(200+80*math.cos(i*math.tau/128), 130+80*math.sin(i*math.tau/128)) for i in range(129)],
}

def generer():
    for nom, points in TRACES.items():
        fichier = DOSSIER / (nom + ".dat")
        if fichier.exists():
            continue
        longueurs = [0.0]
        for a, b in zip(points, points[1:]):
            longueurs.append(longueurs[-1] + math.dist(a, b))
        echantillon = []
        for k in range(64):
            cible = longueurs[-1] * k / 63
            j = next((j for j in range(1, len(longueurs)) if longueurs[j] >= cible), len(longueurs)-1)
            ratio = (cible-longueurs[j-1]) / (longueurs[j]-longueurs[j-1])
            echantillon.append(tuple(a + (b-a)*ratio for a, b in zip(points[j-1], points[j])))
        fichier.write_bytes(b"".join(struct.pack(">ff", *p) for p in echantillon))

if __name__ == "__main__":
    generer()
