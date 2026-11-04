"""Le panneau vocal utilise deux agents Ivy; les callbacks sont traites par Tk."""
from pathlib import Path
import sys
import time
import tkinter as tk
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/moteur_fusion'))
from application import Application


class InterfaceTests(unittest.TestCase):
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
