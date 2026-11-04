"""Compilation et tests du recognizer Java reel, si Processing est installe."""

import importlib.util
from pathlib import Path
import subprocess
import unittest
import os
import tempfile

ROOT = Path(__file__).resolve().parents[1]


class GestesProcessingTests(unittest.TestCase):
    def test_reconnaissance_des_cinq_gestes(self):
        spec = importlib.util.spec_from_file_location("lanceur", ROOT / "scripts/lancer_tp.py")
        lanceur = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lanceur)
        if not lanceur.JAVA.is_file():
            self.skipTest("Processing non installe")
        commande = lanceur.compiler("OneDollarIvy")
        sortie = ROOT / "build/tests-java"
        sortie.mkdir(parents=True, exist_ok=True)
        classes = commande[commande.index("-cp") + 1]
        subprocess.run([str(lanceur.JAVA.with_name("javac.exe")), "-cp", classes,
                        "-d", str(sortie), str(ROOT / "tests/TestGestes.java")], check=True)
        with tempfile.TemporaryDirectory(prefix="test-gestes-") as temporaire:
            resultat = subprocess.run([str(lanceur.JAVA), "-cp", str(sortie) + os.pathsep + classes,
                                       "TestGestes", str(ROOT / "outils/OneDollarIvy/data/templates"), temporaire],
                                      capture_output=True, text=True)
        print(resultat.stdout)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
