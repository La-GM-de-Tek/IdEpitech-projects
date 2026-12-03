import commun from "./commun.py?raw";
import verif from "./verif.py?raw";

export const beforeSautLutin = commun + verif;

export const afterSautLutin = "_saut_verifier()";

export const explanationSautLutin = `import random


# Étape 1 : habille ton lutin avec NOM, BONNET et TUNIQUE



# Étape 2 : la gravité
def gravite(vitesse_y):
    return vitesse_y


# Étape 3 : gauche, droite
def deplacer(x, touche):
    return x


# Étape 4 : atterrir sur les branches
def atterrit(x, y_avant, y_apres, branche_x, branche_y):
    return False


# Étape 5 : des branches au hasard
def nouvelle_branche(y_derniere):
    return 180, y_derniere + 60


# Étape 6 : de l'autre côté
def traverser(x):
    return x


# Étape 7 : la chute et le score
def est_tombe(y, bas_ecran):
    return False


def calculer_score(score, y):
    return score
`;

const MARQUEUR = "__SAUT__";

function valide(out, id) {
  const ligne = out.split("\n").findLast((texte) => texte.startsWith(MARQUEUR));
  if (!ligne) return false;
  try {
    return JSON.parse(ligne.slice(MARQUEUR.length))[id] === true;
  } catch {
    return false;
  }
}

