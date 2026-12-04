# Sujet : Le Saut du Lutin, piste avancée

## Introduction

Ton jeu est complet, bonus compris : bravo ! Mais au Pôle Nord, on raconte que le grand sapin cache des branches piégées, et que des **bonshommes de neige maléfiques** rôdent tout en haut. Le concours des lutins promet d'être plus dur que prévu...

Dans cette piste avancée, tu vas ajouter à ton jeu ce qui fait un vrai jeu d'arcade : une **parade** à déclencher au bon moment, des **branches spéciales** et des **ennemis**. Pour les écrire, tu vas apprendre la programmation orientée objet : les **classes**, les **objets** et l'**héritage**.

> Ton code est conservé : tu pars du jeu que tu as déjà écrit, et tu le transformes petit à petit.

La piste avancée compte **5 étapes**, puis **2 bonus**. Comme avant, ton jeu change après chaque étape : joue après chaque Exécuter pour voir ce qui est nouveau.

À la fin, ton jeu ressemblera à ça :

![](assets/avance-jeu.jpg)

## Ce qui change

### Deux pistes, un seul code

En haut, à côté des pastilles des étapes, le bouton **Principale / Avancée** passe d'une piste à l'autre. Ton code est le même dans les deux pistes. Dans la piste avancée :

- l'onglet **SUJET** affiche ce sujet, et les pastilles montrent les étapes avancées ;
- la vérification ne teste que les étapes de la piste avancée ;
- le bouton **Indices** donne des indices pour les étapes avancées.

Tout en bas de ton code, de nouveaux commentaires indiquent où écrire chaque étape.

### Le jeu appelle aussi des méthodes

Jusqu'ici, le jeu appelait tes **fonctions**. Dans la piste avancée, les branches et les ennemis deviennent des **objets**, et le jeu appelle leurs **méthodes** :

| Quand ? | Le jeu appelle... | Écrite dans... |
| --- | --- | --- |
| tu appuies sur Espace | `parade(images, vitesse_y)` | une fonction |
| il faut une nouvelle branche | `nouvelle_branche(y_derniere)` | une fonction |
| juste après, sur cette branche | `nouvel_ennemi(y)` | une fonction |
| à chaque image, pour chaque objet | `avancer()` | chaque classe |
| le lutin tombe | `atterrit(x, y_avant, y_apres)` | la classe `Branche` |
| le lutin atterrit | `rebond()` | la classe `Branche` |
| le lutin croise un bonhomme | `ecrase(...)`, `touche(x, y)` | la classe `BonhommeDeNeige` |

Les autres fonctions de la piste principale (`gravite`, `deplacer` ou `glisser`, `traverser`, `est_tombe`, `calculer_score`) restent utilisées comme avant.

> Le jeu reconnaît tes classes, tes méthodes et tes attributs à leur nom : écris-les exactement comme dans ce sujet, majuscules comprises.

## Étape 1 : La parade

**Tu vas apprendre :** à régler une fenêtre de temps, le cœur des jeux « au bon moment ».

Quand le joueur appuie sur **Espace**, le jeu appelle `parade(images, vitesse_y)` :

- `images` est le nombre d'images depuis le dernier rebond : 0 au moment où le lutin rebondit, puis 1, 2, 3...
- `vitesse_y` est la vitesse actuelle du lutin.

La fonction renvoie la nouvelle vitesse. Si elle est **plus grande** que `vitesse_y`, la parade est réussie : le jeu se fige une fraction de seconde, l'écran flashe, et le lutin bondit bien plus haut. Si le joueur appuie trop tard, la fonction renvoie `vitesse_y` sans la changer : il ne se passe rien.

![](assets/parade.png)

| Appel | Renvoie | Pourquoi |
| --- | --- | --- |
| `parade(0, 15)` | `23` | Espace pile au rebond |
| `parade(2, 13)` | `21` | encore dans la fenêtre |
| `parade(5, 10)` | `10` | trop tard : rien ne change |

Ta fenêtre doit être courte, comme dans un vrai jeu d'action : `images <= 2` au plus, soit 3 images (50 millisecondes). C'est peu, mais le jeu garde ton appui quelques images : en appuyant un tout petit peu avant d'atterrir, le joueur a en tout environ 130 millisecondes pour réagir. Ajoute la poussée à `vitesse_y` plutôt que de renvoyer un nombre fixe : après un trampoline (étape 3), le lutin rebondit plus vite, et la parade doit le pousser encore plus fort.

> Pas de triche : le jeu n'accepte qu'une parade par saut, et un appui raté bloque Espace pendant un tiers de seconde. Marteler la touche ne marche donc pas !

![](assets/parade-jeu.jpg)

## Étape 2 : La classe Branche

**Tu vas apprendre :** les classes, les objets, `self` et les méthodes.

Une **classe** est un moule à objets. Elle décrit ce que chaque objet **sait** (ses **attributs**) et ce qu'il **sait faire** (ses **méthodes**). La méthode `__init__` est appelée quand on crée un objet : elle range ses attributs dans `self`, qui désigne l'objet lui-même.

