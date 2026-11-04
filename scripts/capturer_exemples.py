"""Rejoue deux exemples automatiques sur la vraie palette et capture sa fenetre.
Ces captures ne constituent pas des essais au microphone ou avec un utilisateur.
Necessite Pillow uniquement pour produire les images du rapport.
"""
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import queue
import subprocess
import sys
import time
from PIL import ImageGrab

from lancer_tp import RACINE, compiler
sys.path.insert(0, str(RACINE / 'src/moteur_fusion'))
from compatibilite_ivy import creer_serveur_compatible
from controleur import ControleurFusion


def fenetre(pid):
    resultat = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def callback(hwnd, param):
        processus = wintypes.DWORD()
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(processus))
        if processus.value == pid and ctypes.windll.user32.IsWindowVisible(hwnd):
            resultat.append(hwnd)
        return True
    ctypes.windll.user32.EnumWindows(callback, 0)
    return resultat[0]


def main():
    messages = queue.Queue()
    bus = creer_serveur_compatible('ExemplesRapport')
    bus.bind_msg(lambda agent, msg: messages.put(msg), r'^(Palette Pret|Palette Resultat .*)$')
    bus.start('127.255.255.255:2047')
    processus = subprocess.Popen(compiler('Palette'), cwd=RACINE / 'outils/Palette',
        env=dict(os.environ, IVYBUS='127.255.255.255:2047'), creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        assert messages.get(timeout=25) == 'Palette Pret'
        moteur = ControleurFusion(bus.send_msg)
        for forme, couleur, x, y in [('cercle','rouge',180,180),('rectangle','vert',400,180),
                                     ('triangle','bleu',180,400),('losange','rouge',400,400)]:
            moteur.parole(f'créer un {forme} {couleur} ici')
            moteur.pointage(x,y)
            time.sleep(moteur.DELAI_AUTOMATIQUE + .1)
            assert moteur.essayer_execution_automatique() is not None
            messages.get(timeout=25)
        dossier = RACINE / 'docs'
        dossier.mkdir(exist_ok=True)
        hwnd = fenetre(processus.pid)
        time.sleep(.2)
        ImageGrab.grab(window=hwnd).save(dossier / 'capture_creation.png')
        moteur.parole('déplacer ce cercle rouge ici')
        moteur.pointage(180,180)
        moteur.pointage(600,300)
        time.sleep(moteur.DELAI_AUTOMATIQUE + .1)
        assert moteur.essayer_execution_automatique() is not None
        messages.get(timeout=5)
        time.sleep(.2)
        ImageGrab.grab(window=hwnd).save(dossier / 'capture_deplacement.png')
        print('Captures des exemples : OK')
    finally:
        processus.terminate()
        processus.wait(timeout=5)
        bus.stop()
        bus.server_close()


if __name__ == '__main__':
    main()
