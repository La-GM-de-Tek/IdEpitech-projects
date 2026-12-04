import contextlib as _contextlib
import io as _io

_SAUT_CLES_PRINCIPALES = ("habits", "gravite", "deplacer", "atterrit", "branches", "traverser", "fin", "elan", "freinage")

_SAUT_CAS_TOUCHE = (
    ((180, 300), True, "les pieds du lutin sont au milieu du bonhomme"),
    ((195, 280), True, "le lutin est collé au bonhomme, un peu à droite"),
    ((165, 240), True, "le lutin est juste sous le bonhomme, sa tête le touche"),
    ((180, 310), True, "les pieds du lutin sont dans le haut du bonhomme"),
    ((180, 340), False, "le lutin est au-dessus du bonhomme"),
    ((180, 210), False, "le lutin est bien en dessous du bonhomme"),
    ((220, 300), False, "le lutin est à droite du bonhomme, sans le toucher"),
    ((130, 300), False, "le lutin est à gauche du bonhomme, sans le toucher"),
)

_SAUT_CAS_ECRASE = (
    ((180, 330, 320), True, "le lutin tombe sur la tête du bonhomme"),
    ((195, 335, 325), True, "les pieds du lutin arrivent pile sur la tête du bonhomme"),
    ((170, 340, 312), True, "le lutin tombe vite et traverse le haut du bonhomme en une seule image"),
    ((180, 320, 330), False, "le lutin monte : il touche le bonhomme par en dessous"),
    ((180, 345, 335), False, "le lutin descend, mais il est encore au-dessus du bonhomme"),
    ((180, 315, 305), False, "les pieds du lutin sont déjà sous le haut du bonhomme"),
    ((225, 330, 320), False, "le lutin tombe à côté du bonhomme"),
)

_SAUT_CAS_BOULE = (
    ((100, 180), True, "la boule est au milieu du lutin"),
    ((110, 160), True, "la boule touche la tête du lutin"),
    ((100, 260), False, "la boule est sous les pieds du lutin"),
    ((100, 120), False, "la boule passe au-dessus de la tête du lutin"),
    ((140, 200), False, "la boule passe à côté du lutin"),
)


def _saut_silence():
    return _contextlib.redirect_stdout(_io.StringIO())


def _saut_m(objet, nom, *args, forme="nombre"):
    with _saut_silence():
        return _saut_appeler_methode(objet, nom, args, "<exec>", _SAUT_DECALAGE, None, forme)


def _saut_nom_objet(classe, args):
    return _saut_appel_texte(classe.__name__, args)


def _saut_classe(nom, parent=None):
    classe = globals().get(nom)
    if classe is None:
        return None, None
    if not isinstance(classe, type):
        return None, f"{nom} doit être une classe, créée avec « class {nom}: »."
    if parent is not None and not issubclass(classe, parent):
        return None, f"{nom} doit hériter de {parent.__name__} : écris « class {nom}({parent.__name__}): »."
    return classe, None


def _saut_creer(classe, *args):
    with _saut_silence():
        try:
            objet = classe(*args)
        except KeyboardInterrupt:
            raise
        except BaseException as exc:
            texte = f"{_saut_nom_objet(classe, args)} a planté.\n" + _saut_erreur(exc, "<exec>", _SAUT_DECALAGE)
            if isinstance(exc, TypeError) and "positional argument" in str(exc):
                texte += "\nVérifie ton __init__ : def __init__(self, x, y): avec self en premier."
            return None, texte
    herite = classe.__mro__[1] is not object
    for attribut, attendu in zip(("x", "y"), args):
        if not hasattr(objet, attribut):
            if herite:
                return None, f"{_saut_nom_objet(classe, args)} n'a pas d'attribut {attribut}. Dans son __init__, appelle super().__init__(x, y)."
            return None, f"{_saut_nom_objet(classe, args)} n'a pas d'attribut {attribut}. Dans __init__, écris self.{attribut} = {attribut}."
        valeur = getattr(objet, attribut)
        if valeur != attendu:
            return None, f"{_saut_nom_objet(classe, args)} a self.{attribut} = {_saut_valeur_texte(valeur)} au lieu de {attendu}. Dans __init__, écris self.{attribut} = {attribut}."
    return objet, None


def _saut_branche_test(classe, x, y):
    branche, erreur = _saut_creer(classe, x, y)
    if erreur:
        return None, erreur
    for attribut in ("largeur", "solide"):
        if not hasattr(branche, attribut):
            if classe.__mro__[1] is not object:
                return None, f"{_saut_nom_objet(classe, (x, y))} n'a pas d'attribut {attribut}. Dans son __init__, appelle super().__init__(x, y)."
            exemple = "self.largeur = 70" if attribut == "largeur" else "self.solide = True"
            return None, f"{_saut_nom_objet(classe, (x, y))} n'a pas d'attribut {attribut}. Dans __init__, écris {exemple}."
    if branche.solide is not True:
        return None, f"{_saut_nom_objet(classe, (x, y))}.solide vaut {_saut_valeur_texte(branche.solide)} : une nouvelle branche est solide. Dans __init__, écris self.solide = True."
    branche.largeur = 70
    return branche, None


def _saut_appel_methode_texte(classe, position, methode, args):
    return _saut_appel_texte(f"{_saut_nom_objet(classe, position)}.{methode}", args)