```python
class Cadeau:
    def __init__(self, nom, poids):
        self.nom = nom
        self.poids = poids
        self.ouvert = False

    def ouvrir(self):
        self.ouvert = True
        return "Un " + self.nom + " !"

velo = Cadeau("vélo", 12)
print(velo.poids)
print(velo.ouvrir())
```

Ce code affiche `12`, puis `Un vélo !`. Chaque méthode reçoit `self` en premier paramètre, mais on ne le donne pas à l'appel : Python s'en charge.

Crée la classe `Branche` :

| Élément | Ce qu'il fait |
| --- | --- |
| `__init__(self, x, y)` | range `x` et `y`, plus `self.largeur = 70` et `self.solide = True` |
| `atterrit(self, x, y_avant, y_apres)` | ta fonction `atterrit`, avec `self.x`, `self.y` et `self.largeur / 2` au lieu de `branche_x`, `branche_y` et 35 ; `False` si la branche n'est pas solide |
| `rebond(self)` | renvoie la force du rebond : 15 |
| `avancer(self)` | appelée à chaque image ; une branche normale ne fait rien : écris juste `pass` |

Puis, dans `nouvelle_branche`, remplace `return x, y` par `return Branche(x, y)`. Le jeu utilise alors les méthodes de tes branches : ta fonction `atterrit` ne sert plus. Rien ne change à l'écran, et c'est normal : ton jeu est juste écrit autrement.

## Étape 3 : Branches fragiles et trampolines

**Tu vas apprendre :** l'héritage, réécrire une méthode, et `super()`.

Une **classe fille** hérite de tout ce que sait faire sa classe mère : tu n'écris que ce qui change. Pour appeler la version de la classe mère d'une méthode, on utilise `super()` :

```python
class CadeauPiege(Cadeau):
    def ouvrir(self):
        message = super().ouvrir()
        return message + " Et un diable sort de la boîte !"
```

`CadeauPiege("vélo", 12).ouvrir()` renvoie `Un vélo ! Et un diable sort de la boîte !`. `CadeauPiege` n'a pas de `__init__` : il utilise celui de `Cadeau`.

![](assets/classes.png)

Crée deux classes filles de `Branche` :

- `BrancheFragile` : elle se casse au premier rebond. Sa méthode `rebond` met `self.solide` à `False`, puis renvoie la force normale avec `super().rebond()`. Une fois cassée, ta méthode `atterrit` la laisse passer. Dans le jeu, elle est en glace.
- `BrancheTrampoline` : sa méthode `rebond` renvoie 25. Dans le jeu, c'est un paquet cadeau.

Enfin, dans `nouvelle_branche`, tire au hasard le type de chaque branche, par exemple avec `random.randint(1, 10)` : 1 chance sur 10 pour une fragile, 1 sur 10 pour un trampoline, sinon une branche normale.

## Étape 4 : Branches mobiles et éphémères

**Tu vas apprendre :** un objet dont l'état change à chaque image.

Le jeu appelle `avancer()` à chaque image, pour chaque branche. C'est là que tes nouvelles branches vont bouger et compter le temps.

`BrancheMobile` glisse de gauche à droite :

- dans son `__init__`, appelle d'abord `super().__init__(x, y)` pour créer `x`, `y`, `largeur` et `solide`, puis ajoute `self.vitesse = 2` ;
- dans `avancer`, ajoute `self.vitesse` à `self.x`. Quand la branche touche un bord de l'écran (son bord gauche, `self.x - self.largeur / 2`, passe sous 0, ou son bord droit dépasse 360), inverse sa vitesse.

`BrancheEphemere` disparaît 2 secondes après le premier rebond. Elle utilise un compte à rebours, `self.minuteur` :

| Valeur du minuteur | Ce que ça veut dire |
| --- | --- |
| `-1` | personne n'a encore sauté dessus (valeur de départ) |
| plus grand que 0 | elle va bientôt disparaître : le jeu la fait clignoter |
| `0` | elle a disparu : `self.solide` vaut `False` |

Dans `rebond`, lance le compte à rebours s'il n'a pas commencé (120 images, 2 secondes), puis renvoie la force normale. Dans `avancer`, enlève 1 au minuteur s'il est plus grand que 0, et quand il arrive à 0, la branche n'est plus solide.

Ajoute ces deux types au tirage de `nouvelle_branche`.

## Étape 5 : Les bonshommes de neige

**Tu vas apprendre :** les collisions entre deux boîtes.

Des bonshommes de neige gardent le haut du sapin. Le lutin en écrase un en lui sautant sur la tête, et rebondit dessus. Mais s'il le touche autrement, la partie est perdue !

Pour savoir si deux objets se touchent, les jeux les entourent de **boîtes** :

![](assets/collisions.png)

Le lutin est une boîte de 20 pixels de large et 50 de haut, posée sur ses pieds en `(x, y)`. Le bonhomme est une boîte de 40 sur 50, centrée sur `(self.x, self.y)`. Deux boîtes se touchent si elles se chevauchent **à la fois** de gauche à droite et de bas en haut. De gauche à droite, leurs milieux doivent être à moins de 10 + 20 = 30 pixels : `abs(x - self.x) < 30`. À toi de trouver la condition de bas en haut !