export const stepsSautLutin = [
  {
    id: "habits",
    title: "Habille ton lutin",
    goal: "Crée les variables NOM, BONNET et TUNIQUE : ton lutin prend un prénom et des couleurs.",
    hints: [
      "Une variable, c'est une boîte qui porte un nom et dans laquelle on range une valeur. On la crée avec = : le nom à gauche, la valeur à droite.",
      "Un texte s'écrit toujours entre guillemets : NOM = \"Pépin\". Sans guillemets, Python cherche une variable qui s'appelle Pépin, et ne la trouve pas.",
      'Écris ces trois lignes sous le commentaire de l\'étape 1 : NOM = "Pépin", BONNET = "rouge" et TUNIQUE = "vert". Change ensuite les valeurs à ton goût.',
    ],
    check: (out) => valide(out, "habits"),
  },
  {
    id: "gravite",
    title: "La gravité",
    goal: "Complète gravite pour que la vitesse du lutin diminue un peu à chaque image : il saute et retombe.",
    hints: [
      "La gravité ne déplace pas le lutin directement : elle change sa vitesse. À chaque image, sa vitesse vers le haut diminue un tout petit peu, jusqu'à devenir négative : il retombe.",
      "Ta fonction reçoit la vitesse actuelle dans vitesse_y. Calcule une vitesse un peu plus petite, et renvoie-la avec return.",
      "Essaie return vitesse_y - 1. Change ensuite le 1 pour voir : 0.5 rend le lutin léger, 2 le rend lourd.",
    ],
    check: (out) => valide(out, "gravite"),
  },
  {
    id: "deplacer",
    title: "Gauche, droite",
    goal: "Complète deplacer pour que la flèche gauche emmène le lutin à gauche, et la flèche droite à droite.",
    hints: [
      "x augmente quand le lutin va vers la droite, et diminue quand il va vers la gauche. Sans touche, x ne change pas.",
      'Teste la touche avec if : if touche == "gauche": … puis elif touche == "droite": …',
      "Dans le if, écris x = x - 7 ; dans le elif, x = x + 7. Termine par return x, aligné avec le if et pas à l'intérieur.",
    ],
    check: (out) => valide(out, "deplacer"),
  },
  {
    id: "atterrit",
    title: "Atterrir",
    goal: "Complète atterrit pour que le lutin rebondisse quand il tombe sur une branche, au lieu de passer à travers.",
    hints: [
      "Le lutin atterrit si deux choses sont vraies en même temps : il est au-dessus de la branche (entre son bord gauche et son bord droit), et ses pieds viennent de traverser la branche en descendant.",
      "La branche va de branche_x - 35 à branche_x + 35. En Python : branche_x - 35 <= x <= branche_x + 35. Ses pieds traversent la branche en descendant si : y_apres <= branche_y <= y_avant.",
      "Écris un seul if avec les deux conditions reliées par and, et return True dedans. Après le if, à la même hauteur que lui, écris return False.",
    ],
    check: (out) => valide(out, "atterrit"),
  },
  {
    id: "branches",
    title: "Des branches au hasard",
    goal: "Complète nouvelle_branche pour placer chaque nouvelle branche au hasard, un peu au-dessus de la précédente.",
    hints: [
      "random.randint(a, b) tire un nombre entier au hasard entre a et b. Par exemple, random.randint(1, 6) lance un dé.",
      "x doit être sur l'écran sans que la branche dépasse : entre 35 et 325. y doit être un peu plus haut que y_derniere, mais pas plus haut que le saut de ton lutin.",
      "x = random.randint(35, 325), puis y = y_derniere + random.randint(30, 80), et enfin return x, y.",
    ],
    check: (out) => valide(out, "branches"),
  },
  {
    id: "traverser",
    title: "De l'autre côté",
    goal: "Complète traverser : quand le lutin sort de l'écran par un côté, il réapparaît de l'autre côté.",
    hints: [
      "Si x devient plus petit que 0, le lutin est sorti à gauche : il doit réapparaître à droite, près de 360. Et s'il dépasse 360, il revient à gauche.",
      "Il te faut deux if : un pour x < 0, un pour x > 360. N'oublie pas return x à la fin, en dehors des if.",
      "if x < 0: x = x + 360, puis if x > 360: x = x - 360, puis return x.",
    ],
    check: (out) => valide(out, "traverser"),
  },
  {
    id: "fin",
    title: "La chute et le score",
    goal: "Complète est_tombe pour que la partie s'arrête quand le lutin tombe, et calculer_score pour garder sa plus grande hauteur.",
    hints: [
      "Le lutin est tombé si ses pieds sont plus bas que le bas de l'écran. Le score, lui, est la plus grande hauteur que le lutin a atteinte.",
      "Une comparaison comme y < bas_ecran vaut déjà True ou False : tu peux la renvoyer directement avec return. Pour le score, compare y et score avec un if.",
      "est_tombe : return y < bas_ecran. calculer_score : if y > score: return y, puis return score en dehors du if.",
    ],
    check: (out) => valide(out, "fin"),
  },
  {
    id: "elan",
    title: "Prendre de l'élan",
    bonus: true,
    goal: "Crée la fonction glisser(vitesse_x, touche) : les flèches font accélérer le lutin petit à petit, jusqu'à une vitesse maximale.",
    hints: [
      "glisser ne renvoie pas une position, mais une vitesse. Le jeu fait ensuite x = x + vitesse_x pour toi, et n'utilise plus deplacer.",
      'Si touche == "droite", ajoute 1 à vitesse_x. Si touche == "gauche", enlève 1. Puis empêche vitesse_x de dépasser 8, ou d\'aller sous -8.',
      "Après ton if et ton elif : if vitesse_x > 8: vitesse_x = 8, puis if vitesse_x < -8: vitesse_x = -8, puis return vitesse_x.",
    ],
    check: (out) => valide(out, "elan"),
  },
  {
    id: "freinage",
    title: "Freiner en douceur",
    bonus: true,
    goal: "Améliore glisser : sans touche, le lutin ralentit petit à petit au lieu de glisser pour toujours.",
    hints: [
      'Quand touche vaut "aucune", la vitesse doit diminuer un peu à chaque image, sans changer de sens.',
      "Multiplier par un nombre entre 0 et 1 réduit une vitesse sans changer son sens : 6 × 0.8 = 4.8, puis 3.84, puis 3.07…",
      "Ajoute un else à ton if et ton elif : else: vitesse_x = vitesse_x * 0.8.",
    ],
    check: (out) => valide(out, "freinage"),
  },
];

export const hintsSautLutin = stepsSautLutin.flatMap((step) => step.hints);
