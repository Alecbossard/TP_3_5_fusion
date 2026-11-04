"""Adaptateur Ivy et petit panneau de simulation vocale pour les essais."""

import argparse
import queue
import re
import tkinter as tk
from tkinter import ttk

from compatibilite_ivy import creer_serveur_compatible
from controleur import ControleurFusion


def traiter_message(moteur, message):
    vocal = re.fullmatch(
        r"sra5 (?:Parsed|Text)=(.*?) Confidence='?([0-9]+(?:[.,][0-9]+)?)'?"
        r"(?: NP='?\d+'? Num_A='?\d+'?)?", message)
    geste = re.fullmatch(r"OneDollarIvy Template=(\S+) Confidence=([0-9.,]+)", message)
    point = re.fullmatch(r"Palette Point x=(\d+(?:\.\d+)?) y=(\d+(?:\.\d+)?)", message)
    if vocal:
        moteur.parole(vocal[1].strip("'\""), float(vocal[2].replace(",", ".")))
    elif geste:
        try:
            moteur.geste(geste[1], float(geste[2].replace(",", ".")))
        except ValueError:
            return False
    elif point:
        moteur.pointage(float(point[1]), float(point[2]))
    else:
        return False
    return True


class Application:
    def __init__(self, root, bus):
        self.root = root
        self.file = queue.Queue()
        self.bus = creer_serveur_compatible("MoteurFusion")
        self.bus.bind_msg(lambda agent, texte: self.file.put(texte),
            r"^(sra5 .*|OneDollarIvy Template=.*|Palette Point .*|Palette Pret|Palette Resultat .*)$")
        self.bus.start(bus)
        self.simulateur = creer_serveur_compatible("SimulateurVocal")
        self.simulateur.start(bus)
        self.moteur = ControleurFusion(self.envoyer_objet)
        self.dernier_retour = None
        self.compteur = 0
        self.fermee = False
        root.title("Fusion - simulateur vocal et journal Ivy")
        root.geometry("600x510+840+30")
        ttk.Label(root, text="Parler au microphone ou simuler une phrase ici.\n"
                  "Commande complete : execution apres 3 s sans complement. Valider est facultatif.", padding=10).pack()
        self.phrase = tk.StringVar(value="créer un cercle rouge ici")
        entree = ttk.Entry(root, textvariable=self.phrase, width=65)
        entree.pack(padx=10, pady=5)
        entree.bind("<Return>", lambda e: self.dire(self.phrase.get()))
        ttk.Button(root, text="Envoyer la phrase", command=lambda: self.dire(self.phrase.get())).pack()
        boutons = ttk.Frame(root)
        boutons.pack(pady=10)
        for i, phrase in enumerate(["créer", "déplacer", "cet objet", "ici", "de cette couleur",
                                   "rouge", "vert", "bleu", "valider", "annuler"]):
            ttk.Button(boutons, text=phrase, command=lambda p=phrase: self.dire(p)).grid(
                row=i // 5, column=i % 5, padx=2, pady=2)
        self.statut = tk.StringVar()
        ttk.Label(root, textvariable=self.statut, wraplength=570, padding=10).pack(fill="x")
        self.journal = tk.Text(root, width=78, height=15, state="disabled")
        self.journal.pack(padx=10, pady=5, fill="both", expand=True)
        root.protocol("WM_DELETE_WINDOW", self.fermer)
        self.apres = root.after(50, self.actualiser)

    def envoyer_objet(self, message):
        if self.bus.send_msg(message) == 0:
            raise RuntimeError("Palette absente : la lancer, attendre puis dire valider.")
        self.log("ENVOI " + message)

    def dire(self, phrase):
        if any(c in phrase for c in "'\"\n\r"):
            return
        self.compteur += 1
        message = f"sra5 Parsed='{phrase}' Confidence=1 NP={self.compteur} Num_A=0"
        # Le simulateur est un second agent : le message passe vraiment sur Ivy.
        if self.simulateur.send_msg(message) == 0:
            self.log("Attendre la decouverte Ivy puis renvoyer la phrase.")

    def log(self, texte):
        print(texte, flush=True)
        self.journal.configure(state="normal")
        self.journal.insert("end", texte + "\n")
        self.journal.see("end")
        self.journal.configure(state="disabled")

    def actualiser(self):
        while not self.file.empty():
            message = self.file.get_nowait()
            self.log("RECU " + message)
            if message == "Palette Pret":
                for objet in self.moteur.objets:
                    self.bus.send_msg(self.moteur.message_objet(objet))
            else:
                traiter_message(self.moteur, message)
        self.moteur.verifier_delai()
        self.moteur.essayer_execution_automatique()
        self.statut.set(self.moteur.etat + " | " + self.moteur.retour)
        if self.moteur.retour != self.dernier_retour:
            self.log(self.moteur.etat + " : " + self.moteur.retour)
            self.bus.send_msg("Palette Retour=" + self.moteur.retour)
            self.bus.send_msg("ppilot5 Say=" + self.moteur.retour)
            self.dernier_retour = self.moteur.retour
        self.apres = self.root.after(50, self.actualiser)

    def fermer(self):
        if self.fermee:
            return
        self.fermee = True
        self.root.after_cancel(self.apres)
        self.simulateur.stop()
        self.simulateur.server_close()
        self.bus.stop()
        self.bus.server_close()
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bus", default="127.255.255.255:2010")
    args = parser.parse_args()
    root = tk.Tk()
    Application(root, args.bus)
    root.mainloop()


if __name__ == "__main__":
    main()
