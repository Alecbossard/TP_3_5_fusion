# TP 3–5 — Fusion multimodale

Version construite à partir du prototype de `develop` : moteur Python,
palette Processing et OneDollarIvy du cours. La branche `main` contient une
autre implémentation. Le fonctionnement décrit ici est celui de `develop`.

## Lancer sous Windows

Python avec Tkinter, Processing et les agents SAPI français sont nécessaires.
Les outils étaient déjà installés sur le poste dans `outils/`.

```powershell
python -m pip install -r requirements.txt
.\lancer_tp.bat
```

Attendre une quinzaine de secondes au premier lancement. Trois fenêtres
servent à interagir : palette blanche, reconnaissance gestuelle, panneau vocal.
Fermer le panneau vocal arrête les processus lancés par le script.
Les journaux sont dans `logs/`. Utiliser un casque pour limiter la reprise de
la synthèse par le microphone. Lancer une seule instance du TP à la fois.

Sans microphone, les boutons et le champ de texte simulent la parole :

```powershell
.\lancer_tp.bat --sans-micro
```

Ajouter `--sans-synthese` pour ne pas lancer ppilot5. Le transport Ivy reste
réel dans tous les modes; le simulateur envoie le format sra5 demandé.

## Essayer les commandes

Une commande complète s'exécute **après 3 secondes sans nouveau complément**.
« Valider », « confirmer » ou « confirmer la commande » permettent de l'exécuter
immédiatement, mais ne sont pas nécessaires. Le sujet n'impose aucun mot de clôture.
**Annuler** efface la commande sans effacer les formes.
Un clic seul ne crée, ne déplace et ne recolorie rien.

| Action | Séquence |
|---|---|
| Créer avec un geste | Dire « créer », tracer une forme dans OneDollarIvy, attendre 3 s |
| Créer à un endroit | Dire « créer un cercle rouge ici », cliquer dans la palette, attendre 3 s |
| Couleur avant/après la position | « créer un triangle bleu ici » ou « créer un triangle ici bleu », clic, attendre 3 s |
| Prélever une couleur | « créer un losange de cette couleur ici », clic sur l'objet coloré, clic destination, attendre 3 s |
| Ordre inverse du prélèvement | « créer un losange ici de cette couleur », clic destination, clic couleur, attendre 3 s |
| Déplacer par la voix | « déplacer cet objet », clic source, « ici », clic destination, attendre 3 s |
| Déplacer par le geste | Tracer la flèche, dire « cet objet », clic source, dire « ici », clic destination, attendre 3 s |
| Désambiguïser | « déplacer ce rectangle rouge ici », clic source, clic destination, attendre 3 s |

Formes : rectangle, cercle, triangle, losange. Couleurs : rouge, vert, bleu.
Sans couleur/position : bleu au centre (400,300). La position est le centre
de la forme. Chaque désignation requiert son propre clic, au plus 3 secondes
avant ou après la parole. Trente secondes d'inactivité annulent la commande.
Les attributs peuvent être envoyés dans des phrases séparées et dans un ordre
différent. Ajouter les attributs optionnels dans les 3 s qui suivent le dernier
complément d'une commande déjà complète. En cas de conflit, dire « annuler »; en cas de superposition,
préciser forme/couleur. Deux objets identiques superposés restent ambigus :
annuler puis pointer une partie exclusive plutôt que choisir arbitrairement.

Seuils de confiance : parole 0,45; « valider/annuler » 0,20; geste 0,65.
Les mots de contrôle courts reçoivent parfois un faible score SAPI malgré une
bonne reconnaissance. Ils restent soumis aux gardes de complétude/multimodalité.

Le moteur refuse une phrase entièrement vocale sans information complémentaire,
ainsi qu'un geste répétant seulement la forme déjà prononcée.

## Apprendre ses gestes

OneDollarIvy importe les modèles et démarre en reconnaissance.
Appuyer sur **L**, tracer, donner le nom `rectangle`, `cercle`, `triangle`,
`losange` ou `deplacer`. Le tracé est exporté automatiquement. Refaire L pour
ajouter des variantes; **R** revient en reconnaissance et **T** liste les modèles.
Les variantes sont conservées dans les fichiers `.dat` du dossier
`outils/OneDollarIvy/data/templates/` et réimportées au prochain lancement.
La flèche se trace gauche → droite, puis sa pointe, en un seul trait.

Les anciens modèles du prototype sont conservés. Les nouveaux modèles de
départ rectangle, losange, cercle et déplacement sont géométriques : voir
`scripts/generer_modeles.py`. Ils ne remplacent pas les essais de tracés humains.
La comparaison garde l'orientation pour distinguer rectangle et losange;
ce recognizer modifié est inspiré de $1, ce n'est plus le $1 canonique.

## Vérifier

```powershell
python -m unittest discover -s tests -v
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\verifier_grammaire.ps1
```

Les tests incluent les règles de fusion, la vraie palette Java sur Ivy,
la reconnaissance/apprentissage Java, Tkinter et la confirmation de ppilot5.
Le test de synthèse fait entendre une courte phrase. SAPI vérifie 64 phrases
par émulation linguistique; cela ne prouve pas une commande complète au micro.
Les résultats de cette machine sont dans [docs/validation.txt](docs/validation.txt).

## Code et rapport

- `src/moteur_fusion/contexte.py` : commande, provenance, clics et références.
- `src/moteur_fusion/controleur.py` : automate et sélection des objets.
- `src/moteur_fusion/application.py` : callbacks Ivy, file et simulateur vocal.
- `src/moteur_fusion/compatibilite_ivy.py` : réception UTF-8/CP1252, reprise du
  correctif de `main` pour les anciens agents Windows.
- `outils/Palette/` et `outils/OneDollarIvy/` : sketches du cours adaptés.
- [docs/rapport.md](docs/rapport.md) et `docs/rapport.pdf` : conception,
  chronogrammes, classes, automate, matrice et captures.

La grammaire racine s'utilise avec **sra5 -p off**. Une valeur sémantique
technique évite un plantage de son affichage; le moteur reçoit la phrase Text.
Pour lancer sra5 seul : `powershell -ExecutionPolicy Bypass -File lancer_sra5.ps1`.
Le bus est `127.255.255.255:2010`. Ne pas lancer en parallèle la palette Tkinter
de `main` sur ce même bus.

Les dépendances Pillow et ReportLab sont uniquement utiles pour régénérer
les captures/PDF : `python -m pip install pillow reportlab`, puis
`python scripts/capturer_exemples.py` et `python scripts/generer_rapport.py`.

## Sources

- [Consignes du TP](https://github.com/truillet/upssitech/blob/master/SRI/5A/IHM/TP/lab3-5_fusion.md)
- [OneDollarIvy](https://github.com/truillet/OneDollarIvy)
- [sra5](https://github.com/truillet/ivy/blob/master/agents/doc_sra5.md)
- [ppilot5](https://github.com/truillet/ivy/blob/master/agents/doc_ppilot5.md)

Si les outils doivent être réinstallés, les prendre depuis les liens du sujet,
conserver les dossiers des sketches de ce dépôt, et placer Processing sous
`outils/Processing` (avec `app/resources/jdk/bin/java.exe`), sra5 sous
`outils/sra5` et ppilot5 sous `outils/ppilot5_3.3`, avec leurs DLL.
