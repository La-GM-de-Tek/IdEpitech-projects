import contextlib as _contextlib
import io as _io
import sys as _sys

for _saut_nom in [_n for _n in globals() if not _n.startswith("_")]:
    del globals()[_saut_nom]

_SAUT_MESURE = None

_SAUT_CAS_ATTERRIT = (
    ((180, 105, 95, 180, 100), True, "le lutin tombe pile sur le milieu de la branche"),
    ((205, 105, 95, 180, 100), True, "le lutin tombe sur la branche, un peu à droite du milieu"),
    ((155, 105, 95, 180, 100), True, "le lutin tombe sur la branche, un peu à gauche du milieu"),
    ((180, 130, 92, 180, 100), True, "le lutin tombe vite et traverse la branche en une seule image"),
    ((280, 105, 95, 180, 100), False, "le lutin est bien trop à droite de la branche"),
    ((80, 105, 95, 180, 100), False, "le lutin est bien trop à gauche de la branche"),
    ((180, 95, 105, 180, 100), False, "le lutin monte : il traverse la branche par en dessous"),
    ((180, 140, 128, 180, 100), False, "le lutin descend, mais il est encore au-dessus de la branche"),
    ((180, 60, 48, 180, 100), False, "le lutin est déjà sous la branche"),
    ((300, 255, 245, 280, 250), True, "le lutin tombe sur une autre branche, plus haut et plus à droite"),
    ((180, 255, 245, 280, 250), False, "le lutin est bien trop à gauche de cette autre branche"),
)

_SAUT_CAS_PILE = ((180, 105, 100, 180, 100), (180, 100, 90, 180, 100))


def _saut_tester(nom, *args, forme="nombre"):
    with _contextlib.redirect_stdout(_io.StringIO()):
        return _saut_appeler(globals(), nom, args, "<exec>", _SAUT_DECALAGE, None, forme)


def _saut_minuscules(noms):
    for nom in noms:
        if nom.lower() in globals():
            return f"❌ habits : tu as écrit {nom.lower()} en minuscules. Pour Python, {nom} et {nom.lower()} sont deux variables différentes : écris {nom}."
    return None


def _saut_verifier_habits():
    variables = globals()
    noms = ("NOM", "BONNET", "TUNIQUE")
    manquants = [nom for nom in noms if nom not in variables]
    if manquants:
        minuscules = _saut_minuscules(manquants)
        if minuscules:
            return "erreur", [minuscules]
        if len(manquants) == len(noms):
            return "attente", ["⏳ habits : crée les variables NOM, BONNET et TUNIQUE pour habiller ton lutin. C'est l'étape 1 !"]
        return "erreur", [f"❌ habits : il manque la variable {manquants[0]}."]
    nom = variables["NOM"]
    if not isinstance(nom, str):
        return "erreur", ['❌ habits : NOM doit être un texte entre guillemets, par exemple NOM = "Pépin".']
    if not nom.strip():
        return "erreur", ["❌ habits : NOM est vide. Écris un prénom pour ton lutin entre les guillemets."]
    for cle in ("BONNET", "TUNIQUE"):
        valeur = variables[cle]
        if not isinstance(valeur, str):
            return "erreur", [f'❌ habits : {cle} doit être une couleur entre guillemets, par exemple {cle} = "rouge".']
        if _saut_couleur(valeur) is None:
            return "erreur", [f'❌ habits : {cle} vaut "{valeur}", et je ne connais pas cette couleur. Choisis parmi : {", ".join(_COULEURS)}.']
    bonnet = _COULEURS[_saut_couleur(variables["BONNET"])][1]
    tunique = _COULEURS[_saut_couleur(variables["TUNIQUE"])][2]
    return "ok", [f"✅ habits : {nom.strip()} a un bonnet {bonnet} et une tunique {tunique}. Très chic !"]


