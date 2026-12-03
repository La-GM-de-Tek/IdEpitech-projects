# Sujet : Le Saut du Lutin

## Introduction

C'est bientôt Noël, et au Pôle Nord les lutins préparent leur grand concours : **qui grimpera le plus haut dans le grand sapin ?** Pour s'entraîner, ils ont besoin d'un jeu vidéo. Le dessin est prêt, la neige tombe, les boules brillent... mais le jeu ne sait encore rien faire. Le lutin ne saute pas, ne bouge pas, et les branches sont toutes alignées.

C'est toi qui vas écrire **toutes les règles du jeu** : la gravité, les déplacements, les rebonds sur les branches, la place des branches, le score et la chute.

> Le but du projet est de programmer, en Python, ton propre jeu de plateformes de Noël, et d'y jouer à la fin de la journée.

Le projet est découpé en **7 étapes**, puis **2 bonus** pour ceux qui vont vite. Après chaque étape, ton jeu s'améliore : tu peux y jouer tout de suite pour voir ce qui a changé.

À la fin, ton jeu ressemblera à ça :

![](assets/jeu.jpg)

## Comment ça marche

### L'éditeur et le jeu

![](assets/ide.jpg)

- À gauche, ton code. Il contient déjà toutes les fonctions du jeu, mais elles ne font presque rien : à toi de les compléter, étape par étape.
- Clique sur **Exécuter**, en haut à droite. L'IDE vérifie ton code, puis lance ton jeu dans l'onglet **CONSOLE**.
- Clique sur le jeu, puis joue avec les flèches gauche et droite (ou les touches Q et D). **Espace** relance une partie.
- En haut, les pastilles numérotées montrent ta progression : une étape réussie se transforme en coche.

### Le jeu appelle tes fonctions

Le jeu affiche **60 images par seconde**. À chaque image, il pose des questions à tes fonctions pour savoir ce qui se passe :

| Ordre | Le jeu demande... | Ta fonction |
| --- | --- | --- |
| 1 | la nouvelle vitesse du lutin | `gravite` |
| 2 | sa nouvelle position | `deplacer` |
| 3 | s'il est sorti de l'écran | `traverser` |
| 4 | s'il atterrit sur une branche | `atterrit` |
| 5 | le nouveau score | `calculer_score` |
| 6 | où mettre les nouvelles branches | `nouvelle_branche` |
| 7 | s'il est tombé | `est_tombe` |

Tu n'as jamais besoin d'appeler tes fonctions toi-même : le jeu s'en charge. Ton travail, c'est d'écrire **ce que chaque fonction renvoie**.

### Les repères

![](assets/reperes.png)

- `x` est la position de gauche à droite : 0 tout à gauche, 360 tout à droite.
- `y` est la hauteur, en pixels. Elle **grandit vers le haut** : le sol est à 0, et plus le lutin grimpe, plus `y` est grand.
- La position du lutin, c'est celle de **ses pieds**.
- Quand le lutin grimpe, l'écran monte avec lui : la hauteur du bas de l'écran, `bas_ecran`, augmente.

### Lire la vérification

Après chaque clic sur **Exécuter**, le panneau **VÉRIFICATION**, à droite du jeu, passe en revue tes fonctions :

- une ligne avec une **coche verte** : cette étape marche ;
- une ligne avec un **sablier** : tu ne l'as pas encore commencée ;
- une ligne avec une **croix rouge** : il y a un souci. Le message te montre un exemple qui ne marche pas, et ce qu'il faudrait renvoyer.

Si Python ne comprend pas ton code, le jeu affiche une carte **ERREUR PYTHON** avec le numéro de la ligne et un conseil. Pendant que tu joues, des bulles jaunes te disent aussi quelle fonction compléter ensuite.

> Bloqué ? Le bouton Indices, en bas à droite, donne jusqu'à 3 indices par étape, du plus vague au plus précis. Et un Manta est toujours là pour t'aider !

## Étape 1 : Habille ton lutin

**Tu vas apprendre :** les variables et les textes.

Pour l'instant, ton lutin est tout gris et il n'a pas de nom. Il est temps de l'habiller !