def _saut_tester_atterrit(classe):
    for (x, avant, apres, bx, by), attendu, situation in _SAUT_CAS_ATTERRIT:
        branche, erreur = _saut_branche_test(classe, bx, by)
        if erreur:
            return erreur
        valeur, erreur = _saut_m(branche, "atterrit", x, avant, apres, forme="booleen")
        if erreur:
            return erreur
        if valeur != attendu:
            appel = _saut_appel_methode_texte(classe, (bx, by), "atterrit", (x, avant, apres))
            return f"{appel} renvoie {valeur}, alors que {situation}. Il faudrait renvoyer {attendu}."
    pile = []
    for x, avant, apres, bx, by in _SAUT_CAS_PILE:
        branche, erreur = _saut_branche_test(classe, bx, by)
        if erreur:
            return erreur
        valeur, erreur = _saut_m(branche, "atterrit", x, avant, apres, forme="booleen")
        if erreur:
            return erreur
        pile.append(valeur)
    if not any(pile):
        x, avant, apres, bx, by = _SAUT_CAS_PILE[0]
        appel = _saut_appel_methode_texte(classe, (bx, by), "atterrit", (x, avant, apres))
        return f"{appel} renvoie False, alors que les pieds du lutin arrivent pile sur la branche. Utilise <= plutôt que <."
    return None


def _saut_hauteur(depart):
    vitesse = float(depart)
    hauteur = 0.0
    for _ in range(6000):
        vitesse, erreur = _saut_tester("gravite", vitesse)
        if erreur:
            return None
        vitesse = max(-_VITESSE_MAX, min(_VITESSE_MAX, vitesse))
        if vitesse <= 0:
            return hauteur
        hauteur += vitesse
    return None


_SAUT_FENETRE_MAX = 3


def _saut_verifier_parade():
    if not callable(globals().get("parade")):
        return "attente", ["⏳ parade : crée la fonction parade(images, vitesse_y). C'est l'étape 1 de la piste avancée !"]
    boostes = []
    for images in range(61):
        vitesse = _FORCE_SAUT - images
        valeur, erreur = _saut_tester("parade", images, vitesse)
        if erreur:
            return "erreur", [f"❌ parade : {erreur}"]
        if valeur > vitesse + 1e-9:
            boostes.append(images)
        elif valeur != vitesse:
            return "erreur", [f"❌ parade : parade({images}, {vitesse}) renvoie {_saut_nombre_texte(valeur)}. Quand la parade est ratée, renvoie vitesse_y sans la changer : ici {vitesse}."]
    if not boostes:
        return "attente", ["⏳ parade : parade renvoie toujours vitesse_y, ton lutin ne pare jamais. C'est l'étape 1 de la piste avancée !"]
    if boostes[0] != 0:
        return "erreur", [f"❌ parade : parade(0, {_FORCE_SAUT}) renvoie {_FORCE_SAUT}, alors que le lutin vient juste de rebondir : c'est le meilleur moment pour parer ! Il faudrait renvoyer une vitesse plus grande que {_FORCE_SAUT}."]
    fenetre = next(i for i in range(62) if i not in boostes)
    if any(images > fenetre for images in boostes) or fenetre > _SAUT_FENETRE_MAX:
        tard = min(images for images in boostes if images >= min(fenetre, _SAUT_FENETRE_MAX))
        return "erreur", [f"❌ parade : parade({tard}, {_FORCE_SAUT - tard}) renvoie une vitesse plus grande, alors que le lutin a rebondi il y a {tard} images : trop facile ! La parade ne doit marcher que pile au rebond : images <= {_SAUT_FENETRE_MAX - 1} au plus."]
    for images, vitesse in ((0, 24), (0, 33)):
        valeur, erreur = _saut_tester("parade", images, vitesse)
        if erreur:
            return "erreur", [f"❌ parade : {erreur}"]
        if not valeur > vitesse:
            return "erreur", [f"❌ parade : parade({images}, {vitesse}) renvoie {_saut_nombre_texte(valeur)}. Après un trampoline, le lutin rebondit plus vite : la parade doit renvoyer une vitesse plus grande que vitesse_y, par exemple vitesse_y + 8."]
    pousse, _ = _saut_tester("parade", 0, _FORCE_SAUT)
    texte = f"✅ parade : ta fenêtre dure {fenetre} image{'s' if fenetre > 1 else ''} ({round(fenetre * 1000 / 60)} millisecondes). Appuie sur Espace pile au rebond, ou un tout petit peu avant"
    hauteur = _saut_hauteur(min(pousse, _VITESSE_MAX))
    normale = _saut_hauteur(_FORCE_SAUT)
    if hauteur is not None and normale is not None:
        texte += f" : ton lutin bondit à {round(hauteur)} pixels au lieu de {round(normale)} !"
    else:
        texte += " pour une parade !"
    lignes = [texte]
    if pousse < _FORCE_SAUT + 3:
        lignes.append("   ⚠️ Ta parade donne un tout petit coup de pouce : essaie d'ajouter 8 à vitesse_y.")
    if pousse > _VITESSE_MAX:
        lignes.append(f"   ⚠️ Le jeu limite la vitesse à {_VITESSE_MAX} : ta parade ne peut pas aller plus vite.")
    return "ok", lignes


