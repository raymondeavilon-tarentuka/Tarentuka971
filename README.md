# Mon Petit Internat

Prototype de mod pour le jeu de base des Sims 4, destiné aux bambins, enfants
et ados. Aucun pack ou DLC n'est requis.

## Prototype jouable

Le prototype fournit des commandes de triche pour inscrire un Sim en internat
complet ou en demi-pension, inscrire un éducateur adulte du foyer, enregistrer
les visites des parents, gérer les départs et retours, puis facturer les frais
et faire progresser une compétence chaque semaine. Les frais par défaut sont
de 500 § par semaine en internat et 250 § en demi-pension.

Cette première version suit le séjour dans les données du mod : elle ne
téléporte pas encore les Sims vers le terrain 40x30 et ne modifie pas les
notes scolaires natives. Les retours et départs sont donc enregistrés via les
commandes. Les compétences progressent seulement si le Sim possède déjà une
compétence adaptée à son âge.

## Commandes

Ouvre la console de triche (`Ctrl` + `Maj` + `C`), puis utilise :

- `internat.liste` : afficher les bambins, enfants et ados du foyer actif et
  leurs identifiants.
- `internat.inscrire <sim_id> internat` ou `internat.inscrire <sim_id> demi`
  : inscrire le Sim.
- `internat.autoriser_visites <sim_id> oui|non` : régler l'autorisation
  parentale.
- `internat.educateur <sim_id> oui|non` : inscrire ou retirer un éducateur
  adulte du foyer actif. Une progression hebdomadaire est accordée seulement
  si un éducateur est inscrit.
- `internat.depart <sim_id>` et `internat.retour <sim_id>` : enregistrer le
  départ à l'internat ou le retour au foyer.
- `internat.visite <sim_id>` : enregistrer une visite autorisée à l'internat.
- `internat.semaine` : facturer une semaine et appliquer la progression.
- `internat.etat` : voir les inscriptions, retards de paiement et visites.
- `internat.retirer <sim_id>` : annuler une inscription.

Exemple de premier test :

```text
internat.liste
internat.educateur <id_adulte> oui
internat.inscrire <id_enfant> internat
internat.autoriser_visites <id_enfant> oui
internat.depart <id_enfant>
internat.visite <id_enfant>
internat.semaine
internat.etat
```

Pour la demi-pension, inscris le Sim avec `demi`, utilise `internat.depart`
pendant la journée et `internat.retour` le soir.

## Installation

Copie `MonPetitInternat.ts4script` dans `Documents/Electronic Arts/Les Sims 4/Mods`,
autorise les mods script dans les options du jeu, puis redémarre le jeu.

Génère l'archive `.ts4script` avec Python :

```powershell
python mod\build_mod.py
```

Le code source se trouve dans `mod/mon_petit_internat`; le fichier généré est
`mod/MonPetitInternat.ts4script`. L'archive contient les fichiers source Python.
Le chargement doit être vérifié dans le jeu, car cette session ne dispose pas
du moteur des Sims 4.

## Tests

```bash
python -m unittest discover -s tests
```
