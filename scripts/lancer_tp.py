"""Compile les deux sketches et lance les agents du TP sur Windows."""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import time

RACINE = Path(__file__).resolve().parents[1]
PROCESSING = RACINE / "outils/Processing/app"
JAVA = PROCESSING / "resources/jdk/bin/java.exe"


def compiler(nom):
    sketch = RACINE / "outils" / nom
    empreinte = hashlib.sha256(b"".join(p.read_bytes() for p in sorted(sketch.glob("*.pde")))).hexdigest()[:12]
    sortie = RACINE / "build" / (nom + "-" + empreinte)
    if not (sortie / (nom + ".class")).is_file():
        subprocess.run([str(JAVA), "-Dcompose.application.resources.dir=" + str(PROCESSING / "resources"),
            "-cp", str(PROCESSING / "*"), "processing.mode.java.Commander",
            "--sketch=" + str(sketch), "--output=" + str(sortie), "--build"], check=True, cwd=RACINE)
    classes = os.pathsep.join([str(sortie), str(sketch / "code/*"),
                              str(PROCESSING / "resources/core/library/*")])
    return [str(JAVA), "-cp", classes, nom]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sans-micro", action="store_true")
    parser.add_argument("--sans-synthese", action="store_true")
    parser.add_argument("--compiler", action="store_true", help="Compiler sans lancer")
    args = parser.parse_args()
    if not JAVA.is_file():
        raise SystemExit("Processing manque : voir READme.md.")
    commandes = [compiler("Palette"), compiler("OneDollarIvy")]
    if args.compiler:
        return
    bus = "127.255.255.255:2010"
    env = dict(os.environ, IVYBUS=bus, PYTHONUNBUFFERED="1", PYTHONUTF8="1")
    logs = RACINE / "logs"
    logs.mkdir(exist_ok=True)
    enfants, fichiers = [], []

    def lancer(nom, commande, dossier=RACINE):
        journal = (logs / (nom + ".log")).open("w", encoding="utf-8")
        fichiers.append(journal)
        processus = subprocess.Popen(commande, cwd=dossier, env=env, stdout=journal,
            stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        enfants.append(processus)
        return processus

    try:
        for nom, commande in zip(["palette", "gestes"], commandes):
            lancer(nom, commande, RACINE / "outils" / ("Palette" if nom == "palette" else "OneDollarIvy"))
        moteur = lancer("moteur", [sys.executable, str(RACINE / "src/moteur_fusion/moteur_fusion.py"), "--bus", bus])
        time.sleep(2)
        if not args.sans_synthese:
            exe = RACINE / "outils/ppilot5_3.3/ppilot5.exe"
            lancer("synthese", [str(exe), "-b", bus], exe.parent)
        if not args.sans_micro:
            exe = RACINE / "outils/sra5/sra5.exe"
            lancer("micro", [str(exe), "-b", bus, "-p", "off", "-g", str(RACINE / "grammaire_fusion.grxml")], exe.parent)
        print("TP lance. Fermer le panneau du moteur pour tout arreter. Journaux : logs/", flush=True)
        while moteur.poll() is None:
            if any(p.poll() is not None for p in enfants if p is not moteur):
                raise RuntimeError("Un outil s'est arrete : consulter logs/.")
            time.sleep(.25)
    finally:
        for processus in reversed(enfants):
            if processus.poll() is None:
                processus.terminate()
                try:
                    processus.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    processus.kill()
                    processus.wait()
        for journal in fichiers:
            journal.close()


if __name__ == "__main__":
    main()