Une **variable** est une boîte qui porte un nom, et dans laquelle on range une valeur. On la crée avec `=` : le nom à gauche, la valeur à droite. Un texte s'écrit toujours **entre guillemets** :

```python
age = 12
prenom = "Lina"
```

Sous le commentaire de l'étape 1, crée ces trois variables :

| Variable | Ce qu'elle contient | Exemple |
| --- | --- | --- |
| `NOM` | le prénom de ton lutin | `"Pépin"` |
| `BONNET` | la couleur de son bonnet | `"rouge"` |
| `TUNIQUE` | la couleur de sa tunique | `"vert"` |

Les couleurs possibles sont : rouge, vert, bleu, jaune, orange, violet, rose, blanc, noir, gris, marron, turquoise et or.

![](assets/habits.jpg)

> Attention aux majuscules : pour Python, `NOM` et `nom` sont deux variables différentes. Écris-les exactement comme dans le tableau.

## Étape 2 : La gravité

**Tu vas apprendre :** les fonctions et `return`.

Une **fonction** reçoit des valeurs, ses **paramètres**, et **renvoie** un résultat avec `return`. Par exemple, cette fonction renvoie le double du nombre qu'elle reçoit : `double(4)` renvoie `8`.

```python
def double(nombre):
    return nombre * 2
```

À chaque image, le lutin monte de `vitesse_y` pixels (ou descend, si `vitesse_y` est négative). Quand il rebondit, sa vitesse vaut 15. Mais la **gravité** le freine : à chaque image, sa vitesse diminue un peu, jusqu'à devenir négative, et il retombe.

Complète `gravite(vitesse_y)` : elle reçoit la vitesse actuelle et renvoie la nouvelle vitesse, un peu plus petite.

![](assets/gravite.png)

| Appel | Renvoie (en enlevant 1) |
| --- | --- |
| `gravite(15)` | `14` |
| `gravite(0)` | `-1` |
| `gravite(-4)` | `-5` |

Dans le jeu, ton lutin saute enfin sur la neige ! La vérification t'indique la **hauteur de son saut** : retiens-la, elle te servira à l'étape 5.

> Change le nombre que tu enlèves : 0.5 rend ton lutin léger comme un flocon, 2 le rend lourd comme un sac de cadeaux.

## Étape 3 : Gauche, droite

**Tu vas apprendre :** les conditions `if`, `elif`, `else` et la comparaison `==`.

Une **condition** permet de faire quelque chose seulement dans certains cas. Le code sous le `if` est **décalé** : il ne s'exécute que si la condition est vraie.

```python
def habit(meteo):
    if meteo == "neige":
        return "bonnet"
    elif meteo == "soleil":
        return "casquette"
    return "rien"
```

Complète `deplacer(x, touche)`. Le paramètre `touche` vaut `"gauche"`, `"droite"` ou `"aucune"`. La fonction renvoie la nouvelle position du lutin : plus petite vers la gauche, plus grande vers la droite, et la même sans touche.

| Appel | Renvoie (en avançant de 7) |
| --- | --- |
| `deplacer(180, "gauche")` | `173` |
| `deplacer(180, "droite")` | `187` |
| `deplacer(180, "aucune")` | `180` |

Fais avancer ton lutin d'**environ 7 pixels** par image : moins vite, il aura du mal à atteindre les branches éloignées.

> Ne confonds pas `=` et `==` : `=` range une valeur dans une variable, `==` compare deux valeurs.

## Étape 4 : Atterrir sur les branches

**Tu vas apprendre :** relier deux conditions avec `and`, et renvoyer `True` ou `False`.

Pour l'instant, ton lutin passe à travers les branches comme un fantôme. À chaque image, le jeu appelle `atterrit` pour chaque branche, avec ces paramètres :

| Paramètre | Ce que c'est |
| --- | --- |
| `x` | la position du lutin |
| `y_avant` | la hauteur de ses pieds avant cette image |
| `y_apres` | la hauteur de ses pieds après cette image |
| `branche_x` | le milieu de la branche |
| `branche_y` | la hauteur de la branche |

La fonction renvoie `True` si le lutin atterrit sur la branche, et `False` sinon. Il atterrit si **deux choses sont vraies en même temps** :

