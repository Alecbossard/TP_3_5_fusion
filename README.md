# TP 3–5 — Fusion multimodale

**Alec Bossard et Guilhem Carmouze · UPSSITECH, 5A SRI · IHM**

Une palette de dessin sans boutons pour créer et déplacer des formes en combinant
parole, geste et pointage. La parole peut être simulée ou reconnue par sra5.

[Rapport PDF](docs/Rapport_Lab3_5.pdf) · [Diagrammes](docs/diagrammes/) · [Sujet officiel](https://github.com/truillet/upssitech/blob/master/SRI/5A/IHM/TP/lab3-5_fusion.md)

## Lancer en simulation

Depuis la racine du dépôt, sous Windows avec Python 3.15 et Tcl/Tk :

```bat
py -3.15 -m tkinter
py -3.15 src/main.py
```

La première commande ouvre une fenêtre de vérification de Tkinter. On peut aussi
lancer directement `scripts/lancer_simulation.bat`, qui utilise `.venv` s’il existe.
Sous Linux ou macOS, avec Python 3 et Tkinter, lancer `./scripts/lancer_application.sh`.
La simulation fonctionne sans microphone, agent externe ni dépendance Python supplémentaire.

Trois fenêtres s’ouvrent. Les boutons et la zone de saisie du **simulateur vocal**
produisent des entrées de parole. La fenêtre des **gestes** reconnaît les tracés.
Les clics sur la **palette** servent au pointage.

| Cas | Séquence à essayer |
| --- | --- |
| Création par la parole et le geste | Envoyer « créer », tracer un rectangle fermé, puis envoyer « valider ». Un rectangle bleu apparaît au centre (400, 250). |
| Création avec pointage | Envoyer « créer un cercle rouge ici », cliquer sur la palette, puis envoyer « valider ». Le clic peut aussi précéder « ici ». |
| Prélèvement d’une couleur | Envoyer « créer un triangle de cette couleur », cliquer sur un objet, envoyer « ici », cliquer à la destination, puis « valider ». |
| Déplacement | Envoyer « déplacer cet objet », cliquer sur l’objet, envoyer « ici », cliquer à la destination, puis « valider ». On peut tracer une flèche vers la droite puis envoyer « cet objet » pour donner l’action par le geste. |

Une commande doit recevoir des informations complémentaires d’au moins deux modalités.
Le clic et sa désignation vocale peuvent être séparés de trois secondes au maximum.
Si la couleur et la destination sont désignées dans la même phrase, les clics
suivent l’ordre des désignations. En cas de superposition, préciser la forme ou
la couleur de l’objet à déplacer. « Annuler » efface la commande en cours et
l’inactivité l’annule au-delà de douze secondes.

La fenêtre des gestes permet d’ajouter des modèles. Choisir le geste, cocher
**Apprendre**, tracer un exemple, puis décocher la case pour le reconnaître.
Les modèles initiaux sont géométriques. Les tracés ajoutés sont enregistrés dans
`src/reconnaissance_gestuelle/templates/gestures.json`.

## Microphone, synthèse vocale et Ivy

Sous Windows, préparer un microphone et la reconnaissance vocale SAPI en français,
puis lancer depuis la racine :

```bat
py -3.15 -m pip install -r requirements.txt
scripts\tester_materiel.bat
```

Le lanceur démarre ppilot5, la palette en mode Ivy et sra5 sur
`127.255.255.255:2010`. Il récupère les agents officiels du cours s’ils sont
absents de `outils/`. Si le lanceur utilise une `.venv`, installer Ivy avec
`.venv\Scripts\python.exe -m pip install -r requirements.txt`.
[Le mode d’emploi matériel](docs/essais_materiels.md) détaille les essais et le lancement manuel.
Le fonctionnement sur le poste du TP a été validé expérimentalement par le binôme.

Pour lancer le moteur Ivy avec les simulateurs intégrés, après installation d’Ivy :

```bat
py -3.15 src/main.py --ivy --bus 127.255.255.255:2010
```

Sur Linux ou macOS, passer les mêmes arguments à `./scripts/lancer_application.sh`.
La palette Tkinter utilise son propre message `Palette Point x=… y=…`.
Le moteur reçoit également `sra5 Text=…`, `sra5 Parsed=…` et
`OneDollarIvy Template=…`, puis envoie les retours `ppilot5 Say=…`.
Les messages Ivy sont lus en UTF-8 ou en CP1252 pour les anciens agents Windows.

## Code et tests

- `src/moteur_fusion/` contient le contrôleur, le contexte de fusion, la scène et le transport Ivy.
- `src/palette/`, `src/simulateur_vocal/` et `src/reconnaissance_gestuelle/` contiennent les interfaces. La grammaire sra5 est dans `src/simulateur_vocal/grammar.grxml`.
- `scripts/` contient les lanceurs, `outils/` les liens vers les agents du cours et `docs/` le rapport et les figures.

```bat
py -3.15 -m unittest discover -s tests -v
```

Sous Linux ou macOS, remplacer `py -3.15` par `python3`. Pour exécuter toute la
suite, installer `ivy-python` et disposer d’un affichage pour le test Tkinter.
**36 tests réussis** sous Linux avec Python 3.12, Ivy 4.0 et un écran virtuel.
Ils couvrent la fusion, l’interface et le bus local, dont le décodage des accents.
La [sortie des tests](docs/validation.txt) détaille le résultat.
