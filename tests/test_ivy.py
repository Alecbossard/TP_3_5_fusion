"""Vrai bus Ivy local avec une palette Processing lancee sur un bus de test."""
import importlib.util
import os
from pathlib import Path
import queue
import subprocess
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/moteur_fusion'))
from compatibilite_ivy import creer_serveur_compatible
from controleur import ControleurFusion
from application import traiter_message


class IvyTests(unittest.TestCase):
    def test_synthese_ppilot5(self):
        exe = ROOT / 'outils/ppilot5_3.3/ppilot5.exe'
        if not exe.is_file():
            self.skipTest('ppilot5 absent')
        messages = queue.Queue()
        bus = creer_serveur_compatible('TestSynthese')
        bus.bind_msg(lambda agent, msg: messages.put(msg), r'^(ppilot5 .*)$')
        bus.start('127.255.255.255:2048')
        synthese = subprocess.Popen([str(exe), '-b', '127.255.255.255:2048'], cwd=exe.parent,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            limite = time.monotonic() + 5
            while bus.send_msg('ppilot5 Say=Test du TP termine.') == 0:
                if time.monotonic() > limite:
                    self.fail('ppilot5 non decouvert sur Ivy')
                time.sleep(.05)
            limite = time.monotonic() + 10
            while True:
                message = messages.get(timeout=max(.01, limite-time.monotonic()))
                if message == 'ppilot5 Answer=Finished':
                    break
                if time.monotonic() > limite:
                    self.fail('Confirmation de synthese absente')
        finally:
            synthese.terminate()
            synthese.wait(timeout=5)
            bus.stop()
            bus.server_close()

    def test_palette_processing_creation_et_deplacement(self):
        spec = importlib.util.spec_from_file_location('lanceur', ROOT / 'scripts/lancer_tp.py')
        lanceur = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lanceur)
        if not lanceur.JAVA.is_file():
            self.skipTest('Processing non installe')
        messages = queue.Queue()
        bus = creer_serveur_compatible('TestFusion')
        bus.bind_msg(lambda agent, msg: messages.put(msg), r'^(Palette Resultat .*|Palette Pret)$')
        bus.start('127.255.255.255:2045')
        journal = (ROOT / 'build/test-palette.log').open('w')
        palette = subprocess.Popen(lanceur.compiler('Palette'), cwd=ROOT / 'outils/Palette',
            env=dict(os.environ, IVYBUS='127.255.255.255:2045'),
            stdout=journal, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            self.assertEqual(messages.get(timeout=25), 'Palette Pret')
            def envoyer(message):
                limite = time.monotonic() + 5
                while bus.send_msg(message) == 0:
                    if time.monotonic() > limite:
                        raise RuntimeError('Abonnement de la palette non recu')
                    time.sleep(.05)
            moteur = ControleurFusion(envoyer)
            traiter_message(moteur, "sra5 Parsed='créer un cercle rouge ici' Confidence=1 NP=1 Num_A=0")
            traiter_message(moteur, 'Palette Point x=180 y=180')
            self.assertIsNotNone(moteur.valider(), moteur.retour)
            resultat = messages.get(timeout=25)
            self.assertEqual(resultat, 'Palette Resultat id=1 forme=CERCLE couleur=ROUGE x=180 y=180')
            moteur.parole('déplacer cet objet ici')
            moteur.pointage(180, 180)
            moteur.pointage(500, 300)
            moteur.valider()
            self.assertEqual(messages.get(timeout=5), 'Palette Resultat id=1 forme=CERCLE couleur=ROUGE x=500 y=300')
        finally:
            palette.terminate()
            palette.wait(timeout=5)
            journal.close()
            bus.stop()
            bus.server_close()