1. Il est au-dessus de la branche. Une branche fait 70 pixels de large : elle va de `branche_x - 35` à `branche_x + 35`.
2. Ses pieds viennent de traverser la branche **en descendant** : `y_avant` est au-dessus de `branche_y` (ou dessus), et `y_apres` est en dessous (ou dessus).

![](assets/atterrit.png)

Pour vérifier qu'une valeur est entre deux autres, Python accepte `a <= b <= c`. Et pour relier deux conditions qui doivent être vraies toutes les deux, on utilise `and` :

```python
def peut_jouer(age, prenom):
    if 8 <= age <= 12 and prenom == "Lina":
        return True
    return False
```

Quand `atterrit` renvoie `True`, le jeu fait rebondir le lutin : sa vitesse repasse à 15. Pour l'instant, toutes les branches sont alignées : ton lutin grimpe tout seul, comme dans un ascenseur !

> Le sol, lui, est toujours solide : le jeu s'en occupe pour toi.

## Étape 5 : Des branches au hasard

**Tu vas apprendre :** le hasard avec `random`, et renvoyer deux valeurs.

Un jeu où toutes les branches sont alignées, c'est un peu trop facile... Chaque fois qu'il faut une nouvelle branche en haut de l'écran, le jeu appelle `nouvelle_branche(y_derniere)`. Le paramètre `y_derniere` est la hauteur de la branche la plus haute. La fonction renvoie la position `x, y` de la branche suivante.

Le module `random` sait tirer des nombres au hasard. Il est déjà importé tout en haut de ton code :

```python
de = random.randint(1, 6)
print(de)
```

`random.randint(1, 6)` donne un nombre entier au hasard entre 1 et 6, comme un dé. Pour placer ta branche :

- `x` : n'importe où, sans que la branche dépasse de l'écran, donc entre 35 et 325 ;
- `y` : un peu au-dessus de `y_derniere`, par exemple entre 30 et 80 pixels plus haut ;
- termine par `return x, y` pour renvoyer les deux valeurs.

![](assets/branches.jpg)

> L'écart entre deux branches doit rester plus petit que la hauteur du saut de ton lutin (celle qu'affiche la vérification de l'étape 2). Sinon, certaines branches seront impossibles à atteindre !

## Étape 6 : De l'autre côté

**Tu vas apprendre :** enchaîner plusieurs `if`.

Avec des branches au hasard, certaines sont bien loin... et ton lutin se cogne contre les bords de l'écran. Dans ton jeu, comme dans les jeux d'arcade, il va **traverser les bords** : s'il sort à droite, il réapparaît à gauche, et inversement.

![](assets/traverser.png)

Complète `traverser(x)` : elle reçoit la position du lutin, et renvoie la position corrigée.

