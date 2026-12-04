# Utilisation avec microphone et synthèse vocale

**Alec Bossard et Guilhem Carmouze**

Le binôme a validé expérimentalement le fonctionnement sur le poste du TP.
Voici les réglages et des exemples permettant de reproduire la démonstration.

## Lancement sous Windows

Préparer un microphone, une sortie audio et la reconnaissance SAPI en français.
Depuis la racine du dépôt :

```bat
py -3.15 -m pip install -r requirements.txt
scripts\tester_materiel.bat
```

Si `.venv` existe, utiliser `.venv\Scripts\python.exe` pour installer Ivy.
Le script cherche sra5 et ppilot5 dans `outils/`, télécharge les archives
officielles si besoin et lance les deux agents et la palette sur le bus
`127.255.255.255:2010`. Fermer la palette arrête les agents lancés par le script.
Les options `--sans-telechargement` et `--verifier` permettent respectivement
d’utiliser les agents déjà présents et de contrôler leur présence sans les lancer.

## Exemples

- **Voix et pointage.** Dire « créer un cercle rouge ici », cliquer sur la palette
  dans les trois secondes, puis dire « valider ». Le cercle apparaît au point indiqué.
- **Voix et geste.** Dire « créer », tracer un rectangle fermé dans la fenêtre
  des gestes, puis dire « valider ». Un rectangle bleu apparaît au centre.
- **Déplacement.** Tracer la flèche vers la droite, dire « cet objet », cliquer sur
  la forme, dire « ici », cliquer à la destination, puis dire « valider ».

Le journal du simulateur affiche notamment les messages `sra5 Text=… Confidence=…`.
Le retour est affiché dans la palette et prononcé par ppilot5 si l’agent est actif.
Un casque évite que sra5 capte le retour de la synthèse.

## Lancement manuel des agents

Lancer le moteur avec `python src/main.py --ivy --bus 127.255.255.255:2010` en
utilisant le Python dans lequel Ivy est installé. Depuis leurs répertoires
respectifs, lancer les agents avec les commandes suivantes :

```bat
ppilot5.exe -b 127.255.255.255:2010
sra5.exe -b 127.255.255.255:2010 -p off -g "C:\chemin\TP_3_5_fusion\src\simulateur_vocal\grammar.grxml"
```

Adapter le chemin de la grammaire au dépôt local. L’option `-p off` demande la
sortie orthographique `Text`. Le panneau vocal intégré peut prendre le relais
sans modifier le moteur, grâce aux messages `Parsed`.

Pour utiliser [OneDollarIvy](https://github.com/truillet/OneDollarIvy) dans
Processing, apprendre les tracés sous les noms `rectangle`, `cercle`, `triangle`,
`losange` et `deplacer` avec **L**, les exporter avec **E** et reconnaître avec
**R**. Utiliser un seul reconnaisseur gestuel par commande.
