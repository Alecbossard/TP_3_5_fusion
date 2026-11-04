# TP 3–5 : moteur de fusion multimodale

Guilhem Carmouze — UPSSITECH, IHM. Version `develop`, vérification du 4 novembre 2026.

## 1. Interactions retenues

Le projet prolonge le prototype Python voix + geste et conserve les deux
sketches Processing du cours. La palette ne contient aucun bouton. Le clavier
de la palette ne permet plus de créer ou déplacer : toutes les opérations
passent par la fusion. Les boutons de simulation vocale sont dans un agent séparé.

Les quatre formes sont rectangle, cercle, triangle et losange; les couleurs
explicites rouge, vert et bleu sont prononcées. La création utilise au moins
deux modalités complémentaires : parole + geste ou parole + pointage, avec
possibilité d'employer les trois. Une répétition de la forme par un geste ne
rend pas multimodale une phrase portant déjà toute la commande.

Grammaire vocale : créer/dessiner, déplacer, les noms des formes/couleurs,
« cet objet » / « cette forme » / « ce rectangle », « ici », « de cette
couleur », et « annuler ». Les contrôles « valider » / « confirmer la commande »
sont facultatifs. Les fragments sont cumulés. Les ordres
couleur-position et position-couleur sont acceptés. Pour créer, couleur et
position sont optionnelles : bleu et centre (400,300) par défaut. Pour déplacer,
source et destination sont obligatoires; la couleur est un filtre de sélection.

Grammaire gestuelle : les contours donnent la forme et une flèche donne l'action
déplacer. Les modèles sont importés au démarrage; L permet l'apprentissage et
l'export automatique. Plusieurs variantes d'un même nom sont sauvegardées.
Le recognizer du cours est adapté : rééchantillonnage à 64 points, translation
et échelle normalisées, orientation conservée, contours comparés dans les
deux sens et avec différents départs. Sans cette adaptation, la normalisation
en rotation rend rectangle et losange difficiles à distinguer. Le seuil gestuel est 0,65.
Pour la parole : 0,45; pour les mots courts « valider/annuler » : 0,20.
Un essai réel a donné 0,849 pour la phrase complète et 0,214 pour « valider ».
Ces seuils distincts corrigent le rejet observé, sans supprimer les gardes d'exécution.

Les modèles ajoutés par script sont géométriques. Ils ne sont pas présentés
comme des gestes appris auprès d'utilisateurs. Les modèles déjà présents dans
le prototype sont conservés. Des tracés personnels peuvent être ajoutés avec L.

## 2. Temps et chronogrammes

Une commande complète est exécutée après trois secondes sans nouveau complément.
Chaque nouvelle information relance ce délai. Les attributs optionnels doivent
arriver avant cette clôture temporelle. « Valider » ou « confirmer la commande »
permettent une exécution immédiate, mais ne sont pas requis par le sujet.
Ce choix évite de dépendre de la reconnaissance d'un mot de clôture. Un clic
et une désignation sont associés si leur écart de réception est inférieur ou
égal à trois secondes. Un clic est consommé une seule fois. Les références
sont traitées dans l'ordre prononcé, puis avec le clic disponible le plus
proche temporellement. Une référence trop ancienne exige d'annuler/recommencer.
Trente secondes d'inactivité effacent la commande. Ces seuils sont des choix
de conception, pas des valeurs établies par une étude utilisateur.

| Temps | Parole | Geste | Pointage | Résultat |
|---|---|---|---|---|
| 0 s | créer | | | action |
| 1 s | | rectangle | | forme |
| 2 s | rouge | | | couleur |
| 3 s | | | (180,180) | clic tamponné |
| 4 s | ici | | | destination résolue |
| 7 s | | | | après 3 s sans complément : rectangle rouge créé |

| Temps | Parole | Geste | Pointage | Résultat |
|---|---|---|---|---|
| 0 s | | flèche | | déplacement |
| 1 s | cet objet | | | référence source |
| 2 s | | | objet | source résolue |
| 3 s | ici | | | référence destination |
| 4 s | | | (500,300) | destination résolue |
| 7 s | | | | après 3 s sans complément : objet déplacé |