def _saut_verifier_classe():
    Branche, erreur = _saut_classe("Branche")
    if erreur:
        return "erreur", [f"❌ Branche : {erreur}"]
    if Branche is None:
        return "attente", ["⏳ Branche : crée la classe Branche. C'est l'étape 2 de la piste avancée !"]
    branche, erreur = _saut_creer(Branche, 180, 100)
    if erreur:
        return "erreur", [f"❌ Branche : {erreur}"]
    largeur = getattr(branche, "largeur", None)
    if largeur is None:
        return "erreur", ["❌ Branche : Branche(180, 100) n'a pas d'attribut largeur. Dans __init__, écris self.largeur = 70."]
    if _saut_probleme_nombre(largeur) or largeur <= 0:
        return "erreur", [f"❌ Branche : Branche(180, 100).largeur vaut {_saut_valeur_texte(largeur)} : il faut un nombre positif, par exemple 70."]
    erreur = _saut_tester_atterrit(Branche)
    if erreur:
        return "erreur", [f"❌ Branche.atterrit : {erreur}"]
    etroite, _ = _saut_branche_test(Branche, 180, 100)
    etroite.largeur = 30
    for x, attendu in ((200, False), (190, True)):
        valeur, erreur = _saut_m(etroite, "atterrit", x, 105, 95, forme="booleen")
        if erreur:
            return "erreur", [f"❌ Branche.atterrit : {erreur}"]
        if valeur != attendu:
            return "erreur", [f"❌ Branche.atterrit : avec self.largeur = 30, la branche va de 165 à 195, et atterrit({x}, 105, 95) renvoie {valeur}. Ta méthode doit utiliser self.largeur / 2 au lieu de 35."]
    cassee, _ = _saut_branche_test(Branche, 180, 100)
    cassee.solide = False
    valeur, erreur = _saut_m(cassee, "atterrit", 180, 105, 95, forme="booleen")
    if erreur:
        return "erreur", [f"❌ Branche.atterrit : {erreur}"]
    if valeur:
        return "erreur", ["❌ Branche.atterrit : avec self.solide = False, atterrit(180, 105, 95) renvoie True. Une branche qui n'est plus solide ne doit plus arrêter le lutin : ajoute self.solide à ta condition."]
    force, erreur = _saut_m(branche, "rebond")
    if erreur:
        return "erreur", [f"❌ Branche.rebond : {erreur}"]
    if force <= 0:
        return "erreur", [f"❌ Branche.rebond : Branche(180, 100).rebond() renvoie {_saut_nombre_texte(force)}. Il faut une force positive : le jeu utilisait {_FORCE_SAUT}."]
    if not callable(getattr(branche, "avancer", None)):
        return "erreur", ["❌ Branche : il manque la méthode avancer. Le jeu l'appelle à chaque image pour chaque branche : ajoute-la, même si elle ne fait rien (def avancer(self): avec pass dedans)."]
    _, erreur = _saut_m(branche, "avancer", forme="rien")
    if erreur:
        return "erreur", [f"❌ Branche.avancer : {erreur}"]
    if (branche.x, branche.y, branche.solide) != (180, 100, True):
        return "erreur", ["❌ Branche.avancer : une Branche normale ne bouge pas et ne se casse pas : sa méthode avancer ne doit rien changer."]
    resultat, erreur = _saut_tester("nouvelle_branche", 0, forme="branche")
    if erreur:
        return "erreur", [f"❌ nouvelle_branche : {erreur}"]
    if isinstance(resultat, tuple):
        return "erreur", ["❌ nouvelle_branche : elle renvoie encore deux nombres. Elle doit maintenant renvoyer une branche : return Branche(x, y)."]
    if not isinstance(resultat, Branche):
        return "erreur", [f"❌ nouvelle_branche : nouvelle_branche(0) renvoie {_saut_valeur_texte(resultat)} : il faut une Branche, créée avec Branche(x, y)."]
    lignes = ["✅ Branche : tes branches sont maintenant des objets ! Le jeu n'a pas changé, mais il est prêt pour de nouvelles branches."]
    if force != _FORCE_SAUT:
        lignes.append(f"   💡 rebond renvoie {_saut_nombre_texte(force)} : jusqu'ici, le jeu utilisait {_FORCE_SAUT}.")
    return "ok", lignes


def _saut_tirer_branches(nombre, depart=0):
    y = depart
    objets = []
    for _ in range(nombre):
        resultat, erreur = _saut_tester("nouvelle_branche", y, forme="branche")
        if erreur:
            return None, erreur
        if isinstance(resultat, tuple):
            return None, "nouvelle_branche renvoie encore deux nombres : elle doit renvoyer une branche, par exemple return Branche(x, y)."
        if resultat.y <= y:
            return None, f"{_saut_appel_texte('nouvelle_branche', (y,))} renvoie une branche en y = {_saut_nombre_texte(resultat.y)} : elle doit être plus haute que {_saut_nombre_texte(y)}."
        objets.append(resultat)
        y = resultat.y
    return objets, None


def _saut_pourcent(nombre, total):
    return round(100 * nombre / total)


