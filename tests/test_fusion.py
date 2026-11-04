"""Scenarios du cahier des charges, sans microphone ni interface."""

import itertools
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/moteur_fusion"))
from controleur import ControleurFusion, Objet, FORMES, COULEURS
from application import traiter_message


class FusionTests(unittest.TestCase):
    def setUp(self):
        self.temps = 0
        self.messages = []
        self.m = ControleurFusion(self.messages.append, lambda: self.temps)

    def test_creations_toutes_formes_couleurs_et_ordres(self):
        for forme, couleur, ordre in itertools.product(FORMES, COULEURS, [0, 1]):
            with self.subTest(forme=forme, couleur=couleur, ordre=ordre):
                self.m.parole("créer un " + forme + (f" {couleur} ici" if ordre == 0 else f" ici {couleur}"))
                self.m.pointage(200, 200)
                objet = self.m.valider()
                self.assertEqual((objet.forme, objet.couleur, objet.x, objet.y), (forme, couleur, 200, 200))

    def test_24_permutations_voix_geste_couleur_position(self):
        for ordre in itertools.permutations("agcp"):
            for evenement in ordre:
                if evenement == "a": self.m.parole("créer")
                if evenement == "g": self.m.geste("rectangle")
                if evenement == "c": self.m.parole("rouge")
                if evenement == "p":
                    self.m.parole("ici")
                    self.m.pointage(150, 200)
            self.assertEqual(self.m.valider().forme, "rectangle", ordre)

    def test_attributs_optionnels_et_validation_immediate(self):
        self.m.geste("cercle")
        self.m.parole("créer")
        self.assertEqual(self.m.objets, [])
        objet = self.m.valider()
        self.assertEqual((objet.couleur, objet.x, objet.y), ("bleu", 400, 300))
        self.assertEqual(self.m.etat, "REPOS")

    def test_execution_automatique_sans_valider(self):
        self.m.parole('créer un cercle rouge ici', .85)
        self.m.pointage(200, 180)
        self.temps = 2.99
        self.assertIsNone(self.m.essayer_execution_automatique())
        self.temps = 3
        self.assertEqual(self.m.essayer_execution_automatique().couleur, 'rouge')
        self.temps = 6
        self.assertIsNone(self.m.essayer_execution_automatique())
        self.assertEqual(len(self.m.objets), 1)

    def test_auto_attend_les_complements_optionnels(self):
        self.m.parole('créer')
        self.m.geste('triangle')
        self.temps = 2
        self.m.parole('rouge')
        self.temps = 4
        self.assertIsNone(self.m.essayer_execution_automatique())
        self.m.parole('ici')
        self.m.pointage(300, 200)
        self.temps = 7
        objet = self.m.essayer_execution_automatique()
        self.assertEqual((objet.couleur, objet.x, objet.y), ('rouge', 300, 200))

    def test_auto_refuse_monomodal_incomplet_et_annule(self):
        self.m.parole('créer un cercle rouge')
        self.temps = 3
        self.assertIsNone(self.m.essayer_execution_automatique())
        self.m.parole('ici')
        self.temps = 6
        self.assertIsNone(self.m.essayer_execution_automatique())
        self.m.parole('annuler')
        self.temps = 9
        self.assertIsNone(self.m.essayer_execution_automatique())
        self.assertEqual(self.m.objets, [])

    def test_deplacement_automatique(self):
        objet = Objet(1, 'cercle', 'rouge', 100, 100)
        self.m.objets = [objet]
        self.m.parole('déplacer cet objet ici')
        self.m.pointage(100, 100)
        self.m.pointage(400, 300)
        self.temps = 3
        self.assertEqual(self.m.essayer_execution_automatique().id, 1)
        self.assertEqual((objet.x, objet.y), (400, 300))

    def test_aucune_commande_monomodale_ni_geste_redondant(self):
        for avant in [False, True]:
            self.m.reinitialiser()
            if avant: self.m.geste("rectangle")
            self.m.parole("créer un rectangle rouge")
            if not avant: self.m.geste("rectangle")
            self.assertIsNone(self.m.valider())
        self.m.parole("cet objet")
        self.m.pointage(300, 300)  # Source inutile pour une creation.
        self.assertIsNone(self.m.valider())

    def test_prelevement_couleur_deux_ordres(self):
        self.m.objets.append(Objet(99, "cercle", "vert", 100, 100))
        for inverse in [False, True]:
            self.m.parole("créer un triangle " + ("ici de cette couleur" if inverse else "de cette couleur ici"))
            self.m.pointage(*( (300, 300) if inverse else (100, 100)))
            self.assertIsNone(self.m.valider())  # Deux references : deux clics.
            self.m.pointage(*( (100, 100) if inverse else (300, 300)))
            objet = self.m.valider()
            self.assertEqual((objet.couleur, objet.x, objet.y), ("vert", 300, 300))

    def test_deplacements_voix_et_geste_toutes_formes(self):
        for forme, geste in itertools.product(FORMES, [False, True]):
            objet = Objet(1, forme, "rouge", 100, 100)
            self.m.objets = [objet]
            if geste:
                self.m.geste("deplacer")
                self.m.parole("cette forme")
            else:
                self.m.parole("déplacer ce " + forme + " rouge")
            self.m.pointage(100, 100)
            self.m.parole("ici")
            self.m.pointage(500, 300)
            resultat = self.m.valider()
            self.assertEqual((resultat.id, resultat.couleur), (1, "rouge"))
            self.assertEqual((objet.x, objet.y), (500, 300))

    def test_superposition_et_desambiguïsation(self):
        self.m.objets = [Objet(1, "rectangle", "rouge", 100, 100), Objet(2, "rectangle", "bleu", 100, 100)]
        self.m.parole("déplacer ce rectangle ici")
        self.m.pointage(100, 100)
        self.m.pointage(500, 300)
        self.assertIsNone(self.m.valider())
        self.assertEqual(self.m.etat, "AMBIGUITE")
        self.m.parole("rouge")
        self.assertEqual(self.m.valider().id, 1)
        self.assertEqual(self.m.objets[1].x, 100)

    def test_ambiguite_et_absence_de_couleur(self):
        self.m.objets = [Objet(1, "rectangle", "rouge", 100, 100), Objet(2, "cercle", "bleu", 100, 100)]
        self.m.parole("créer un triangle de cette couleur")
        self.m.pointage(100, 100)
        self.assertEqual(self.m.etat, "AMBIGUITE")
        self.assertIsNone(self.m.valider())
        self.m.parole("bleu")
        self.assertEqual(self.m.valider().couleur, "bleu")
        self.m.parole("créer un triangle de cette couleur")
        self.m.pointage(700, 500)
        self.assertEqual(self.m.etat, "ERREUR")

    def test_clic_avant_apres_et_limite_trois_secondes(self):
        for avant, delai in itertools.product([False, True], [2.99, 3, 3.01]):
            self.m.reinitialiser()
            if avant: self.m.pointage(150, 150)
            else: self.m.parole("créer un cercle ici")
            self.temps += delai
            if avant: self.m.parole("créer un cercle ici")
            else: self.m.pointage(150, 150)
            self.assertEqual(self.m.valider() is not None, delai <= 3)

    def test_conflit_annulation_et_timeout(self):
        self.m.parole("créer")
        self.m.geste("rectangle")
        self.m.geste("triangle")
        self.assertEqual(self.m.etat, "ERREUR")
        self.assertIsNone(self.m.valider())
        self.temps += 31
        self.m.parole("créer")  # L'expiration est verifiee aussi avant une nouvelle entree.
        self.m.geste("triangle")
        self.assertIsNotNone(self.m.valider())
        self.m.parole("ici")
        self.m.parole("annuler")
        self.assertEqual(self.m.contexte.references, [])

    def test_entrees_invalides(self):
        self.m.parole("créer un hippopotame")
        self.m.geste("NONE")
        self.m.pointage(-1, 100)
        self.assertIsNone(self.m.contexte.action)
        self.assertIsNone(self.m.contexte.forme)
        for confiance in [0, .44, 1.1, float('nan')]:
            self.m.parole("créer", confiance)
        for confiance in [0, .64, 1.1, float('nan')]:
            self.m.geste("rectangle", confiance)
        self.assertIsNone(self.m.contexte.action)

    def test_scores_reels_sra5_et_controle_court(self):
        traiter_message(self.m, 'sra5 Text=créer un cercle rouge ici Confidence=0,8492351')
        self.m.pointage(200, 180)
        traiter_message(self.m, 'sra5 Text=valider Confidence=0,2141329')
        self.assertEqual(len(self.m.objets), 1)
        self.assertEqual(self.m.objets[0].couleur, 'rouge')
        # Un controle faible ne contourne pas les gardes multimodales.
        self.m.parole('créer un cercle rouge', .55)
        self.m.parole('valider', .21)
        self.assertEqual(len(self.m.objets), 1)
        self.m.parole('annuler', .21)
        self.assertEqual(self.m.etat, 'REPOS')
        self.m.parole('créer', .55)
        self.assertEqual(self.m.contexte.action, 'creer')
        self.m.geste('triangle')
        self.m.parole('confirmer la commande', .21)
        self.assertEqual(len(self.m.objets), 2)

    def test_protocoles_sra5_et_onedollar(self):
        for texte in ["sra5 Parsed='créer' Confidence='0,9' NP='1' Num_A='0'", "sra5 Text=créer Confidence=0.9"]:
            self.assertTrue(traiter_message(self.m, texte))
            self.assertTrue(traiter_message(self.m, "OneDollarIvy Template=rectangle Confidence=0,95"))
            self.assertIsNotNone(self.m.valider())
        self.assertFalse(traiter_message(self.m, "OneDollarIvy Template=triangle Confidence=0..9"))

    def test_palette_absente_ne_modifie_pas_la_scene(self):
        def absente(message): raise RuntimeError("Palette absente")
        self.m.emettre = absente
        self.m.parole("créer")
        self.m.geste("rectangle")
        self.assertIsNone(self.m.valider())
        self.assertEqual(self.m.objets, [])
        self.m.emettre = self.messages.append
        self.assertIsNotNone(self.m.valider())

    def test_reinitialisation_et_pas_de_double_execution(self):
        self.m.parole("créer")
        self.m.geste("rectangle")
        self.m.valider()
        self.assertIsNone(self.m.valider())
        self.m.parole("créer")
        self.assertIsNone(self.m.valider())
        self.assertEqual(len(self.messages), 1)


if __name__ == "__main__":
    unittest.main()