Variantes de prélèvement : « de cette couleur ici » demande d'abord le clic
couleur, puis le clic destination; « ici de cette couleur » inverse les clics.
Les 24 permutations de l'action, du geste, de la couleur et du bloc ici/clic
sont testées. L'horloge est monotone, datée à réception; la latence du microphone
n'est pas compensée. Deux clics avant deux références sont associés de façon
déterministe, ce qui ne garantit pas de deviner une intention ambiguë.

## 3. Architecture et données de fusion

```mermaid
classDiagram
  Application --> ControleurFusion : transmet les événements
  Application --> Ivy : messages et file
  ControleurFusion *-- ContexteFusion
  ControleurFusion *-- Objet
  Ivy --> Palette : objet à afficher
  Ivy --> OneDollarIvy : geste reconnu
  Ivy --> sra5 : parole reconnue
  Ivy --> ppilot5 : retour vocal
  class ContexteFusion {
    action, forme, couleur
    source, destination, point_couleur
    references, clics, origines
    dernier_evenement
    affecter()
    modalites()
    reinitialiser()
  }
  class ControleurFusion {
    etat, objets
    parole()
    geste()
    pointage()
    resoudre()
    valider()
    essayer_execution_automatique()
    verifier_delai()
  }
  class Objet {
    id, forme, couleur, x, y
    contient()
  }
```

ContexteFusion est une classe séparée. Chaque information possède une origine,
pour vérifier qu'au moins deux modalités apportent une information utile à
l'action. Un clic source inutile à une création ne compte pas. affecter()
refuse les contradictions. Les références et les clics portent leurs dates;
resoudre() les apparie et prélève la couleur sur les objets désignés.

Le contexte est remis à zéro après succès, annulation ou expiration. Un conflit
conserve l'état ERREUR jusqu'à annulation/expiration. Une ambiguïté conserve les
données pour permettre une précision de forme ou de couleur. Le modèle des
objets reste dans le contrôleur; la palette affiche ce modèle. Une palette
reconnectée reçoit les objets existants à son message de disponibilité.

Les callbacks Ivy ne manipulent pas Tkinter : ils déposent les messages dans
une file traitée toutes les 50 ms. La palette Java utilise également une file
pour appliquer les changements dans draw(). L'adaptateur de réception des
accents UTF-8/CP1252 est repris de main, sans modifier la bibliothèque installée.

## 4. Automate et matrice états/événements

Événements : parole, geste, clic, validation, stabilité de 3 s, annulation, expiration. Actions :
stocker, apparier, vérifier les gardes, sélectionner, envoyer l'objet, réinitialiser.

```mermaid
stateDiagram-v2
  [*] --> REPOS
  REPOS --> COLLECTE : entrée valide
  COLLECTE --> COLLECTE : complément et fusion
  COLLECTE --> ATTENTE : valider / incomplet
  ATTENTE --> COLLECTE : complément
  COLLECTE --> EXECUTION : valider ou 3 s sans complément / prêt
  ATTENTE --> EXECUTION : valider / prêt
  COLLECTE --> AMBIGUITE : prélèvement non unique
  AMBIGUITE --> COLLECTE : précision
  EXECUTION --> AMBIGUITE : sélection non unique
  EXECUTION --> ATTENTE : palette absente
  EXECUTION --> REPOS : envoi et reset
  COLLECTE --> ERREUR : conflit ou prélèvement vide
  ATTENTE --> ERREUR : conflit
  AMBIGUITE --> ERREUR : conflit
  ERREUR --> REPOS : annuler ou expiration
  COLLECTE --> REPOS : annuler ou expiration
  ATTENTE --> REPOS : annuler ou expiration
  AMBIGUITE --> REPOS : annuler ou expiration
```

| État | Parole/geste/clic valide | Valider / stabilité 3 s | Annuler / expiration | Invalide |
|---|---|---|---|---|
| REPOS | COLLECTE, mémoriser | Valider : ATTENTE; auto : rien | REPOS, reset | conserver |
| COLLECTE | fusion, ou ERREUR/AMBIGUITE selon le cas | vérifier les gardes | REPOS, reset | conserver |
| ATTENTE | COLLECTE, compléter | revérifier les gardes | REPOS, reset | conserver |
| AMBIGUITE | précision puis nouvelle sélection | exécuter si unique | REPOS, reset | conserver |
| ERREUR | bloquer | bloquer | REPOS, reset | conserver |
| EXECUTION | transitoire, aucun événement externe | envoi puis REPOS; absence de palette : ATTENTE | non applicable | non applicable |