def _saut_verifier_gravite():
    global _SAUT_MESURE
    essais = []
    for vitesse in (15, 3, 0, -4):
        valeur, erreur = _saut_tester("gravite", vitesse)
        if erreur:
            return "erreur", [f"❌ gravite : {erreur}"]
        essais.append((vitesse, valeur))
    if all(valeur == vitesse for vitesse, valeur in essais):
        return "attente", ["⏳ gravite : la vitesse ne change pas encore, ton lutin flotte. C'est l'étape 2 !"]
    for vitesse, valeur in essais:
        texte = f"gravite({vitesse}) renvoie {_saut_nombre_texte(valeur)}"
        if vitesse >= 0 and not valeur < vitesse:
            return "erreur", [f"❌ gravite : {texte}. Il faut une vitesse plus petite que {vitesse} pour que le lutin retombe."]
        if vitesse < 0 and valeur > vitesse:
            return "erreur", [f"❌ gravite : {texte}. Quand le lutin tombe, la gravité doit le faire tomber plus vite, pas le freiner."]
    mesure, erreur = _saut_mesurer(lambda vitesse: _saut_tester("gravite", vitesse))
    if erreur:
        return "erreur", [f"❌ gravite : {erreur}"]
    if mesure is None:
        return "erreur", ["❌ gravite : ta gravité est si faible que le lutin met plus d'une minute à retomber. Enlève un peu plus à la vitesse."]
    _SAUT_MESURE = mesure
    hauteur, montee = mesure
    lignes = [f"✅ gravite : ton lutin retombe ! Il saute à {round(hauteur)} pixels de haut, en {montee} images."]
    if hauteur < 30:
        lignes.append("   ⚠️ Ta gravité est très forte : ton lutin saute à peine. Essaie d'enlever moins à la vitesse.")
    if hauteur > 300:
        lignes.append("   ⚠️ Ta gravité est très faible : ton lutin saute plus haut que l'écran, et s'il rate une branche il tombe hors de l'écran.")
    return "ok", lignes


def _saut_verifier_deplacer():
    resultats = {}
    for x in (180, 100):
        for touche in ("gauche", "droite", "aucune"):
            valeur, erreur = _saut_tester("deplacer", x, touche)
            if erreur:
                return "erreur", [f"❌ deplacer : {erreur}"]
            resultats[(x, touche)] = valeur
    if all(valeur == x for (x, _), valeur in resultats.items()):
        return "attente", ["⏳ deplacer : les flèches ne font encore rien. C'est l'étape 3 !"]
    for x in (180, 100):
        gauche = resultats[(x, "gauche")]
        droite = resultats[(x, "droite")]
        aucune = resultats[(x, "aucune")]
        if not gauche < x:
            return "erreur", [f'❌ deplacer : deplacer({x}, "gauche") renvoie {_saut_nombre_texte(gauche)}. Avec "gauche", x doit diminuer.']
        if not droite > x:
            return "erreur", [f'❌ deplacer : deplacer({x}, "droite") renvoie {_saut_nombre_texte(droite)}. Avec "droite", x doit augmenter.']
        if aucune != x:
            return "erreur", [f'❌ deplacer : deplacer({x}, "aucune") renvoie {_saut_nombre_texte(aucune)}. Sans touche, le lutin ne doit pas bouger.']
    vitesse = resultats[(180, "droite")] - 180
    lignes = [f"✅ deplacer : ton lutin avance de {_saut_nombre_texte(vitesse)} pixels par image."]
    if vitesse < 6:
        lignes.append("   ⚠️ C'est un peu lent : ton lutin aura du mal à atteindre les branches éloignées. Essaie 7.")
    if vitesse > 30:
        lignes.append("   ⚠️ C'est très rapide : ton lutin risque d'être difficile à contrôler.")
    return "ok", lignes


def _saut_verifier_atterrit():
    reponses = []
    for args, _, _ in _SAUT_CAS_ATTERRIT:
        valeur, erreur = _saut_tester("atterrit", *args, forme="booleen")
        if erreur:
            return "erreur", [f"❌ atterrit : {erreur}"]
        reponses.append(valeur)
    if not any(reponses):
        return "attente", ["⏳ atterrit : ton lutin passe à travers les branches. C'est l'étape 4 !"]
    for (args, attendu, situation), valeur in zip(_SAUT_CAS_ATTERRIT, reponses):
        if valeur != attendu:
            return "erreur", [f"❌ atterrit : {_saut_appel_texte('atterrit', args)} renvoie {valeur}, alors que {situation}. Il faudrait renvoyer {attendu}."]
    pile = []
    for args in _SAUT_CAS_PILE:
        valeur, erreur = _saut_tester("atterrit", *args, forme="booleen")
        if erreur:
            return "erreur", [f"❌ atterrit : {erreur}"]
        pile.append(valeur)
    if not any(pile):
        return "erreur", [f"❌ atterrit : {_saut_appel_texte('atterrit', _SAUT_CAS_PILE[0])} renvoie False, alors que les pieds du lutin arrivent pile sur la branche. Il faudrait renvoyer True. Attention : avec <, deux valeurs égales ne comptent pas ; avec <=, si."]
    return "ok", ["✅ atterrit : ton lutin rebondit sur les branches !"]


