import json as _json
import math as _math
import traceback as _traceback
import unicodedata as _unicodedata

_FORCE_SAUT = 15
_VITESSE_MAX = 40
_LARGEUR = 360
_DEMI_BRANCHE = 35
_NOMBRE_MAX = 1e12

_COULEURS = {
    "rouge": ("#d62839", "rouge", "rouge"),
    "vert": ("#2f9e4f", "vert", "verte"),
    "bleu": ("#2f6fd6", "bleu", "bleue"),
    "jaune": ("#f4c542", "jaune", "jaune"),
    "orange": ("#f08a24", "orange", "orange"),
    "violet": ("#8e44c9", "violet", "violette"),
    "rose": ("#f06aa8", "rose", "rose"),
    "blanc": ("#f4f4f4", "blanc", "blanche"),
    "noir": ("#2b2b33", "noir", "noire"),
    "gris": ("#8a94a6", "gris", "grise"),
    "marron": ("#8b5a2b", "marron", "marron"),
    "turquoise": ("#1fb5a8", "turquoise", "turquoise"),
    "or": ("#d9a520", "doré", "dorée"),
}
_ALIAS_COULEURS = {"dore": "or", "doree": "or"}

_CONSEILS = {
    "NameError": "Un nom est inconnu : vérifie l'orthographe et les majuscules. Si c'est un texte, mets-le entre guillemets.",
    "UnboundLocalError": "Tu utilises une variable avant de lui avoir donné une valeur.",
    "TypeError": "Une valeur n'a pas le bon type, ou la fonction n'a pas reçu le bon nombre de paramètres.",
    "SyntaxError": "Python ne comprend pas cette ligne : vérifie les deux-points, les parenthèses et les guillemets.",
    "IndentationError": "Le décalage en début de ligne n'est pas bon : le code d'une fonction ou d'un if doit être décalé.",
    "ZeroDivisionError": "Tu divises par zéro.",
    "RecursionError": "Ta fonction s'appelle elle-même sans fin.",
    "ValueError": "Une valeur n'est pas acceptée : avec random.randint(a, b), a doit être plus petit que b.",
    "AttributeError": "Cet objet n'a pas cet attribut : vérifie l'orthographe, et crée-le dans __init__ avec self.nom = valeur.",
}


def _saut_nombre_texte(valeur):
    if isinstance(valeur, float):
        return f"{round(valeur, 3):g}"
    return str(valeur)


def _saut_est_objet(valeur):
    if isinstance(valeur, type):
        return True
    if valeur is None or isinstance(valeur, (bool, int, float, str, tuple, list, dict, set)):
        return False
    return hasattr(valeur, "__dict__")


def _saut_valeur_texte(valeur):
    if isinstance(valeur, type):
        return f"la classe {valeur.__name__}"
    if _saut_est_objet(valeur):
        return f"un objet {type(valeur).__name__}"
    texte = _saut_nombre_texte(valeur) if isinstance(valeur, (int, float)) else repr(valeur)
    return texte if len(texte) <= 40 else texte[:37] + "…"


def _saut_probleme_objet(valeur):
    if isinstance(valeur, type):
        return f"c'est la classe elle-même. Pour créer un objet, appelle-la : {valeur.__name__}(x, y)."
    for attribut in ("x", "y"):
        if not hasattr(valeur, attribut):
            return f"cet objet n'a pas d'attribut {attribut}. Dans __init__, écris self.{attribut} = {attribut}."
        probleme = _saut_probleme_nombre(getattr(valeur, attribut))
        if probleme:
            return f"son attribut {attribut} vaut {_saut_valeur_texte(getattr(valeur, attribut))} : {probleme}."
    return None


def _saut_appel_texte(nom, args):
    textes = [
        f'"{arg}"' if isinstance(arg, str) else _saut_nombre_texte(arg) for arg in args
    ]
    return f"{nom}({', '.join(textes)})"


def _saut_couleur(valeur):
    if not isinstance(valeur, str):
        return None
    texte = _unicodedata.normalize("NFD", valeur.strip().lower())
    texte = "".join(c for c in texte if not _unicodedata.combining(c))
    texte = _ALIAS_COULEURS.get(texte, texte)
    return texte if texte in _COULEURS else None


def _saut_tenue(variables):
    nom = variables.get("NOM")
    bonnet = _saut_couleur(variables.get("BONNET"))
    tunique = _saut_couleur(variables.get("TUNIQUE"))
    return {
        "nom": nom.strip()[:14] if isinstance(nom, str) and nom.strip() else None,
        "bonnet": _COULEURS[bonnet][0] if bonnet else None,
        "tunique": _COULEURS[tunique][0] if tunique else None,
    }


def _saut_erreur(exc, fichier, decalage, code=None):
    numero = None
    for frame in _traceback.extract_tb(exc.__traceback__):
        if frame.filename == fichier and frame.lineno > decalage:
            numero = frame.lineno - decalage
    if isinstance(exc, SyntaxError) and exc.filename == fichier and exc.lineno:
        numero = exc.lineno - decalage
    nom = type(exc).__name__
    message = exc.msg if isinstance(exc, SyntaxError) else str(exc)
    lignes = [f"{nom} : {message}" if message else nom]
    if numero is not None:
        lignes[0] = f"Ligne {numero} → {lignes[0]}"
        if code is not None:
            source = code.split("\n")
            if 0 < numero <= len(source) and source[numero - 1].strip():
                lignes.append("    " + source[numero - 1].strip())
    if nom in _CONSEILS:
        lignes.append(_CONSEILS[nom])
    return "\n".join(lignes)