def _saut_verifier_speciales():
    Branche = globals().get("Branche")
    Fragile, erreur = _saut_classe("BrancheFragile", Branche)
    if erreur:
        return "erreur", [f"❌ BrancheFragile : {erreur}"]
    Trampoline, erreur = _saut_classe("BrancheTrampoline", Branche)
    if erreur:
        return "erreur", [f"❌ BrancheTrampoline : {erreur}"]
    if Fragile is None and Trampoline is None:
        return "attente", ["⏳ BrancheFragile et BrancheTrampoline : crée ces deux classes, filles de Branche. C'est l'étape 3 de la piste avancée !"]
    if Fragile is None or Trampoline is None:
        manque = "BrancheFragile" if Fragile is None else "BrancheTrampoline"
        return "erreur", [f"❌ {manque} : il manque la classe {manque}, fille de Branche."]
    fragile, erreur = _saut_branche_test(Fragile, 180, 100)
    if erreur:
        return "erreur", [f"❌ BrancheFragile : {erreur}"]
    valeur, erreur = _saut_m(fragile, "atterrit", 180, 105, 95, forme="booleen")
    if erreur:
        return "erreur", [f"❌ BrancheFragile.atterrit : {erreur}"]
    if not valeur:
        return "erreur", ["❌ BrancheFragile.atterrit : BrancheFragile(180, 100).atterrit(180, 105, 95) renvoie False : une branche fragile neuve doit arrêter le lutin, comme une Branche."]
    force, erreur = _saut_m(fragile, "rebond")
    if erreur:
        return "erreur", [f"❌ BrancheFragile.rebond : {erreur}"]
    if force <= 0:
        return "erreur", [f"❌ BrancheFragile.rebond : rebond() renvoie {_saut_nombre_texte(force)} : il faut une force positive. Appelle super().rebond() pour garder celle de Branche."]
    if getattr(fragile, "solide", True):
        return "erreur", ["❌ BrancheFragile : après un rebond, une branche fragile doit se casser. Dans sa méthode rebond, écris self.solide = False."]
    valeur, erreur = _saut_m(fragile, "atterrit", 180, 105, 95, forme="booleen")
    if erreur:
        return "erreur", [f"❌ BrancheFragile.atterrit : {erreur}"]
    if valeur:
        return "erreur", ["❌ BrancheFragile : une branche fragile cassée arrête encore le lutin. La méthode atterrit doit tester self.solide."]
    normale, _ = _saut_branche_test(Branche, 180, 100)
    base, _ = _saut_m(normale, "rebond")
    trampoline, erreur = _saut_branche_test(Trampoline, 180, 100)
    if erreur:
        return "erreur", [f"❌ BrancheTrampoline : {erreur}"]
    force, erreur = _saut_m(trampoline, "rebond")
    if erreur:
        return "erreur", [f"❌ BrancheTrampoline.rebond : {erreur}"]
    if force < base + 5:
        return "erreur", [f"❌ BrancheTrampoline : BrancheTrampoline(180, 100).rebond() renvoie {_saut_nombre_texte(force)}, presque comme une branche normale ({_saut_nombre_texte(base)}). Un trampoline fait sauter bien plus haut : essaie 25."]
    if force > _VITESSE_MAX:
        return "erreur", [f"❌ BrancheTrampoline : rebond() renvoie {_saut_nombre_texte(force)}, plus que la vitesse maximale du jeu ({_VITESSE_MAX}). Essaie 25."]
    valeur, erreur = _saut_m(trampoline, "atterrit", 180, 105, 95, forme="booleen")
    if erreur:
        return "erreur", [f"❌ BrancheTrampoline.atterrit : {erreur}"]
    if not valeur or not getattr(trampoline, "solide", False):
        return "erreur", ["❌ BrancheTrampoline : après un rebond, le trampoline doit rester solide : seule la branche fragile se casse."]
    objets, erreur = _saut_tirer_branches(600)
    if erreur:
        return "erreur", [f"❌ nouvelle_branche : {erreur}"]
    compte = {classe: sum(1 for objet in objets if type(objet) is classe) for classe in (Branche, Fragile, Trampoline)}
    for classe in (Fragile, Trampoline, Branche):
        if compte[classe] == 0:
            if classe is Branche:
                return "erreur", ["❌ nouvelle_branche : sur 600 branches, aucune n'est une Branche normale. Garde surtout des branches normales, sinon le jeu devient injouable."]
            return "erreur", [f"❌ nouvelle_branche : sur 600 branches, nouvelle_branche n'a créé aucune {classe.__name__}. Choisis le type de chaque branche au hasard, par exemple avec random.randint(1, 10)."]
    lignes = [f"✅ BrancheFragile et BrancheTrampoline : sur 100 branches, environ {_saut_pourcent(compte[Fragile], 600)} sont fragiles et {_saut_pourcent(compte[Trampoline], 600)} sont des trampolines."]
    if compte[Fragile] > 300:
        lignes.append("   ⚠️ Plus d'une branche sur deux est fragile : ton jeu risque d'être très dur.")
    hauteur = _saut_hauteur(force)
    if hauteur is not None and hauteur > 420:
        lignes.append(f"   ⚠️ Ton trampoline envoie le lutin à {round(hauteur)} pixels de haut, presque un écran entier : il ne verra plus où il retombe.")
    return "ok", lignes


