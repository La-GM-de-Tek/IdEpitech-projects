import commun from "./commun.py?raw";
import verif from "./verif.py?raw";
import verifAvance from "./verif_avance.py?raw";

export const beforeSautLutin = commun + verifAvance + verif;

export const afterSautLutin = "_saut_verifier()";

export const afterSautLutinAvance = "_saut_verifier_avance()";

export const starterSautLutinAvance = `# ----- Piste avancée -----


# Piste avancée, étape 1 : la parade
def parade(images, vitesse_y):
    return vitesse_y


# Piste avancée, étape 2 : la classe Branche


# Piste avancée, étape 3 : les branches fragiles et les trampolines


# Piste avancée, étape 4 : les branches mobiles et éphémères


# Piste avancée, étape 5 : les bonshommes de neige
`;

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

export const stepsSautLutinAvance = [
  {
    id: "parade",
    title: "La parade",
    goal: "Complète parade(images, vitesse_y) : si le joueur appuie sur Espace juste après un rebond, le lutin bondit beaucoup plus haut.",
    hints: [
      "images compte les images depuis le dernier rebond : 0 au moment du rebond, puis 1, 2, 3… Une parade réussie, c'est quand images est petit.",
      "La fenêtre doit être courte : si images vaut 2 ou moins, renvoie une vitesse plus grande que vitesse_y. Sinon, renvoie vitesse_y sans la changer.",
      "if images <= 2: return vitesse_y + 8, puis return vitesse_y en dehors du if.",
    ],
    check: (out) => valide(out, "parade"),
  },
  {
    id: "classe",
    title: "La classe Branche",
    goal: "Crée la classe Branche (x, y, largeur, solide, atterrit, rebond, avancer), et fais renvoyer une Branche à nouvelle_branche.",
    hints: [
      "Une classe est un moule à objets. __init__ range les valeurs de chaque objet dans self, comme self.x = x. Chaque méthode reçoit self en premier paramètre.",
      "atterrit(self, x, y_avant, y_apres) reprend ta fonction atterrit, avec self.x, self.y et self.largeur / 2 à la place de branche_x, branche_y et 35. Elle renvoie False si self.solide est False.",
      "rebond(self) renvoie 15, et avancer(self) contient juste pass. Dans nouvelle_branche, remplace return x, y par return Branche(x, y).",
    ],
    check: (out) => valide(out, "classe"),
  },
  {
    id: "speciales",
    title: "Fragile et trampoline",
    goal: "Crée BrancheFragile, qui se casse après un rebond, et BrancheTrampoline, qui fait sauter bien plus haut. nouvelle_branche en crée quelques-unes au hasard.",
    hints: [
      "class BrancheFragile(Branche): crée une classe fille, qui sait déjà tout faire comme Branche. Tu n'écris que les méthodes qui changent.",
      "Dans BrancheFragile, réécris rebond : il passe self.solide à False, puis renvoie super().rebond(). Dans BrancheTrampoline, rebond renvoie 25.",
      "Dans nouvelle_branche : tirage = random.randint(1, 10), puis if tirage == 1: return BrancheFragile(x, y), if tirage == 2: return BrancheTrampoline(x, y), et enfin return Branche(x, y).",
    ],
    check: (out) => valide(out, "speciales"),
  },
  {
    id: "vivantes",
    title: "Mobile et éphémère",
    goal: "Crée BrancheMobile, qui glisse de gauche à droite, et BrancheEphemere, qui disparaît 2 secondes après un rebond.",
    hints: [
      "Le jeu appelle avancer à chaque image, pour chaque branche. C'est là que tes branches changent : elles bougent, ou comptent le temps.",
      "BrancheMobile : dans __init__, appelle super().__init__(x, y) puis crée self.vitesse = 2. Dans avancer, ajoute la vitesse à self.x, et inverse-la (self.vitesse = -self.vitesse) quand la branche touche un bord.",
      "BrancheEphemere : self.minuteur = -1 dans __init__. Dans rebond, si self.minuteur < 0, mets-le à 120. Dans avancer, s'il est plus grand que 0, enlève 1 ; quand il arrive à 0, écris self.solide = False.",
    ],
    check: (out) => valide(out, "vivantes"),
  },
  {
    id: "ennemis",
    title: "Les bonshommes de neige",
    goal: "Crée la classe BonhommeDeNeige (avancer, touche, ecrase) et la fonction nouvel_ennemi(y). Le lutin les écrase en leur sautant dessus, mais les toucher autrement, c'est perdu !",
    hints: [
      "Le bonhomme est une boîte de 40 pixels de large et 50 de haut, centrée sur (self.x, self.y). Le lutin est une boîte de 20 pixels de large et 50 de haut, posée sur ses pieds (x, y).",
      "Deux boîtes se touchent si elles se chevauchent en x et en y : abs(x - self.x) < 30 and self.y - 75 < y < self.y + 25. Pour ecrase, reprends atterrit avec le haut du bonhomme, self.y + 25.",
      "nouvel_ennemi : if y > 1500 and random.randint(1, 12) == 1: return BonhommeDeNeige(random.randint(40, 320), y + 40), puis return None. Son avancer ressemble à celle de BrancheMobile.",
    ],
    check: (out) => valide(out, "ennemis"),
  },
  {
    id: "difficulte",
    title: "Un sapin de plus en plus dur",
    bonus: true,
    goal: "Plus le lutin monte, plus nouvelle_branche crée de branches spéciales, et plus nouvel_ennemi crée de bonshommes de neige.",
    hints: [
      "La hauteur est dans y_derniere (et dans y pour nouvel_ennemi). Calcule une chance, en pourcentage, qui grandit avec elle.",
      "chance = min(60, 5 + y_derniere / 150) donne 5 % en bas du sapin, puis de plus en plus, jusqu'à 60 %. Compare-la à random.randint(1, 100).",
      "if random.randint(1, 100) <= chance: renvoie une branche spéciale (random.choice([BrancheFragile, BrancheTrampoline, BrancheMobile, BrancheEphemere]) en tire une classe au hasard), sinon une Branche. Fais pareil dans nouvel_ennemi.",
    ],
    check: (out) => valide(out, "difficulte"),
  },
  {
    id: "boules",
    title: "Renvoyer les boules de neige",
    bonus: true,
    goal: "Crée la classe BouleDeNeige et la méthode lancer des bonshommes : ils visent le lutin, qui leur renvoie les boules avec Espace.",
    hints: [
      "BouleDeNeige(x, y, vx, vy) avance de vx et vy à chaque image. Son touche ressemble à celui du bonhomme, avec une boule de 12 pixels. renvoyer inverse sa vitesse.",
      "Le jeu appelle lancer(self, x, y) à chaque image : compte les images avec self.attente, et ne renvoie une boule que quand le compteur arrive à 0. Le reste du temps, renvoie None.",
      "Pour viser : dx = x - self.x, dy = y + 25 - self.y, d = math.hypot(dx, dy), puis return BouleDeNeige(self.x, self.y, dx / d * 4, dy / d * 4). N'oublie pas import math en haut du code.",
    ],
    check: (out) => valide(out, "boules"),
  },
];

export const hintsSautLutinAvance = stepsSautLutinAvance.flatMap(
  (step) => step.hints,
);