Crée la classe `BonhommeDeNeige` :

| Élément | Ce qu'il fait |
| --- | --- |
| `__init__(self, x, y)` | range la position de son centre |
| `avancer(self)` | le fait glisser de gauche à droite, et changer de sens près des bords (avant 30 et après 330) |
| `touche(self, x, y)` | `True` si la boîte du lutin, aux pieds en `(x, y)`, chevauche celle du bonhomme |
| `ecrase(self, x, y_avant, y_apres)` | `True` si les pieds du lutin traversent le haut du bonhomme (`self.y + 25`) en descendant, à moins de 30 pixels de son milieu. Le jeu la teste avant `touche` |

Puis écris `nouvel_ennemi(y)`. Le jeu l'appelle après chaque nouvelle branche, avec `y` sa hauteur ; elle renvoie un `BonhommeDeNeige`, ou `None` pour ne pas en créer. Pour que le jeu reste jouable : aucun bonhomme sous 600 pixels de haut (le lutin le toucherait dès le départ), pas trop souvent (une branche sur 12, par exemple), avec `x` entre 40 et 320 et `y` juste au-dessus de la branche, comme `y + 40`.

## Bonus 1 : Un sapin de plus en plus dur

Pour l'instant, ton sapin est aussi dur en bas qu'en haut. Dans ce bonus, plus le lutin monte, plus `nouvelle_branche` crée de branches spéciales, et plus `nouvel_ennemi` crée de bonshommes de neige.

Calcule une **chance**, en pourcentage, qui grandit avec la hauteur, puis compare-la à un nombre tiré entre 1 et 100 :

```python
chance = min(60, 5 + y_derniere / 150)
if random.randint(1, 100) <= chance:
    ...
```

`min(60, ...)` empêche la chance de dépasser 60 % : il faut toujours des branches normales pour respirer. Une astuce pour choisir le type de branche : une classe est une valeur comme une autre. On peut la ranger dans une liste, la tirer au hasard, puis l'appeler pour créer un objet :

```python
sorte = random.choice([BrancheFragile, BrancheTrampoline])
branche = sorte(x, y)
```

Fais de même dans `nouvel_ennemi` : quelques bonshommes vers 2000 pixels, beaucoup plus vers 8000.

## Bonus 2 : Renvoyer les boules de neige

Les bonshommes de neige se défendent : ils lancent des boules de neige sur le lutin. Mais le lutin a de bons réflexes : quand une boule arrive, **Espace** la renvoie à l'envoyeur ! Le jeu se fige, comme pour une parade, et la boule repart droit sur le bonhomme qui l'a lancée.

Crée la classe `BouleDeNeige` :

| Élément | Ce qu'il fait |
| --- | --- |
| `__init__(self, x, y, vx, vy)` | range sa position et sa vitesse, `self.vx` et `self.vy` |
| `avancer(self)` | ajoute `vx` à `x`, et `vy` à `y` |
| `touche(self, x, y)` | `True` si la boule touche la boîte du lutin. La boule fait 12 pixels de large : `abs(self.x - x) < 16 and y - 6 < self.y < y + 56` |
| `renvoyer(self)` | inverse sa vitesse, et l'accélère un peu : `self.vx = -self.vx * 1.5`, de même pour `vy` |

Puis ajoute une méthode `lancer(self, x, y)` à `BonhommeDeNeige`. Le jeu l'appelle à chaque image, quand le bonhomme est à l'écran, avec la position du lutin. Elle renvoie une `BouleDeNeige`, ou `None` la plupart du temps :

- pour ne pas lancer à chaque image, compte les images avec un attribut, par exemple `self.attente = 90` dans `__init__`. Dans `lancer`, enlève 1, et ne lance une boule que quand le compteur arrive à 0, avant de le remettre à 120 ;
- pour viser, calcule la direction du bonhomme vers le lutin : `dx = x - self.x` et `dy = y + 25 - self.y`. Divise-la par sa longueur, `math.hypot(dx, dy)`, pour obtenir une direction de longueur 1, puis multiplie par la vitesse de la boule, par exemple 4.

> `math.hypot(dx, dy)` calcule la longueur du trait qui va de (0, 0) à (dx, dy), avec le théorème de Pythagore. N'oublie pas `import math` en haut de ton code.

## Pour aller plus loin

- **La parade parfaite :** dans `parade`, donne une poussée encore plus forte quand `images` vaut 0.
- **Les combos :** compte les parades réussies d'affilée dans une variable globale, et augmente la poussée à chaque parade.
- **Un boss :** un `Krampus`, classe fille de `BonhommeDeNeige`, qui apparaît vers 10 000 pixels, bouge plus vite et lance trois boules à la fois.
- **Tes propres branches :** invente une nouvelle classe fille de `Branche`, comme une branche qui monte et descend. Le jeu la dessinera comme une branche normale.

> Va montrer ton jeu à un Manta : il voudra sûrement battre ton record !