def _saut_verifier_mobile(Mobile, depart):
    mobile, erreur = _saut_branche_test(Mobile, depart, 100)
    if erreur:
        return erreur
    xs = []
    for image in range(1, 601):
        _, erreur = _saut_m(mobile, "avancer", forme="rien")
        if erreur:
            return f"BrancheMobile.avancer : {erreur}"
        probleme = _saut_probleme_nombre(getattr(mobile, "x", None))
        if probleme:
            return f"après avancer(), self.x vaut {_saut_valeur_texte(getattr(mobile, 'x', None))} : {probleme}."
        if mobile.y != 100:
            return "une BrancheMobile glisse de gauche à droite : sa méthode avancer ne doit pas changer self.y."
        demi = mobile.largeur / 2
        if mobile.x - demi < -4 or mobile.x + demi > _LARGEUR + 4:
            return f"après {image} images, BrancheMobile({depart}, 100) est en x = {_saut_nombre_texte(mobile.x)} : elle sort de l'écran. Quand elle touche un bord, inverse sa vitesse."
        xs.append(mobile.x)
    if max(xs) - min(xs) < 20:
        return f"BrancheMobile({depart}, 100) ne bouge presque pas : dans avancer, change self.x, par exemple self.x = self.x + self.vitesse."
    if not mobile.solide:
        return "une BrancheMobile ne doit pas se casser en bougeant."
    return None


def _saut_verifier_vivantes():
    Branche = globals().get("Branche")
    Mobile, erreur = _saut_classe("BrancheMobile", Branche)
    if erreur:
        return "erreur", [f"❌ BrancheMobile : {erreur}"]
    Ephemere, erreur = _saut_classe("BrancheEphemere", Branche)
    if erreur:
        return "erreur", [f"❌ BrancheEphemere : {erreur}"]
    if Mobile is None and Ephemere is None:
        return "attente", ["⏳ BrancheMobile et BrancheEphemere : crée ces deux classes, filles de Branche. C'est l'étape 4 de la piste avancée !"]
    if Mobile is None or Ephemere is None:
        manque = "BrancheMobile" if Mobile is None else "BrancheEphemere"
        return "erreur", [f"❌ {manque} : il manque la classe {manque}, fille de Branche."]
    for depart in (180, 45, 315):
        erreur = _saut_verifier_mobile(Mobile, depart)
        if erreur:
            return "erreur", [f"❌ BrancheMobile : {erreur}"]
    ephemere, erreur = _saut_branche_test(Ephemere, 180, 100)
    if erreur:
        return "erreur", [f"❌ BrancheEphemere : {erreur}"]
    for _ in range(300):
        _, erreur = _saut_m(ephemere, "avancer", forme="rien")
        if erreur:
            return "erreur", [f"❌ BrancheEphemere.avancer : {erreur}"]
    if not ephemere.solide:
        return "erreur", ["❌ BrancheEphemere : elle a disparu alors que le lutin n'a jamais sauté dessus. Elle ne doit commencer à disparaître qu'après un rebond."]
    valeur, erreur = _saut_m(ephemere, "atterrit", 180, 105, 95, forme="booleen")
    if erreur:
        return "erreur", [f"❌ BrancheEphemere.atterrit : {erreur}"]
    if not valeur:
        return "erreur", ["❌ BrancheEphemere : BrancheEphemere(180, 100).atterrit(180, 105, 95) renvoie False : une branche éphémère neuve doit arrêter le lutin."]
    _, erreur = _saut_m(ephemere, "rebond")
    if erreur:
        return "erreur", [f"❌ BrancheEphemere.rebond : {erreur}"]
    if not ephemere.solide:
        return "erreur", ["❌ BrancheEphemere : elle disparaît dès le rebond, comme une branche fragile. Elle doit tenir encore un peu : compte les images dans avancer."]
    duree = None
    for image in range(1, 901):
        _, erreur = _saut_m(ephemere, "avancer", forme="rien")
        if erreur:
            return "erreur", [f"❌ BrancheEphemere.avancer : {erreur}"]
        if not ephemere.solide:
            duree = image
            break
    if duree is None:
        return "erreur", ["❌ BrancheEphemere : elle ne disparaît jamais après un rebond. Dans rebond, lance un compte à rebours (self.minuteur = 120), baisse-le dans avancer, et quand il arrive à 0, écris self.solide = False."]
    if duree < 30:
        return "erreur", [f"❌ BrancheEphemere : elle disparaît {duree} image{'s' if duree > 1 else ''} après le rebond, trop vite pour que le lutin en profite. Laisse au moins 30 images (une demi-seconde)."]
    if duree > 360:
        return "erreur", [f"❌ BrancheEphemere : elle met {duree} images à disparaître, plus de 6 secondes. Essaie 120 images (2 secondes)."]
    valeur, erreur = _saut_m(ephemere, "atterrit", 180, 105, 95, forme="booleen")
    if erreur:
        return "erreur", [f"❌ BrancheEphemere.atterrit : {erreur}"]
    if valeur:
        return "erreur", ["❌ BrancheEphemere : une fois disparue, elle arrête encore le lutin. La méthode atterrit doit tester self.solide."]
    objets, erreur = _saut_tirer_branches(800)
    if erreur:
        return "erreur", [f"❌ nouvelle_branche : {erreur}"]
    for nom in ("BrancheMobile", "BrancheEphemere", "BrancheFragile", "BrancheTrampoline"):
        if not any(type(objet).__name__ == nom for objet in objets):
            return "erreur", [f"❌ nouvelle_branche : sur 800 branches, nouvelle_branche n'a créé aucune {nom}. Ajoute-la à ton tirage au hasard."]
    if not any(type(objet) is Branche for objet in objets):
        return "erreur", ["❌ nouvelle_branche : sur 800 branches, aucune n'est une Branche normale. Garde surtout des branches normales."]
    return "ok", [f"✅ BrancheMobile et BrancheEphemere : ton sapin a maintenant 5 sortes de branches ! Une branche éphémère disparaît {round(duree / 60, 1):g} seconde{'s' if duree >= 120 else ''} après un rebond."]


