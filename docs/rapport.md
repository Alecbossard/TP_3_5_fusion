# Fusion multimodale pour une palette de dessin

**Alec Bossard et Guilhem Carmouze**

UPSSITECH · 5A SRI · Interaction homme-machine · TP 3–5

## Interactions et grammaires

Notre palette sans boutons permet de créer et de déplacer des formes avec trois
modalités d’entrée : la parole, le geste et le pointage. Pour exécuter une
commande, le contrôleur exige que deux modalités au moins apportent des
informations complémentaires. Par exemple, « créer » suivi d’un geste de
rectangle est une commande multimodale. Répéter à la voix la forme déjà tracée
ne constitue pas un apport supplémentaire.

| Information | Parole | Geste ou pointage |
| --- | --- | --- |
| Action | « créer », « dessiner », « déplacer » | Flèche vers la droite pour déplacer |
| Forme | Rectangle, cercle, triangle, losange | Un contour fermé de la forme |
| Couleur | Rouge, vert, bleu ou « de cette couleur » | Un clic sur un objet pour prélever sa couleur |
| Objet source | « cet objet » ou « ce rectangle », par exemple | Un clic sur la forme à déplacer |
| Destination | « ici » | Un clic sur la palette |
| Contrôle | « valider », « annuler » | — |

Pour **créer**, la forme est obligatoire. La couleur et la position sont
facultatives et peuvent être données dans les deux ordres. Sans précision, le
moteur crée une forme bleue centrée en (400, 250). Pour **déplacer**, il faut
une source et une destination. La forme et la couleur éventuelles servent de
filtres si plusieurs objets se superposent.

« Valider » termine la collecte. Ce choix permet de préciser un attribut
facultatif avant que la forme apparaisse. Le mot de validation n’entre pas dans
le calcul des modalités contributrices. « Annuler » efface la commande en cours
et conserve la scène.

Le simulateur vocal émet des messages `sra5 Parsed=…`. Avec le microphone,
la grammaire SRGS française est chargée par sra5 avec `-p off`. Le moteur reçoit
alors le texte reconnu et son score dans `sra5 Text=… Confidence=…`.

Le reconnaisseur, inspiré de $1, compare le tracé à des modèles sur 64 points.
Il normalise l’échelle et la position, tout en conservant l’orientation pour
distinguer rectangle et losange. La fenêtre des gestes permet d’ajouter des modèles
à la banque géométrique en sélectionnant un nom puis **Apprendre**.

## Fusion temporelle

| Paramètre | Valeur | Utilisation |
| --- | --- | --- |
| Fenêtre de fusion | ±3 s | Associer une désignation vocale à un clic |
| Délai d’inactivité | 12 s | Annuler la commande en cours au-delà du délai |
| Confiance minimale | 0,65 | Filtrer les entrées vocales et gestuelles |

Les temps des chronogrammes illustrent des séquences possibles. Le moteur date
les événements à leur traitement avec une horloge monotone. Chaque référence
est traitée dans l’ordre où elle a été formulée et prend le clic disponible
le plus proche dans la fenêtre. Un clic est consommé une seule fois.

### Création avec un clic anticipé

[Figure 1 — Création d’un rectangle rouge](diagrammes/chronogramme_creation.mmd)

Le clic est mis en attente jusqu’à « ici ». Dans une phrase qui contient à
la fois « ici » et « de cette couleur », l’ordre de ces expressions détermine
l’ordre des deux pointages. Inverser les expressions inverse celui des clics.

### Déplacement déclenché par un geste

[Figure 2 — Déplacement d’un objet](diagrammes/chronogramme_deplacement.mmd)

« Cet objet » désigne la source et « ici » la destination. Si la sélection
n’est pas unique, la scène reste inchangée et le moteur demande une précision.

## Architecture et contexte de fusion

`Application` assemble les fenêtres Tkinter, le contrôleur et le transport.
En simulation locale, `CommunicationIvy` dépose directement les messages dans
une file. En mode Ivy, l’agent `PaletteSimulateursLab35` les publie sur le bus.
`FusionLab35` reçoit aussi les messages externes de sra5 et OneDollarIvy.
Les callbacks déposent les messages en file. Toutes les 50 ms, le thread
Tkinter traite la file, met à jour la palette et transmet le retour à ppilot5.
Le transport accepte l’UTF-8 et le CP1252 des anciens agents Windows.

[Figure 3 — Diagramme de classes](diagrammes/classes.mmd)