def _saut_verifier_branches():
    y = 0
    xs = []
    ecarts = []
    for _ in range(200):
        appel = _saut_appel_texte("nouvelle_branche", (y,))
        paire, erreur = _saut_tester("nouvelle_branche", y, forme="paire")
        if erreur:
            return "erreur", [f"❌ nouvelle_branche : {erreur}"]
        bx, by = paire
        if by <= y:
            return "erreur", [f"❌ nouvelle_branche : {appel} renvoie y = {_saut_nombre_texte(by)}. La nouvelle branche doit être plus haute que la précédente : y doit être plus grand que {_saut_nombre_texte(y)}."]
        if not 0 <= bx <= _LARGEUR:
            return "erreur", [f"❌ nouvelle_branche : {appel} renvoie x = {_saut_nombre_texte(bx)}. Cette branche est en dehors de l'écran : x doit rester entre 35 et 325."]
        xs.append(bx)
        ecarts.append(by - y)
        y = by
    memes_x = len(set(xs)) == 1
    memes_ecarts = len({round(e, 6) for e in ecarts}) == 1
    if memes_x and memes_ecarts:
        return "attente", ["⏳ nouvelle_branche : tes branches sont toutes alignées, les unes au-dessus des autres. C'est l'étape 5 !"]
    if memes_x:
        return "erreur", [f"❌ nouvelle_branche : toutes tes branches ont le même x ({_saut_nombre_texte(xs[0])}). Choisis x au hasard avec random.randint."]
    if _SAUT_MESURE and max(ecarts) >= _SAUT_MESURE[0]:
        return "erreur", [f"❌ nouvelle_branche : certaines branches sont {round(max(ecarts))} pixels au-dessus de la précédente, mais ton lutin ne saute qu'à {round(_SAUT_MESURE[0])} pixels. Il ne pourra jamais les atteindre : réduis l'écart."]
    lignes = [f"✅ nouvelle_branche : tes branches poussent au hasard, de {round(min(ecarts))} à {round(max(ecarts))} pixels les unes au-dessus des autres."]
    if memes_ecarts:
        lignes.append("   💡 Tu peux aussi choisir l'écart au hasard, pour un jeu plus surprenant.")
    if min(xs) < _DEMI_BRANCHE or max(xs) > _LARGEUR - _DEMI_BRANCHE:
        lignes.append("   ⚠️ Certaines branches dépassent du bord de l'écran : choisis x entre 35 et 325.")
    return "ok", lignes


def _saut_verifier_traverser():
    valeurs = {}
    for x in (-4, -12, 364, 372, 100, 250):
        valeur, erreur = _saut_tester("traverser", x)
        if erreur:
            return "erreur", [f"❌ traverser : {erreur}"]
        valeurs[x] = valeur
    if all(valeur == x for x, valeur in valeurs.items()):
        return "attente", ["⏳ traverser : ton lutin reste bloqué au bord de l'écran. C'est l'étape 6 !"]
    for x in (100, 250):
        if valeurs[x] != x:
            return "erreur", [f"❌ traverser : traverser({x}) renvoie {_saut_nombre_texte(valeurs[x])}. Quand le lutin est dans l'écran, x ne doit pas changer."]
    for x in (-4, -12):
        if not 300 <= valeurs[x] <= _LARGEUR:
            return "erreur", [f"❌ traverser : traverser({x}) renvoie {_saut_nombre_texte(valeurs[x])}. Le lutin est sorti à gauche (x plus petit que 0) : il doit réapparaître à droite, près de 360."]
    for x in (364, 372):
        if not 0 <= valeurs[x] <= 60:
            return "erreur", [f"❌ traverser : traverser({x}) renvoie {_saut_nombre_texte(valeurs[x])}. Le lutin est sorti à droite (x plus grand que 360) : il doit réapparaître à gauche, près de 0."]
    return "ok", ["✅ traverser : ton lutin passe d'un côté à l'autre de l'écran !"]