def _saut_tester_cas(classe, position, methode, cas):
    for args, attendu, situation in cas:
        objet, erreur = _saut_creer(classe, *position)
        if erreur:
            return erreur
        valeur, erreur = _saut_m(objet, methode, *args, forme="booleen")
        if erreur:
            return erreur
        if valeur != attendu:
            appel = _saut_appel_methode_texte(classe, position, methode, args)
            return f"{appel} renvoie {valeur}, alors que {situation}. Il faudrait renvoyer {attendu}."
    return None


def _saut_verifier_ennemis():
    Bonhomme, erreur = _saut_classe("BonhommeDeNeige")
    if erreur:
        return "erreur", [f"❌ BonhommeDeNeige : {erreur}"]
    fonction = callable(globals().get("nouvel_ennemi"))
    if Bonhomme is None and not fonction:
        return "attente", ["⏳ ennemis : crée la classe BonhommeDeNeige et la fonction nouvel_ennemi(y). C'est l'étape 5 de la piste avancée !"]
    if Bonhomme is None:
        return "erreur", ["❌ BonhommeDeNeige : il manque la classe BonhommeDeNeige."]
    if not fonction:
        return "erreur", ["❌ nouvel_ennemi : il manque la fonction nouvel_ennemi(y), qui crée les bonshommes de neige."]
    for methode, cas in (("touche", _SAUT_CAS_TOUCHE), ("ecrase", _SAUT_CAS_ECRASE)):
        erreur = _saut_tester_cas(Bonhomme, (180, 300), methode, cas)
        if erreur:
            return "erreur", [f"❌ BonhommeDeNeige.{methode} : {erreur}"]
    bonhomme, erreur = _saut_creer(Bonhomme, 180, 300)
    if erreur:
        return "erreur", [f"❌ BonhommeDeNeige : {erreur}"]
    xs = []
    for image in range(1, 301):
        _, erreur = _saut_m(bonhomme, "avancer", forme="rien")
        if erreur:
            return "erreur", [f"❌ BonhommeDeNeige.avancer : {erreur}"]
        for attribut in ("x", "y"):
            probleme = _saut_probleme_nombre(getattr(bonhomme, attribut, None))
            if probleme:
                return "erreur", [f"❌ BonhommeDeNeige.avancer : après avancer(), self.{attribut} vaut {_saut_valeur_texte(getattr(bonhomme, attribut, None))} : {probleme}."]
        if not 15 <= bonhomme.x <= _LARGEUR - 15:
            return "erreur", [f"❌ BonhommeDeNeige.avancer : après {image} images, BonhommeDeNeige(180, 300) est en x = {_saut_nombre_texte(bonhomme.x)} : il sort de l'écran. Fais-le changer de sens près des bords."]
        if abs(bonhomme.y - 300) > 80:
            return "erreur", [f"❌ BonhommeDeNeige.avancer : après {image} images, BonhommeDeNeige(180, 300) est en y = {_saut_nombre_texte(bonhomme.y)} : il s'éloigne trop de sa branche. Fais-le surtout bouger de gauche à droite."]
        xs.append(bonhomme.x)
    if max(xs) - min(xs) < 10:
        return "erreur", ["❌ BonhommeDeNeige.avancer : ton bonhomme de neige ne bouge pas. Dans avancer, fais-le glisser de gauche à droite, comme une BrancheMobile."]
    for y in (100, 400):
        for _ in range(300):
            ennemi, erreur = _saut_tester("nouvel_ennemi", y, forme="objet_ou_rien")
            if erreur:
                return "erreur", [f"❌ nouvel_ennemi : {erreur}"]
            if ennemi is not None:
                return "erreur", [f"❌ nouvel_ennemi : nouvel_ennemi({y}) a créé un bonhomme de neige tout en bas du sapin : le lutin le toucherait dès le départ. N'en crée pas sous 600 pixels de haut."]
    crees = 0
    for _ in range(1000):
        ennemi, erreur = _saut_tester("nouvel_ennemi", 6000, forme="objet_ou_rien")
        if erreur:
            return "erreur", [f"❌ nouvel_ennemi : {erreur}"]
        if ennemi is None:
            continue
        if not isinstance(ennemi, Bonhomme):
            return "erreur", [f"❌ nouvel_ennemi : nouvel_ennemi(6000) renvoie {_saut_valeur_texte(ennemi)} : il faut un BonhommeDeNeige, ou None pour ne pas en créer."]
        if not 20 <= ennemi.x <= _LARGEUR - 20 or not 5950 <= ennemi.y <= 6250:
            return "erreur", [f"❌ nouvel_ennemi : nouvel_ennemi(6000) crée un bonhomme en ({_saut_nombre_texte(ennemi.x)}, {_saut_nombre_texte(ennemi.y)}). Place-le dans l'écran (x entre 20 et 340), près de la branche : y entre 6000 et 6200."]
        crees += 1
    if crees == 0:
        return "erreur", ["❌ nouvel_ennemi : sur 1000 appels, nouvel_ennemi(6000) n'a jamais créé de bonhomme de neige. Crée-en un de temps en temps, au hasard."]
    if crees > 500:
        return "erreur", [f"❌ nouvel_ennemi : nouvel_ennemi(6000) crée un bonhomme de neige {crees} fois sur 1000 : c'est injouable ! Une fois sur dix, c'est déjà beaucoup."]
    return "ok", [f"✅ BonhommeDeNeige : attention, des bonshommes de neige rôdent dans ton sapin, près d'une branche sur {max(1, round(1000 / crees))} ! Saute-leur sur la tête."]