L'événement automatique est traité seulement en COLLECTE et lorsque tous les
champs obligatoires, les références et la complémentarité sont satisfaits.
Les états ERREUR et AMBIGUITE ne déclenchent jamais une opération automatique.

Gardes de création : action et forme connues, références résolues et deux
modalités utiles. Gardes de déplacement : action, source et destination,
références résolues et sélection unique après filtres forme/couleur. Aucun
choix arbitraire d'objet ou de couleur dans une superposition. L'exécution est
synchrone. Si la palette n'a aucun abonnement, la scène n'est pas modifiée;
il est possible de la lancer puis de valider à nouveau.

## 5. Exécution et exemples

Lancer `lancer_tp.bat` après installation de `requirements.txt`. Le lanceur
compile les sketches modifiés et ouvre les agents. `--sans-micro` utilise le
simulateur; `--sans-synthese` désactive ppilot5. Le bus local est
127.255.255.255:2010. Le mode d'emploi complet est dans READme.md.

Protocoles : `sra5 Parsed='creer' Confidence=1 NP=1 Num_A=0` pour le simulateur;
`sra5 Text=créer un cercle rouge ici Confidence=0,9` pour le microphone;
`OneDollarIvy Template=rectangle Confidence=0,95`; `Palette Point x=180 y=180`.
L'ordre d'affichage est `Palette Afficher id=1 forme=CERCLE couleur=ROUGE x=180 y=180`.
Le même identifiant met à jour la position. La palette confirme le traitement
par `Palette Resultat ...`. `ppilot5 Say=...` produit le retour vocal.

La grammaire s'utilise avec sra5 `-p off`. Une valeur sémantique technique est
nécessaire pour éviter un NullReferenceException de son affichage lors d'une
reconnaissance; elle ne remplace pas la phrase orthographique transmise.

![Création des quatre formes](capture_creation.png)

Création automatique des quatre formes, sur la vraie palette Processing.
Chaque séquence associe parole simulée et pointage. Les numéros identifient
les objets. La palette n'affiche aucun bouton d'action.

![Déplacement du cercle rouge](capture_deplacement.png)

Après « déplacer ce cercle rouge ici », clic source, clic destination et
trois secondes sans complément, seul l'objet 1 passe de (180,180) à (600,300).
Ces captures proviennent d'exemples rejoués automatiquement, pas d'un essai humain.

## 6. Validation et limites

Les résultats reproductibles figurent dans validation.txt : règles métier,
24 permutations, quatre formes/trois couleurs, pointages avant/après,
frontière des trois secondes, refus monomodal, conflits, annulation, timeout,
ambiguïtés, prélèvement, absence de double exécution et palette absente.
L'intégration utilise une vraie palette Java et le bus Ivy. Le test gestuel
compile le vrai code Processing et classe cinq tracés indépendants des modèles,
puis vérifie l'apprentissage/export/import de plusieurs variantes dans un
dossier temporaire. Tkinter et la confirmation de synthèse ppilot5 sont testés.

SAPI français charge la grammaire et accepte 64 phrases en émulation, avec la
valeur sémantique attendue. Le vrai agent sra5 a chargé la grammaire et transmis
des phrases reconnues sur le poste. L'utilisateur confirme la création par le
simulateur et le retour sonore. Des tracés humains triangle et rectangle ont
été reconnus (0,79 et 0,84/0,89). Une création complète exclusivement à la voix
reste à confirmer. L'exécution automatique sans aucun message de validation est
testée de bout en bout dans la version finale. Aucun taux de réussite utilisateur
n'est déduit de ces essais.

Limites : seuils à calibrer, possibilité de débordement si une forme est placée
près du bord, appariement temporel déterministe sans compréhension de l'intention.
Ivy est un bus local sans garantie transactionnelle d'affichage après une coupure
réseau; la confirmation Palette Resultat sert au diagnostic et aux tests.
Suppression et recoloriage ne sont pas demandés. La vidéo est facultative.

Sujet : https://github.com/truillet/upssitech/blob/master/SRI/5A/IHM/TP/lab3-5_fusion.md
Outils : https://github.com/truillet/OneDollarIvy et https://github.com/truillet/ivy
