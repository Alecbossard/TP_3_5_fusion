"""Le panneau vocal utilise deux agents Ivy; les callbacks sont traites par Tk."""
from pathlib import Path
import sys
import time
import tkinter as tk
import unittest
import importlib.util
import os
import queue
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/moteur_fusion'))
from application import Application
from compatibilite_ivy import creer_serveur_compatible


class InterfaceTests(unittest.TestCase):
    def test_creation_automatique_vers_palette_sans_mot_de_validation(self):
        racine = Path(__file__).resolve().parents[1]
        spec = importlib.util.spec_from_file_location('lanceur', racine / 'scripts/lancer_tp.py')
        lanceur = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lanceur)
        if not lanceur.JAVA.is_file():
            self.skipTest('Processing non installe')
        reponses = queue.Queue()
        observateur = creer_serveur_compatible('TestAuto')
        observateur.bind_msg(lambda agent, msg: reponses.put(msg), r'^(Palette Resultat .*)$')
        observateur.start('127.255.255.255:2050')
        root = tk.Tk()
        root.withdraw()
        app = Application(root, '127.255.255.255:2050')
        palette = subprocess.Popen(lanceur.compiler('Palette'), cwd=racine / 'outils/Palette',
            env=dict(os.environ, IVYBUS='127.255.255.255:2050'), creationflags=subprocess.CREATE_NO_WINDOW,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            limite = time.monotonic() + 5
            while app.moteur.contexte.action is None:
                app.dire('creer un cercle rouge ici')
                jusqua = time.monotonic() + .1
                while time.monotonic() < jusqua:
                    root.update()
                    time.sleep(.01)
                if time.monotonic() > limite:
                    self.fail('Decouverte Ivy incomplete')
            app.simulateur.send_msg('Palette Point x=180 y=180')
            limite = time.monotonic() + 25
            while reponses.empty() and time.monotonic() < limite:
                root.update()
                time.sleep(.01)
            self.assertEqual(reponses.get_nowait(), 'Palette Resultat id=1 forme=CERCLE couleur=ROUGE x=180 y=180')
            self.assertEqual(len(app.moteur.objets), 1)
            self.assertEqual(app.moteur.etat, 'REPOS')
        finally:
            palette.terminate()
            palette.wait(timeout=5)
            app.fermer()
            observateur.stop()
            observateur.server_close()

    def test_boutons_simulateur_sur_le_bus_reel(self):
        root = tk.Tk()
        root.withdraw()
        app = Application(root, '127.255.255.255:2049')
        try:
            limite = time.monotonic() + 5
            while app.moteur.contexte.action is None:
                app.dire('creer')
                jusqua = time.monotonic() + .1
                while time.monotonic() < jusqua:
                    root.update()
                    time.sleep(.01)
                if time.monotonic() > limite:
                    self.fail('Message du simulateur non recu')
            self.assertEqual(app.moteur.contexte.action, 'creer')
            app.dire('annuler')
            jusqua = time.monotonic() + 1
            while app.moteur.contexte.action is not None and time.monotonic() < jusqua:
                root.update()
                time.sleep(.01)
            self.assertEqual(app.moteur.etat, 'REPOS')
        finally:
            app.fermer()
