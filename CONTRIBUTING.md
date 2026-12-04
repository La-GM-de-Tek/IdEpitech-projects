# Contribuer

Merci de vouloir ajouter ou améliorer un projet ! Tout passe par une pull request sur `main`.

## Mettre en place

Les projets se testent dans IdEpitech, où ce repo est monté comme sous-module :

```bash
git clone --recurse-submodules https://github.com/La-GM-de-Tek/IdEpitech.git
cd IdEpitech/frontend
npm install
npm run dev
```

Travaillez ensuite dans `frontend/src/projects/`, qui est un clone de ce repo :

```bash
cd src/projects
git checkout -b feat/mon-projet
```

Pour proposer vos changements, forkez ce repo et ajoutez votre fork comme remote dans `frontend/src/projects/` (`git remote add fork <url de votre fork>`).

## Ajouter un projet

1. Créez `monProjet/` en suivant la structure de [filDariane/](filDariane/) ou [feuTricolore/](feuTricolore/) (voir le [README](README.md#structure-dun-projet)).
2. Écrivez l'énoncé dans `monProjet.md`, puis exportez-le en `monProjet.pdf`. Gardez les deux à jour : le `.md` est la source, le `.pdf` est ce que voit l'élève.
3. Mettez l'explication et les indices dans `values.js`. Le dernier indice peut renvoyer vers un humain (« Va demander à un Manta… »).
4. Si le projet a besoin d'un visualiseur, ajoutez `monProjet.jsx` et chargez la scène 3D avec un `import()` dynamique pour ne pas alourdir le bundle. Utilisez [scenePalette.js](scenePalette.js) pour que les couleurs suivent le thème.
5. Déclarez le projet dans IdEpitech (`frontend/src/datas/guidedProjets.jsx`). Ce changement est une PR séparée sur [La-GM-de-Tek/IdEpitech](https://github.com/La-GM-de-Tek/IdEpitech), qui met aussi à jour le commit du sous-module.

## Ajouter une piste avancée

Un projet à étapes peut proposer une piste avancée, pour les élèves qui vont plus vite. Elle se débloque quand toutes les étapes et tous les bonus de la piste principale sont validés : l'IDE affiche une popup de félicitations, puis un bouton **Principale / Avancée** à côté des étapes. L'élève garde son code : seuls le sujet, les étapes, les indices et la vérification changent.

Rien à coder côté IDE : ajoutez un champ `advanced` au projet dans `frontend/src/datas/guidedProjets.jsx`.

```js
{
  id: "mon-projet",
  // ... la piste principale, inchangée
  steps: stepsMonProjet,
  advanced: {
    subject: MonProjetAvanceSubject, // PDF de la piste avancée
    steps: stepsMonProjetAvance, // mêmes règles que steps (check, bonus, hints...)
    afterCode: "_verifier_avance()", // optionnel, remplace afterCode
    starterCode: "# ----- Piste avancée -----\n", // optionnel, ajouté une fois à la fin du code
    pitch: "Une phrase qui donne envie d'y aller.", // texte de la popup
  },
}
```

- Les autres champs du projet peuvent aussi être remplacés dans `advanced` (`beforeCode`, `component`...). Sans `hints`, les indices sont ceux des étapes avancées.
- La progression avancée est enregistrée sous l'id `mon-projet-avance`. Le code, lui, reste celui de `mon-projet`.
- La piste avancée part d'une solution complète de la piste principale : sa vérification ne doit tester que les nouvelles étapes, et ne pas faire échouer les anciennes.

[sautLutin/](sautLutin/) en est un exemple complet (`sautLutinAvance.md`, `verif_avance.py`, `stepsSautLutinAvance` dans `values.js`).

## Avant d'ouvrir la PR

- [ ] Une solution correcte passe le projet, une solution fausse échoue.
- [ ] Le niveau « gold » (s'il existe) n'est accordé que pour la bonne raison.
- [ ] `npm run lint` et `npm run build` passent dans `IdEpitech/frontend`.
- [ ] L'énoncé `.md` et le `.pdf` disent la même chose.
- [ ] Si le projet a une piste avancée : elle se valide étape par étape en partant d'une solution complète de la piste principale.
- [ ] Le visualiseur reste lisible en thème clair et en thème sombre.

## Commits

Les messages suivent [Conventional Commits](https://www.conventionalcommits.org/fr/) :

```text
feat: add feu-tricolore project
fix: wrong expected output in hyrule-attack
docs: clarify level 3 of fil-dariane
```

## Licence

En contribuant, vous acceptez que votre contribution soit publiée sous [licence MIT](LICENSE.md).