def _saut_verifier_est_tombe():
    reponses = []
    for y, bas in ((-100, 0), (50, 0), (880, 1000), (1300, 1000)):
        valeur, erreur = _saut_tester("est_tombe", y, bas, forme="booleen")
        if erreur:
            return "erreur", f"❌ est_tombe : {erreur}"
        reponses.append((y, bas, valeur))
    if not any(valeur for _, _, valeur in reponses):
        return "attente", "⏳ est_tombe : la partie ne s'arrête jamais, même quand ton lutin tombe."
    for y, bas, valeur in reponses:
        if valeur != (y < bas):
            position = "sous le" if y < bas else "au-dessus du"
            return "erreur", f"❌ est_tombe : est_tombe({y}, {bas}) renvoie {valeur}, alors que le lutin est {position} bas de l'écran. Il faudrait renvoyer {y < bas}."
    return "ok", "✅ est_tombe : quand ton lutin tombe de l'écran, la partie s'arrête."


def _saut_verifier_score():
    reponses = []
    for score, y in ((0, 120), (300, 120), (250, 400), (500, 500)):
        valeur, erreur = _saut_tester("calculer_score", score, y)
        if erreur:
            return "erreur", f"❌ calculer_score : {erreur}"
        reponses.append((score, y, valeur))
    if all(valeur == score for score, _, valeur in reponses):
        return "attente", "⏳ calculer_score : ton score reste toujours le même."
    for score, y, valeur in reponses:
        if valeur != max(score, y):
            return "erreur", f"❌ calculer_score : calculer_score({score}, {y}) renvoie {_saut_nombre_texte(valeur)}. Le score garde la plus grande hauteur atteinte : ici {max(score, y)}."
    return "ok", "✅ calculer_score : ton score grimpe avec ton lutin !"


def _saut_verifier_fin():
    tombe, ligne_tombe = _saut_verifier_est_tombe()
    score, ligne_score = _saut_verifier_score()
    if tombe == score == "attente":
        return "attente", ["⏳ est_tombe et calculer_score : la partie ne s'arrête jamais et ton score reste à 0. C'est l'étape 7 !"]
    if tombe == score == "ok":
        return "ok", [ligne_tombe, ligne_score]
    statut = "erreur" if "erreur" in (tombe, score) else "attente"
    return statut, [ligne_tombe, ligne_score]


def _saut_suite(vitesse, touche, images):
    suite = []
    for _ in range(images):
        vitesse, erreur = _saut_tester("glisser", vitesse, touche)
        if erreur:
            return None, erreur
        suite.append(vitesse)
    return suite, None


def _saut_verifier_elan():
    droite, erreur = _saut_suite(0, "droite", 150)
    if erreur is None:
        gauche, erreur = _saut_suite(0, "gauche", 150)
    if erreur:
        return "erreur", [f"❌ glisser : {erreur}"]
    if droite[0] == 0 and gauche[0] == 0:
        return "attente", ["⏳ glisser : les flèches ne changent pas encore la vitesse. C'est le bonus 1 !"]
    if not droite[0] > 0:
        return "erreur", [f'❌ glisser : glisser(0, "droite") renvoie {_saut_nombre_texte(droite[0])}. Avec "droite", la vitesse doit augmenter.']
    if not gauche[0] < 0:
        return "erreur", [f'❌ glisser : glisser(0, "gauche") renvoie {_saut_nombre_texte(gauche[0])}. Avec "gauche", la vitesse doit diminuer, jusqu\'à devenir négative.']
    for suite, sens, limite in ((droite, "droite", "8"), (gauche, "gauche", "-8")):
        extreme = max(suite, key=abs)
        if abs(extreme) > 20:
            return "erreur", [f"❌ glisser : en gardant la flèche {sens}, la vitesse grandit sans fin (elle atteint {_saut_nombre_texte(extreme)}). Ajoute une vitesse maximale, par exemple {limite}."]
        if abs(suite[0]) >= 0.75 * abs(extreme):
            return "erreur", [f"❌ glisser : avec la flèche {sens}, le lutin atteint sa vitesse maximale presque d'un coup. Change la vitesse petit à petit, par exemple de 1 à chaque image."]
    retour, erreur = _saut_tester("glisser", -6, "droite")
    if erreur:
        return "erreur", [f"❌ glisser : {erreur}"]
    if not retour > -6:
        return "erreur", [f'❌ glisser : glisser(-6, "droite") renvoie {_saut_nombre_texte(retour)}. Le lutin va vers la gauche, mais avec la flèche droite il doit ralentir puis repartir à droite.']
    return "ok", [f"✅ glisser : ton lutin prend de l'élan, jusqu'à {_saut_nombre_texte(max(droite))} pixels par image !"]


