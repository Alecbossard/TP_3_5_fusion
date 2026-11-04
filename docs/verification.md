# Vérification par rapport au sujet

Version issue de `develop`, Windows / Python 3.15, 4 novembre 2026.
Les tests exécutés et leur sortie sont dans `validation.txt`.

| Demande du sujet | Réponse / réalisation | Vérification |
|---|---|---|
| Trois modalités | sra5, OneDollarIvy, clics sur Palette | agents réels lancés, protocoles testés |
| Communication Ivy | deux sketches et moteur sur 127.255.255.255:2010 | palette réelle sur bus de test |
| Palette sans boutons | ancien code clavier/couleur aléatoire retiré | captures et code Palette.pde |
| Quatre formes, trois couleurs | rectangle/cercle/triangle/losange, rouge/vert/bleu | toutes les combinaisons testées |
| Aucune commande monomodale | provenance utile de chaque slot | parole seule, geste redondant et clic inutile refusés |
| Création avec forme gestuelle | action parlée + geste | 24 permutations testées |
| Couleur et position optionnelles | bleu et centre par défaut | test des valeurs par défaut |
| Ordre couleur-position flexible | accumulation et références ordonnées | deux ordres testés, 64 phrases SAPI |
| Couleur explicite par parole | aucun geste/bouton palette de couleur | code du contrôleur et des sketches |
| Ici/de cette couleur + pointage | appariement daté et consommation unique | avant/après, deux clics, expiration |
| Déplacer par geste ou parole | flèche ou déplacer, source et destination | quatre formes, deux modes d'action |
| Désambiguïsation par couleur | filtres de sélection et état AMBIGUITE | rectangle rouge parmi rectangles superposés |
| Simulateur au format sra5 | agent SimulateurVocal, Parsed/Confidence/NP/Num_A | aller-retour depuis le panneau Tk |
| Reconnaissance vocale réelle | grammaire autonome, moteur SAPI fr-FR | Grammar_Loaded et messages Text reçus; séquence complète à confirmer |
| Synthèse | commandes ppilot5 Say | Answer=Finished et écoute confirmée par l'utilisateur |
| Grammaire des gestes et apprentissage | modèles .dat, L, export automatique et import | cinq gestes indépendants et persistance de variantes testés |
| Chronogrammes | rapport §2 | création, déplacement, permutations et prélèvement |
| Actions/événements puis automate et matrice | rapport §4 | diagramme et matrice inclus |
| Structure de données séparée | ContexteFusion dans contexte.py | champs, méthodes et resets décrits §3 |
| Codage selon l'automate | ControleurFusion, six états | contrôles d'exécution et tests de transitions |
| Rapport argumenté | rapport.md et rapport.pdf | PDF de cinq pages, relu visuellement |
| Diagramme de classes | rapport §3 | classes et relations incluses |
| Captures d'utilisation | deux captures de la vraie palette | quatre créations puis déplacement |
| Code source et point d'entrée | moteur, sketches, lancer_tp.bat | compilation et lancement réels |
| Mode d'utilisation | READme.md | prérequis, commandes, apprentissage et tests |
| Vidéo | facultative | non réalisée |

## Ce qui ne doit pas être confondu avec un essai utilisateur

Les modèles géométriques et les tracés de test ne prouvent pas les performances
sur les gestes d'une personne. La conservation des gestes appris est vérifiée
dans un dossier temporaire, sans modifier la banque personnelle.
L'émulation SAPI ne teste pas l'acoustique. Le vrai sra5 a chargé la grammaire
et émis des phrases reconnues sur ce poste, mais une création complète prononcée
par l'utilisateur n'est pas encore confirmée.

Pour la validation physique finale : dire « annuler », puis « créer un cercle
rouge ici », cliquer sur la palette dans les trois secondes et attendre trois secondes.
Vérifier le cercle, le retour audible, puis apprendre un tracé avec L et le
reconnaître après un redémarrage. Noter les observations sans les remplacer par
les résultats des tests automatiques.

Les tests de palette attendent jusqu'à 25 secondes : le premier rendu des
polices Processing prend environ dix secondes sur ce poste. ivy-python 4 peut
émettre un ResourceWarning sur ses sockets UDP à l'arrêt; cela est conservé
dans la sortie de validation, sans être présenté comme un échec des scénarios.

## Réglage après essai sur le poste

sra5 a transmis la phrase « créer un cercle rouge ici » avec une confiance
de 0,8492351, mais « valider » avec 0,2141329. Le seuil vocal initial de 0,65
empêchait donc de valider. Les seuils sont maintenant séparés : 0,45 pour la
parole, 0,20 pour valider/annuler, 0,65 pour les gestes. Un test rejoue ces
messages exacts et vérifie que le contrôle ne contourne pas les gardes multimodales.

L'utilisateur a confirmé l'apparition du cercle et le retour sonore. Le journal
du dernier cercle montre une parole simulée suivie d'un vrai clic; la séquence
complète exclusivement au microphone est vérifiée séparément. Des tracés humains
triangle (0,79) et rectangle (0,84 puis 0,89) ont également été reçus de OneDollarIvy.
Ce ne sont pas des taux de réussite mesurés sur dix essais.

Le mot court « valider » est parfois rejeté directement par SAPI. La version
finale n'en dépend plus : une commande complète se ferme après trois secondes
sans complément, en conservant toutes les gardes multimodales. Le sujet
n'impose pas de mot de clôture. L'exécution sans aucun message valider est
vérifiée de bout en bout entre Tkinter, le contrôleur, Ivy et la vraie palette.
La grammaire conserve les commandes demandées et accepte aussi les contrôles
facultatifs. Elle refuse les assemblages arbitraires de deux formes/actions.
