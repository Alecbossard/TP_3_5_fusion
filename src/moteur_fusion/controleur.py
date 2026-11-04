"""Automate de fusion. Aucun accès au réseau ou à l'interface dans cette classe."""

import re
import time
import unicodedata
from dataclasses import dataclass

from contexte import ContexteFusion

FORMES = {"cercle", "rectangle", "triangle", "losange"}
COULEURS = {"rouge", "vert", "bleu"}


def normaliser(texte):
    texte = unicodedata.normalize("NFKD", texte.lower())
    return " ".join("".join(c for c in texte if not unicodedata.combining(c)).split())


@dataclass
class Objet:
    id: int
    forme: str
    couleur: str
    x: float
    y: float

    def contient(self, point):
        dx, dy = abs(point[0] - self.x), point[1] - self.y
        if self.forme == "rectangle":
            return dx <= 45 and abs(dy) <= 30
        if self.forme == "cercle":
            return dx * dx + dy * dy <= 40**2
        if self.forme == "losange":
            return dx / 40 + abs(dy) / 60 <= 1
        return -40 <= dy <= 35 and dx <= (dy + 40) * 40 / 75


class ControleurFusion:
    DELAI_COMMANDE = 30.0
    DELAI_POINTAGE = 3.0
    DELAI_AUTOMATIQUE = 3.0
    SEUIL_GESTE = 0.65
    SEUIL_PAROLE = 0.45
    SEUIL_CONTROLE = 0.20  # Mots courts SAPI : valider a ete observe a 0,214.

    def __init__(self, emettre=lambda message: None, horloge=time.monotonic):
        self.emettre = emettre
        self.horloge = horloge
        self.contexte = ContexteFusion()
        self.objets = []
        self.prochain_id = 1
        self.etat = "REPOS"
        self.retour = "Pret : combiner les modalites. Execution automatique apres 3 s."

    def informer(self, texte, etat=None):
        self.retour = texte
        if etat:
            self.etat = etat

    def reinitialiser(self, texte="Commande annulee."):
        self.contexte.reinitialiser()
        self.informer(texte, "REPOS")

    def verifier_delai(self):
        c, maintenant = self.contexte, self.horloge()
        if c.dernier_evenement is not None and maintenant - c.dernier_evenement > self.DELAI_COMMANDE:
            self.reinitialiser("Delai depasse : commande annulee.")
        c.clics[:] = [(p, t) for p, t in c.clics if maintenant - t <= self.DELAI_POINTAGE]

    def commencer_evenement(self):
        self.contexte.dernier_evenement = self.horloge()
        self.etat = "COLLECTE"

    def reference(self, role):
        c = self.contexte
        if getattr(c, role) is None and not any(r == role for r, t in c.references):
            c.references.append((role, self.horloge()))

    def resoudre(self):
        c = self.contexte
        for role, date in list(c.references):
            candidats = [(abs(t - date), i, p) for i, (p, t) in enumerate(c.clics)
                         if abs(t - date) <= self.DELAI_POINTAGE]
            if candidats:
                _, i, point = min(candidats)
                c.affecter(role, point, "pointage")
                c.clics.pop(i)
                c.references.remove((role, date))
        if c.point_couleur is not None and c.couleur is None:
            couleurs = {o.couleur for o in self.objets if o.contient(c.point_couleur)}
            if not couleurs:
                raise ValueError("Aucun objet au point de couleur. Dire annuler.")
            if len(couleurs) == 1:
                c.affecter("couleur", couleurs.pop(), "pointage")
            else:
                self.informer("Plusieurs couleurs : preciser rouge, vert ou bleu.", "AMBIGUITE")

    def parole(self, phrase, confiance=1.0):
        self.verifier_delai()
        texte = normaliser(phrase)
        texte = {"cetobjet": "cet objet", "cettecouleur": "de cette couleur",
                 "validez": "valider", "valide": "valider", "confirmer": "valider",
                 "confirmer la commande": "valider", "valider la commande": "valider"}.get(texte, texte)
        seuil = self.SEUIL_CONTROLE if texte in {"valider", "annuler"} else self.SEUIL_PAROLE
        if not seuil <= confiance <= 1:
            self.informer(f"Parole ignoree : confiance {confiance:.2f}, seuil {seuil:.2f}.")
            return
        if texte == "annuler":
            self.reinitialiser()
            return
        if texte == "valider":
            return self.valider()
        mots = re.findall(r"[a-z]+", texte)
        vocabulaire = FORMES | COULEURS | {"creer", "cree", "dessiner", "deplacer", "deplace",
            "cet", "cette", "ce", "objet", "forme", "couleur", "de", "un", "une", "le", "la", "en", "ici"}
        if not mots or any(m not in vocabulaire for m in mots):
            self.informer("Expression inconnue : consulter le mode d'emploi.")
            return
        if self.etat == "ERREUR":
            self.informer("Commande en conflit : dire annuler.")
            return
        self.commencer_evenement()
        c = self.contexte
        try:
            for mot in mots:
                if mot in {"creer", "cree", "dessiner", "deplacer", "deplace"}:
                    c.affecter("action", "deplacer" if mot in {"deplacer", "deplace"} else "creer", "parole")
                elif mot in FORMES:
                    c.affecter("forme", mot, "parole")
                elif mot in COULEURS:
                    c.affecter("couleur", mot, "parole")
            # Respecter l'ordre vocal des references : couleur/ici ou ici/couleur.
            for m in re.finditer(r"\b(?:de cette couleur|cette couleur|cet objet|cette forme|ce (?=rectangle\b|cercle\b|triangle\b|losange\b)|ici)\b", texte):
                terme = m.group()
                self.reference("point_couleur" if "couleur" in terme else "destination" if terme == "ici" else "source")
            self.resoudre()
            if self.etat != "AMBIGUITE":
                self.informer("Parole recue : completer. Execution apres 3 s si la commande est prete.")
        except ValueError as erreur:
            self.informer(str(erreur), "ERREUR")

    def geste(self, nom, confiance=1.0):
        self.verifier_delai()
        nom = normaliser(nom)
        nom = {"circle": "cercle", "diamond": "losange", "move": "deplacer"}.get(nom, nom)
        if nom not in FORMES | {"deplacer"} or not self.SEUIL_GESTE <= confiance <= 1:
            self.informer("Geste inconnu ou confiance insuffisante.")
            return
        if self.etat == "ERREUR":
            return
        self.commencer_evenement()
        try:
            self.contexte.affecter("action" if nom == "deplacer" else "forme", nom, "geste")
            self.resoudre()
            if self.etat != "AMBIGUITE":
                self.informer("Geste recu : " + nom)
        except ValueError as erreur:
            self.informer(str(erreur), "ERREUR")

    def pointage(self, x, y):
        self.verifier_delai()
        if not (0 <= x < 800 and 0 <= y < 600):
            self.informer("Point hors de la palette.")
            return
        if self.etat == "ERREUR":
            return
        self.commencer_evenement()
        self.contexte.clics.append(((x, y), self.horloge()))
        try:
            self.resoudre()
            if self.etat != "AMBIGUITE":
                self.informer("Pointage recu.")
        except ValueError as erreur:
            self.informer(str(erreur), "ERREUR")

    def essayer_execution_automatique(self):
        """La cloture vocale est facultative : attendre les derniers complements."""
        self.verifier_delai()
        c = self.contexte
        if self.etat != "COLLECTE" or c.dernier_evenement is None:
            return
        if self.horloge() - c.dernier_evenement < self.DELAI_AUTOMATIQUE:
            return
        if c.references or len(c.modalites()) < 2:
            return
        if c.point_couleur is not None and c.couleur is None:
            return
        if c.action == "creer" and c.forme is not None:
            return self.valider()
        if c.action == "deplacer" and c.source is not None and c.destination is not None:
            return self.valider()

    def valider(self):
        self.verifier_delai()
        c = self.contexte
        if self.etat == "ERREUR":
            self.informer("Commande en conflit : dire annuler.")
            return
        manquants = []
        if not c.action:
            manquants.append("action")
        if c.action == "creer" and not c.forme:
            manquants.append("forme")
        if c.action == "deplacer":
            if c.source is None:
                manquants.append("source : cet objet + clic")
            if c.destination is None:
                manquants.append("destination : ici + clic")
        if c.references:
            manquants.append("clic associe a " + ", ".join(r for r, t in c.references))
        if c.point_couleur is not None and c.couleur is None:
            manquants.append("couleur a preciser")
        if len(c.modalites()) < 2:
            manquants.append("deux modalites complementaires")
        if manquants:
            self.informer("Il manque : " + "; ".join(manquants), "ATTENTE")
            return
        if c.action == "creer":
            objet = Objet(self.prochain_id, c.forme, c.couleur or "bleu", *(c.destination or (400, 300)))
        else:
            candidats = [o for o in self.objets if o.contient(c.source)
                         and (c.forme is None or o.forme == c.forme)
                         and (c.couleur is None or o.couleur == c.couleur)]
            if len(candidats) != 1:
                self.informer("Aucun objet correspondant." if not candidats else
                    "Plusieurs objets : preciser forme/couleur ou annuler et repointer.", "AMBIGUITE")
                return
            ancien = candidats[0]
            objet = Objet(ancien.id, ancien.forme, ancien.couleur, *c.destination)
        self.etat = "EXECUTION"
        try:
            self.emettre(self.message_objet(objet))
        except RuntimeError as erreur:
            self.informer(str(erreur), "ATTENTE")
            return
        if c.action == "creer":
            self.objets.append(objet)
            self.prochain_id += 1
        else:
            ancien.x, ancien.y = objet.x, objet.y
        self.reinitialiser(f"Objet {objet.id} {objet.forme} {objet.couleur} : {c.action} effectue.")
        return objet

    @staticmethod
    def message_objet(objet):
        return (f"Palette Afficher id={objet.id} forme={objet.forme.upper()} "
                f"couleur={objet.couleur.upper()} x={objet.x:g} y={objet.y:g}")