`ContexteFusion` regroupe l’action, la forme, la couleur, le point source, la
destination et le point de prélèvement. Il stocke les références vocales et les
clics encore libres avec leur date, ainsi que l’origine des informations et
l’instant de dernière activité. `assign()` détecte les valeurs contradictoires
et `modalities()` compte les modalités contributrices. `reset()` vide le
contexte après un succès, une annulation ou une expiration.

`Scene` conserve les objets créés entre deux commandes. Chaque `Object`
vérifie si le point est à l’intérieur de sa forme. Une sélection par forme ou par
couleur permet de préciser quel objet déplacer.

## Machine à états du dialogue

Les événements sont une parole, un geste, un clic, une validation, une annulation
ou un délai dépassé. Le contrôleur stocke les informations, associe les clics
aux références, vérifie les gardes, sélectionne l’objet et exécute la commande.
Une entrée inconnue ou peu fiable produit un retour et laisse l’état courant.

[Figure 4 — Machine à états](diagrammes/etats.mmd)

La figure présente les transitions principales. La matrice inclut les cas
de validation depuis un autre état et les remises à zéro.

| État | Parole, geste ou clic accepté | « Valider » | « Annuler » ou délai actif |
| --- | --- | --- | --- |
| REPOS | COLLECTE | ATTENTE | REPOS |
| COLLECTE | Collecte, ambiguïté ou erreur | ATTENTE ou EXÉCUTION | REPOS |
| ATTENTE | Collecte, ambiguïté ou erreur | ATTENTE ou EXÉCUTION | REPOS |
| AMBIGUÏTÉ | Reste en ambiguïté, revient en collecte ou passe en erreur | ATTENTE ou EXÉCUTION | REPOS |
| ERREUR | Entrée bloquée | Entrée bloquée | REPOS |
| EXÉCUTION | Traitement synchrone | Succès → REPOS. Sélection vide ou multiple → AMBIGUÏTÉ. | — |

Pour créer, le moteur demande une action et une forme. Pour déplacer, il demande
une action et les deux points. Dans les deux cas, les références doivent être
résolues et deux modalités doivent contribuer. En cas de prélèvement sur une
zone contenant plusieurs couleurs, le moteur attend une couleur explicite.
Une contradiction ou un prélèvement sur une zone vide conduit à `ERREUR`.

## Exemples sur la palette

![Figure 5 — Palette, simulateur vocal et fenêtre de reconnaissance des gestes.](capture_interface.png)

![Figure 6 — Création de formes sur la palette.](capture_creation.png)

![Figure 7 — Déplacement du cercle rouge, l’objet 1 de la palette.](capture_deplacement.png)

## Lancement et validation

Sous Windows, depuis la racine du dépôt avec Python et Tcl/Tk :

```bat
py -3.15 src/main.py
```

Le mode simulation ouvre la palette, le panneau vocal et la fenêtre des gestes.
Sous Linux ou macOS, `./scripts/lancer_application.sh` lance la même application.
Pour le microphone et la synthèse, installer `requirements.txt` puis lancer
`scripts\tester_materiel.bat` sous Windows. Les réglages des agents et les
séquences sont détaillés dans le [mode d’emploi matériel](essais_materiels.md).

**Essais sur le poste du TP.** Nous avons validé expérimentalement le
fonctionnement de l’application. Les seuils restent des paramètres du moteur.

**Tests automatiques.** Les 36 tests passent sous Linux avec Python 3.12,
Ivy 4.0 et un écran virtuel. Ils couvrent les combinaisons de modalités,
la temporisation, les conflits, les superpositions, le lancement de l’interface
et le bus Ivy local, y compris les accents Windows. L’un des tests exerce
les 24 ordres d’arrivée de l’action, de la forme, de la couleur et du bloc
« ici » avec son clic. Le [journal](validation.txt) donne la sortie complète.

Les tests de gestes utilisent les modèles fournis. En usage réel, l’écart entre
une désignation et son clic est mesuré après reconnaissance de la parole, ce
qui peut modifier l’ordre ou l’intervalle entre les événements reçus.

### Références

- Philippe Truillet, [Conception d’un moteur de fusion multimodale](https://github.com/truillet/upssitech/blob/master/SRI/5A/IHM/TP/lab3-5_fusion.md), UPSSITECH.
- Agents [sra5](https://github.com/truillet/ivy/blob/master/agents/doc_sra5.md), [ppilot5](https://github.com/truillet/ivy/blob/master/agents/doc_ppilot5.md) et [OneDollarIvy](https://github.com/truillet/OneDollarIvy).