def _saut_taux_speciales(y, Branche):
    speciales = 0
    for _ in range(400):
        resultat, erreur = _saut_tester("nouvelle_branche", y, forme="branche")
        if erreur:
            return None, erreur
        if isinstance(resultat, tuple):
            return None, "nouvelle_branche renvoie encore deux nombres : elle doit renvoyer une branche."
        if type(resultat) is not Branche:
            speciales += 1
    return speciales / 400, None


def _saut_taux_ennemis(y):
    crees = 0
    for _ in range(600):
        ennemi, erreur = _saut_tester("nouvel_ennemi", y, forme="objet_ou_rien")
        if erreur:
            return None, erreur
        if ennemi is not None:
            crees += 1
    return crees / 600, None


def _saut_verifier_difficulte():
    Branche = globals().get("Branche")
    taux = {}
    for y in (200, 8000):
        taux[("branche", y)], erreur = _saut_taux_speciales(y, Branche)
        if erreur:
            return "erreur", [f"❌ difficulté : {erreur}"]
    for y in (1000, 8000):
        taux[("ennemi", y)], erreur = _saut_taux_ennemis(y)
        if erreur:
            return "erreur", [f"❌ difficulté : {erreur}"]
    bas, haut = taux[("branche", 200)], taux[("branche", 8000)]
    ebas, ehaut = taux[("ennemi", 1000)], taux[("ennemi", 8000)]
    if haut <= bas + 0.03 and ehaut <= ebas + 0.01:
        return "attente", ["⏳ difficulté : ton sapin est aussi dur en bas qu'en haut. C'est le bonus 1 de la piste avancée !"]
    if haut < bas + 0.15:
        return "erreur", [f"❌ difficulté : nouvelle_branche crée {round(bas * 100)} % de branches spéciales tout en bas, et {round(haut * 100)} % à 8000 pixels. Utilise y_derniere pour en créer bien plus quand le lutin monte."]
    if ehaut < ebas + 0.05:
        return "erreur", [f"❌ difficulté : nouvel_ennemi crée un bonhomme {round(ebas * 100)} fois sur 100 à 1000 pixels, et {round(ehaut * 100)} fois sur 100 à 8000 pixels. Utilise y pour en créer plus quand le lutin monte."]
    return "ok", [f"✅ difficulté : de bas en haut du sapin, les branches spéciales passent de {round(bas * 100)} % à {round(haut * 100)} %, et les bonshommes de neige de {round(ebas * 100)} % à {round(ehaut * 100)} % !"]


def _saut_vitesse(boule):
    for attribut in ("vx", "vy"):
        if _saut_probleme_nombre(getattr(boule, attribut, None)):
            return None
    return boule.vx, boule.vy