| Appel | Renvoie |
| --- | --- |
| `traverser(100)` | `100` (dans l'écran, rien ne change) |
| `traverser(364)` | `4` (sorti à droite) |
| `traverser(-4)` | `356` (sorti à gauche) |

Grâce à cette étape, aucune branche n'est jamais à plus d'un demi-écran de ton lutin.

## Étape 7 : La chute et le score

**Tu vas apprendre :** renvoyer le résultat d'une comparaison, et garder un maximum.

Ton jeu a encore deux défauts : la partie ne s'arrête jamais, même quand le lutin tombe, et le score reste à 0. Il te reste deux fonctions à compléter.

`est_tombe(y, bas_ecran)` renvoie `True` si les pieds du lutin sont plus bas que le bas de l'écran, et `False` sinon. Une comparaison vaut déjà `True` ou `False` : `print(3 < 5)` affiche `True`. Tu peux donc écrire `return` suivi directement d'une comparaison.

`calculer_score(score, y)` renvoie le nouveau score : **la plus grande hauteur atteinte** par le lutin. Si le lutin est plus haut que le score actuel, le score devient sa hauteur. Sinon, il ne change pas : quand le lutin redescend, le score ne baisse pas.

| Appel | Renvoie |
| --- | --- |
| `est_tombe(-100, 0)` | `True` |
| `est_tombe(50, 0)` | `False` |
| `calculer_score(0, 120)` | `120` |
| `calculer_score(300, 120)` | `300` |

> Bravo, ton jeu est complet ! Défie tes voisins : qui aura le meilleur record ?

## Bonus 1 : Prendre de l'élan

Ton lutin démarre et s'arrête d'un coup, comme un robot. Dans les bonus, il va prendre de l'élan et glisser sur la neige.

Sous toutes tes fonctions, crée une nouvelle fonction `glisser(vitesse_x, touche)`. Dès qu'elle existe, le jeu l'utilise à la place de `deplacer` : au lieu de renvoyer une position, elle renvoie la **vitesse** du lutin de gauche à droite. Le jeu fait ensuite `x = x + vitesse_x` pour toi.

- Avec la touche `"droite"`, la vitesse augmente de 1.
- Avec la touche `"gauche"`, elle diminue de 1.
- Elle ne doit jamais dépasser 8, ni descendre sous -8.

| Appel | Renvoie |
| --- | --- |
| `glisser(0, "droite")` | `1` |
| `glisser(5, "droite")` | `6` |
| `glisser(8, "droite")` | `8` (vitesse maximale) |
| `glisser(-3, "droite")` | `-2` |

Pour empêcher une valeur de dépasser une limite, on la remet à la limite quand elle la dépasse :

```python
if vies > 3:
    vies = 3
```

> Quand tu lâches les flèches, ton lutin glisse maintenant sans jamais s'arrêter, comme sur de la glace. C'est normal : c'est le bonus 2 !

## Bonus 2 : Freiner en douceur

Quand `touche` vaut `"aucune"`, le lutin doit **ralentir petit à petit**. L'astuce : multiplier la vitesse par un nombre entre 0 et 1, par exemple 0.8. Elle diminue à chaque image sans jamais changer de sens : 6, puis 4.8, puis 3.84...

| Appel | Renvoie |
| --- | --- |
| `glisser(6, "aucune")` | `4.8` |
| `glisser(-6, "aucune")` | `-4.8` |
| `glisser(0, "aucune")` | `0` |

> Si ton lutin devient difficile à diriger, accélère plus fort (1.5 au lieu de 1) ou freine plus fort (0.7 au lieu de 0.8). Essaie plusieurs réglages et garde celui que tu préfères !

## Pour aller plus loin

- **Un jeu de plus en plus dur :** dans `nouvelle_branche`, utilise `y_derniere` pour écarter les branches quand le lutin monte. Par exemple, au-dessus de 3000 pixels, tire l'écart entre 50 et 95. Il doit toujours rester plus petit que la hauteur du saut !
- **Espionne ton jeu :** ajoute un `print()` dans une de tes fonctions, par exemple `print(x)` dans `deplacer`. Ce qu'il affiche apparaît à droite du jeu, dans le cadre **TES PRINT() PENDANT LE JEU**.
- **Change les réglages :** une gravité plus faible, un lutin plus rapide, des branches plus serrées... Chaque nombre de ton code change la façon de jouer.
- **Organise un tournoi :** qui fait le meilleur record de la salle ?

> Va montrer ton jeu et ton record à un Manta !

## Mémo Python

| Je veux... | J'écris |
| --- | --- |
| ranger une valeur | `vies = 3` |
| écrire un texte | `"bonjour"` (entre guillemets) |
| créer une fonction | `def nom(parametre):` puis le code décalé en dessous |
| renvoyer un résultat | `return resultat` |
| tester une condition | `if x < 0:` puis `elif ...:` puis `else:` |
| comparer | `==` égal, `!=` différent, `<`, `>`, `<=`, `>=` |
| relier deux conditions | `and` (les deux vraies), `or` (au moins une vraie) |
| tirer au hasard | `random.randint(1, 6)` |
| renvoyer deux valeurs | `return x, y` |
| afficher une valeur | `print(x)` |

Les erreurs les plus fréquentes :

- oublier les deux-points `:` à la fin d'une ligne `def`, `if`, `elif` ou `else` ;
- oublier de décaler le code sous un `def` ou un `if` ;
- oublier les guillemets autour d'un texte ;
- écrire `=` au lieu de `==` dans une condition ;
- mettre un `return` dans un `if` alors qu'il doit être après, à la hauteur du `if`.