def _saut_verifier_freinage():
    premiers = {}
    for depart in (6, -6):
        valeur, erreur = _saut_tester("glisser", depart, "aucune")
        if erreur:
            return "erreur", [f"❌ glisser : {erreur}"]
        premiers[depart] = valeur
    if all(valeur == depart for depart, valeur in premiers.items()):
        return "attente", ["⏳ glisser : sans touche, ton lutin glisse sans jamais s'arrêter, comme sur de la glace. C'est le bonus 2 !"]
    for depart, valeur in premiers.items():
        appel = f'glisser({depart}, "aucune") renvoie {_saut_nombre_texte(valeur)}'
        if valeur == 0:
            return "erreur", [f"❌ glisser : {appel} : le lutin s'arrête d'un coup. Freine-le petit à petit, par exemple en multipliant la vitesse par 0.8."]
        if valeur * depart < 0:
            return "erreur", [f"❌ glisser : {appel} : sans touche, le lutin repart dans l'autre sens. Il doit seulement ralentir."]
        if abs(valeur) >= abs(depart):
            return "erreur", [f"❌ glisser : {appel}. Sans touche, la vitesse doit diminuer petit à petit."]
        suite, erreur = _saut_suite(depart, "aucune", 300)
        if erreur:
            return "erreur", [f"❌ glisser : {erreur}"]
        if any(v * depart < 0 and abs(v) > 0.5 for v in suite):
            return "erreur", ["❌ glisser : en freinant, le lutin finit par repartir dans l'autre sens. Il doit seulement s'arrêter."]
        if abs(suite[-1]) > 0.5:
            return "erreur", ["❌ glisser : sans touche, ton lutin glisse encore au bout de 5 secondes. Freine un peu plus fort."]
    immobile, erreur = _saut_tester("glisser", 0, "aucune")
    if erreur:
        return "erreur", [f"❌ glisser : {erreur}"]
    if abs(immobile) > 1e-9:
        return "erreur", [f'❌ glisser : glisser(0, "aucune") renvoie {_saut_nombre_texte(immobile)}. Un lutin immobile doit rester immobile.']
    return "ok", ["✅ glisser : ton lutin freine en douceur. Bravo, tu as fini tous les bonus !"]


_SAUT_ETAPES = (
    ("habits", 1, "les habits du lutin", _saut_verifier_habits),
    ("gravite", 2, "gravite", _saut_verifier_gravite),
    ("deplacer", 3, "deplacer", _saut_verifier_deplacer),
    ("atterrit", 4, "atterrit", _saut_verifier_atterrit),
    ("branches", 5, "nouvelle_branche", _saut_verifier_branches),
    ("traverser", 6, "traverser", _saut_verifier_traverser),
    ("fin", 7, "est_tombe et calculer_score", _saut_verifier_fin),
)

_SAUT_BONUS = (
    ("elan", _saut_verifier_elan),
    ("freinage", _saut_verifier_freinage),
)


def _saut_verifier():
    global _SAUT_MESURE
    _SAUT_MESURE = None
    print("🎄 Vérification de ton code")
    resultats = {}
    deja = False
    for cle, numero, nom, verifier in _SAUT_ETAPES:
        statut, lignes = verifier()
        resultats[cle] = statut == "ok"
        if statut == "attente" and deja:
            print(f"⏳ Étape {numero} : {nom}")
            continue
        deja = deja or statut != "ok"
        for ligne in lignes:
            print(ligne)
    if callable(globals().get("glisser")):
        for cle, verifier in _SAUT_BONUS:
            statut, lignes = verifier()
            resultats[cle] = statut == "ok"
            for ligne in lignes:
                print(ligne)
    else:
        for cle, _ in _SAUT_BONUS:
            resultats[cle] = False
        if not deja:
            print("⭐ Toutes les étapes marchent ! Pour les bonus, crée la fonction glisser (voir le sujet).")
    print("__SAUT__" + _json.dumps(resultats))


_SAUT_DECALAGE = _sys._getframe().f_lineno