def _saut_verifier_boules():
    Bonhomme = globals().get("BonhommeDeNeige")
    Boule, erreur = _saut_classe("BouleDeNeige")
    if erreur:
        return "erreur", [f"❌ BouleDeNeige : {erreur}"]
    lancer = callable(getattr(Bonhomme, "lancer", None))
    if Boule is None and not lancer:
        return "attente", ["⏳ boules : tes bonshommes de neige ne lancent encore rien. C'est le bonus 2 de la piste avancée !"]
    if Boule is None:
        return "erreur", ["❌ BouleDeNeige : il manque la classe BouleDeNeige."]
    boule, erreur = _saut_creer(Boule, 100, 200, 3, -2)
    if erreur:
        return "erreur", [f"❌ BouleDeNeige : {erreur}"]
    if _saut_vitesse(boule) != (3, -2):
        return "erreur", ["❌ BouleDeNeige : BouleDeNeige(100, 200, 3, -2) doit ranger sa vitesse dans self.vx et self.vy : ici self.vx = 3 et self.vy = -2."]
    _, erreur = _saut_m(boule, "avancer", forme="rien")
    if erreur:
        return "erreur", [f"❌ BouleDeNeige.avancer : {erreur}"]
    if abs(boule.x - 103) > 1e-6 or abs(boule.y - 198) > 1e-6:
        return "erreur", [f"❌ BouleDeNeige.avancer : après avancer(), BouleDeNeige(100, 200, 3, -2) est en ({_saut_nombre_texte(boule.x)}, {_saut_nombre_texte(boule.y)}). Elle devrait être en (103, 198) : ajoute vx à x, et vy à y."]
    erreur = _saut_tester_cas(Boule, (100, 200, 0, 0), "touche", _SAUT_CAS_BOULE)
    if erreur:
        return "erreur", [f"❌ BouleDeNeige.touche : {erreur}"]
    boule, _ = _saut_creer(Boule, 100, 200, 3, -2)
    _, erreur = _saut_m(boule, "renvoyer", forme="rien")
    if erreur:
        return "erreur", [f"❌ BouleDeNeige.renvoyer : {erreur}"]
    vitesse = _saut_vitesse(boule)
    if vitesse is None or vitesse[0] * 3 + vitesse[1] * -2 >= 0:
        return "erreur", ["❌ BouleDeNeige.renvoyer : après renvoyer(), la boule va toujours vers le lutin. Inverse sa vitesse : self.vx = -self.vx, et pareil pour vy."]
    if _math.hypot(*vitesse) < _math.hypot(3, -2) - 1e-9:
        return "erreur", ["❌ BouleDeNeige.renvoyer : une boule renvoyée repart moins vite qu'elle est venue. Garde sa vitesse, ou multiplie-la, par exemple par -1.5."]
    if not lancer:
        return "erreur", ["❌ BonhommeDeNeige : il manque la méthode lancer(self, x, y), qui renvoie une BouleDeNeige ou None."]
    bonhomme, erreur = _saut_creer(Bonhomme, 250, 400)
    if erreur:
        return "erreur", [f"❌ BonhommeDeNeige : {erreur}"]
    lancees = 0
    for _ in range(600):
        boule, erreur = _saut_m(bonhomme, "lancer", 100, 200, forme="objet_ou_rien")
        if erreur:
            return "erreur", [f"❌ BonhommeDeNeige.lancer : {erreur}"]
        if boule is None:
            continue
        lancees += 1
        if not isinstance(boule, Boule):
            return "erreur", [f"❌ BonhommeDeNeige.lancer : lancer renvoie {_saut_valeur_texte(boule)} : il faut une BouleDeNeige, ou None."]
        if _math.hypot(boule.x - bonhomme.x, boule.y - bonhomme.y) > 50:
            return "erreur", [f"❌ BonhommeDeNeige.lancer : la boule part de ({_saut_nombre_texte(boule.x)}, {_saut_nombre_texte(boule.y)}), loin du bonhomme en ({_saut_nombre_texte(bonhomme.x)}, {_saut_nombre_texte(bonhomme.y)}). Crée-la à la position du bonhomme."]
        vitesse = _saut_vitesse(boule)
        if vitesse is None:
            return "erreur", ["❌ BonhommeDeNeige.lancer : la boule lancée n'a pas de vitesse self.vx et self.vy."]
        if vitesse[0] * (100 - bonhomme.x) + vitesse[1] * (200 - bonhomme.y) <= 0:
            return "erreur", ["❌ BonhommeDeNeige.lancer : avec le lutin en (100, 200) et le bonhomme en (250, 400), la boule part dans le mauvais sens. Vise le lutin : la direction est (x - self.x, y - self.y)."]
        if not 1.5 <= _math.hypot(*vitesse) <= 12:
            return "erreur", [f"❌ BonhommeDeNeige.lancer : la boule va à {_saut_nombre_texte(_math.hypot(*vitesse))} pixels par image. Choisis une vitesse entre 2 et 8 : divise la direction par sa longueur (math.hypot), puis multiplie par la vitesse."]
    if lancees == 0:
        return "erreur", ["❌ BonhommeDeNeige.lancer : en 10 secondes, ton bonhomme n'a lancé aucune boule. Fais-le lancer de temps en temps, par exemple toutes les 90 images."]
    if lancees > 60:
        return "erreur", [f"❌ BonhommeDeNeige.lancer : ton bonhomme lance {lancees} boules en 10 secondes, c'est une mitraillette ! Fais-le attendre entre deux lancers, avec un compteur."]
    return "ok", ["✅ boules : tes bonshommes de neige bombardent le lutin. Appuie sur Espace quand une boule arrive pour la leur renvoyer !"]


_SAUT_ETAPES_AVANCEES = (
    ("parade", 1, "parade", _saut_verifier_parade),
    ("classe", 2, "la classe Branche", _saut_verifier_classe),
    ("speciales", 3, "BrancheFragile et BrancheTrampoline", _saut_verifier_speciales),
    ("vivantes", 4, "BrancheMobile et BrancheEphemere", _saut_verifier_vivantes),
    ("ennemis", 5, "les bonshommes de neige", _saut_verifier_ennemis),
)

_SAUT_BONUS_AVANCES = (
    ("difficulte", 1, "un sapin de plus en plus dur", _saut_verifier_difficulte),
    ("boules", 2, "les boules de neige", _saut_verifier_boules),
)


def _saut_derouler(etapes, nom, resultats):
    deja = False
    for cle, numero, texte, verifier in etapes:
        statut, lignes = verifier()
        resultats[cle] = statut == "ok"
        if statut == "attente" and deja:
            print(f"⏳ {nom} {numero} : {texte}")
            continue
        deja = deja or statut != "ok"
        for ligne in lignes:
            print(ligne)
    return not deja


def _saut_verifier_avance():
    print("🎄 Vérification de la piste avancée")
    resultats = {cle: True for cle in _SAUT_CLES_PRINCIPALES}
    if _saut_derouler(_SAUT_ETAPES_AVANCEES, "Étape", resultats):
        _saut_derouler(_SAUT_BONUS_AVANCES, "Bonus", resultats)
    else:
        for cle, _, _, _ in _SAUT_BONUS_AVANCES:
            resultats[cle] = False
    print("__SAUT__" + _json.dumps(resultats))