def _saut_probleme_nombre(valeur):
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
        return "il faut un nombre"
    try:
        if _math.isfinite(valeur) and abs(valeur) < _NOMBRE_MAX:
            return None
    except OverflowError:
        pass
    return "ce nombre est beaucoup trop grand"


def _saut_forme(nom, args, valeur, forme):
    if forme == "rien":
        return valeur, None
    if forme in ("objet", "objet_ou_rien") or (forme == "branche" and _saut_est_objet(valeur)):
        if valeur is None:
            if forme == "objet_ou_rien":
                return None, None
            return None, f"{_saut_appel_texte(nom, args)} n'a rien renvoyé. As-tu oublié return ?"
        if not _saut_est_objet(valeur):
            return None, f"{_saut_appel_texte(nom, args)} a renvoyé {_saut_valeur_texte(valeur)} : il faut renvoyer un objet, créé avec sa classe."
        probleme = _saut_probleme_objet(valeur)
        if probleme:
            return None, f"{_saut_appel_texte(nom, args)} a renvoyé {_saut_valeur_texte(valeur)} : {probleme}"
        return valeur, None
    if forme == "branche":
        forme = "paire"
    if forme == "paire" and _saut_est_objet(valeur) and _saut_probleme_objet(valeur) is None:
        return (float(valeur.x), float(valeur.y)), None
    if forme == "booleen":
        if isinstance(valeur, bool):
            return valeur, None
        if valeur is None:
            return None, f"{_saut_appel_texte(nom, args)} n'a rien renvoyé. As-tu oublié return ? Il faut renvoyer True ou False."
        return None, f"{_saut_appel_texte(nom, args)} a renvoyé {_saut_valeur_texte(valeur)} : il faut renvoyer True ou False."
    if valeur is None:
        oubli = "return x, y" if forme == "paire" else "return"
        return None, f"{_saut_appel_texte(nom, args)} n'a rien renvoyé. As-tu oublié {oubli} ?"
    if forme == "paire":
        if not isinstance(valeur, (tuple, list)) or len(valeur) != 2:
            return None, f"{_saut_appel_texte(nom, args)} a renvoyé {_saut_valeur_texte(valeur)} : il faut renvoyer deux nombres, x puis y, comme ceci : return x, y"
        for lettre, element in zip("xy", valeur):
            probleme = _saut_probleme_nombre(element)
            if probleme:
                return None, f"{_saut_appel_texte(nom, args)} a renvoyé {lettre} = {_saut_valeur_texte(element)} : {probleme}."
        return (float(valeur[0]), float(valeur[1])), None
    probleme = _saut_probleme_nombre(valeur)
    if probleme:
        return None, f"{_saut_appel_texte(nom, args)} a renvoyé {_saut_valeur_texte(valeur)} : {probleme}."
    return float(valeur), None


def _saut_entiers(args):
    return tuple(
        int(arg) if isinstance(arg, float) and arg.is_integer() else arg
        for arg in args
    )


def _saut_executer(fonction, nom, args, fichier, decalage, code, forme, methode=False):
    try:
        valeur = fonction(*args)
    except KeyboardInterrupt:
        raise
    except BaseException as exc:
        texte = f"{_saut_appel_texte(nom, args)} a planté.\n" + _saut_erreur(
            exc, fichier, decalage, code
        )
        if methode and isinstance(exc, TypeError) and "positional argument" in str(exc):
            texte += f"\nDans une classe, chaque méthode commence par le paramètre self : def {nom.split('.')[-1]}(self, ...):"
        return None, texte
    return _saut_forme(nom, args, valeur, forme)


def _saut_appeler(fonctions, nom, args, fichier, decalage, code=None, forme="nombre"):
    args = _saut_entiers(args)
    fonction = fonctions.get(nom)
    if fonction is None:
        return None, f"la fonction {nom} n'existe pas. Garde la ligne « def {nom}(...): » dans ton code."
    if not callable(fonction):
        return None, f"{nom} doit être une fonction, écrite avec « def {nom}(...): »."
    return _saut_executer(fonction, nom, args, fichier, decalage, code, forme)


def _saut_appeler_methode(objet, nom, args, fichier, decalage, code=None, forme="nombre"):
    args = _saut_entiers(args)
    classe = type(objet).__name__
    methode = getattr(objet, nom, None)
    if methode is None:
        return None, f"la classe {classe} n'a pas de méthode {nom}. Ajoute « def {nom}(self, ...): » dans la classe."
    if not callable(methode):
        return None, f"{classe}.{nom} doit être une méthode, écrite avec « def {nom}(self, ...): »."
    return _saut_executer(methode, f"{classe}.{nom}", args, fichier, decalage, code, forme, True)


def _saut_mesurer(appeler):
    vitesse = float(_FORCE_SAUT)
    hauteur = 0.0
    for image in range(1, 6001):
        vitesse, erreur = appeler(vitesse)
        if erreur:
            return None, erreur
        vitesse = max(-_VITESSE_MAX, min(_VITESSE_MAX, vitesse))
        if vitesse <= 0:
            return (hauteur, image), None
        hauteur += vitesse
    return None, None
