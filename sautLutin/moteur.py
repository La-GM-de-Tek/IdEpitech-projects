import io as _io
import sys as _sys

_HAUTEUR = 560
_CAM_DEPART = -40.0
_CAM_SUIVI = 0.45
_FICHIER = "<ton code>"
_MAX_PRINTS = 50
_MAX_BRANCHES = 120
_MAX_ENNEMIS = 12
_MAX_BOULES = 40
_PRESSION_IMAGES = 6
_RECHARGE_PARADE = 20
_PORTEE_CONTRE = 60
_RAYON_IMPACT = 32
_BUSTE = 28
_GENRES = (
    ("BrancheFragile", "fragile"),
    ("BrancheTrampoline", "trampoline"),
    ("BrancheMobile", "mobile"),
    ("BrancheEphemere", "ephemere"),
)

_sys.stdin = _io.StringIO("")


class _ErreurEleve(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message


class _Sortie:
    def __enter__(self):
        self.tampon = _io.StringIO()
        self.ancienne = _sys.stdout
        _sys.stdout = self.tampon
        return self

    def __exit__(self, *erreur):
        _sys.stdout = self.ancienne
        return False

    def lignes(self):
        return self.tampon.getvalue().splitlines()[-_MAX_PRINTS:]


def _genre(objet):
    noms = {classe.__name__ for classe in type(objet).__mro__}
    for nom, genre in _GENRES:
        if nom in noms:
            return genre
    return "branche"


class _Partie:
    def __init__(self, fonctions, code):
        self.fonctions = fonctions
        self.code = code
        self.tenue = _saut_tenue(fonctions)
        self.glisse = callable(fonctions.get("glisser"))
        self.avec_parade = callable(fonctions.get("parade"))
        self.avec_ennemis = callable(fonctions.get("nouvel_ennemi"))
        self.x = _LARGEUR / 2
        self.y = 0.0
        self.vy = 0.0
        self.vx = 0.0
        self.dir = 1
        self.cam = _CAM_DEPART
        self.score = 0.0
        self.perdu = False
        self.cause = None
        self.bord = False
        self.dehors = 0
        self.traverse = 0
        self.rebonds = []
        self.evenements = []
        self.branches = []
        self.ennemis = []
        self.boules = []
        self.suivant = 1
        self.haut = 0.0
        self.depuis_rebond = 0
        self.pare = False
        self.pression = 0
        self.recharge = 0
        self._generer()

    def _appeler(self, nom, args, forme="nombre"):
        valeur, erreur = _saut_appeler(
            self.fonctions, nom, args, _FICHIER, 0, self.code, forme
        )
        if erreur:
            raise _ErreurEleve(f"Erreur dans {nom} : {erreur}")
        return valeur

    def _methode(self, objet, nom, args=(), forme="nombre"):
        valeur, erreur = _saut_appeler_methode(
            objet, nom, args, _FICHIER, 0, self.code, forme
        )
        if erreur:
            raise _ErreurEleve(f"Erreur dans {type(objet).__name__}.{nom} : {erreur}")
        return valeur

    def _optionnel(self, objet, nom, args=(), forme="rien"):
        if callable(getattr(objet, nom, None)):
            return self._methode(objet, nom, args, forme)
        return None

    def _lire(self, objet, attribut, defaut=None):
        classe = type(objet).__name__
        if not hasattr(objet, attribut):
            if defaut is not None:
                return defaut
            raise _ErreurEleve(
                f"Erreur dans {classe} : cet objet n'a plus d'attribut {attribut}. "
                f"Garde self.{attribut} dans __init__."
            )
        valeur = getattr(objet, attribut)
        probleme = _saut_probleme_nombre(valeur)
        if probleme:
            raise _ErreurEleve(
                f"Erreur dans {classe} : self.{attribut} vaut {_saut_valeur_texte(valeur)} : {probleme}."
            )
        return float(valeur)

    def _lire_branche(self, b):
        objet = b["objet"]
        b["x"] = self._lire(objet, "x")
        b["y"] = self._lire(objet, "y")
        largeur = self._lire(objet, "largeur", 2.0 * _DEMI_BRANCHE)
        b["largeur"] = max(10.0, min(float(_LARGEUR), largeur))
        solide = bool(getattr(objet, "solide", True))
        if b["solide"] and not solide:
            self.evenements.append(
                ["casse", b["id"], round(b["x"], 1), round(b["y"], 1), round(b["largeur"], 1), b["genre"]]
            )
        b["solide"] = solide
        minuteur = getattr(objet, "minuteur", None)
        if _saut_probleme_nombre(minuteur) is None:
            b["minuteur"] = round(float(minuteur), 1)
        else:
            b["minuteur"] = None

    def _nouvelle_branche(self):
        resultat = self._appeler("nouvelle_branche", (self.haut,), "branche")
        b = {
            "id": self.suivant,
            "objet": None,
            "genre": "branche",
            "largeur": 2.0 * _DEMI_BRANCHE,
            "solide": True,
            "minuteur": None,
        }
        self.suivant += 1
        if isinstance(resultat, tuple):
            b["x"], b["y"] = resultat
        else:
            b["objet"] = resultat
            b["genre"] = _genre(resultat)
            self._lire_branche(b)
        return b

    def _nouvel_ennemi(self, y):
        ennemi = self._appeler("nouvel_ennemi", (y,), "objet_ou_rien")
        if ennemi is None:
            return
        if len(self.ennemis) >= _MAX_ENNEMIS:
            raise _ErreurEleve(
                f"Erreur dans nouvel_ennemi : il y a plus de {_MAX_ENNEMIS} bonshommes de neige en même temps. "
                "Crée-en moins souvent, par exemple une fois sur dix."
            )
        self.ennemis.append(
            {"id": self.suivant, "objet": ennemi, "x": self._lire(ennemi, "x"), "y": self._lire(ennemi, "y")}
        )
        self.suivant += 1

    def _generer(self):
        limite = self.cam + _HAUTEUR + 150
        while self.haut < limite:
            if len(self.branches) >= _MAX_BRANCHES:
                raise _ErreurEleve(
                    "Erreur dans nouvelle_branche : tes branches sont beaucoup trop serrées, "
                    f"il y en a plus de {_MAX_BRANCHES} sur l'écran. Laisse plus d'espace entre deux branches."
                )
            b = self._nouvelle_branche()
            if b["y"] <= self.haut:
                appel = _saut_appel_texte("nouvelle_branche", (self.haut,))
                raise _ErreurEleve(
                    f"Erreur dans nouvelle_branche : {appel} a renvoyé y = {_saut_nombre_texte(b['y'])}. "
                    "La nouvelle branche doit être plus haute que la précédente : "
                    f"y doit être plus grand que {_saut_nombre_texte(self.haut)}."
                )
            self.branches.append(b)
            self.haut = b["y"]
            if self.avec_ennemis:
                self._nouvel_ennemi(b["y"])

    def _animer(self):
        for b in self.branches:
            if b["objet"] is not None:
                self._optionnel(b["objet"], "avancer")
                self._lire_branche(b)
        for boule in self.boules:
            if boule["renvoyee"]:
                self._viser(boule)
        for groupe in (self.ennemis, self.boules):
            for chose in groupe:
                self._optionnel(chose["objet"], "avancer")
                chose["x"] = self._lire(chose["objet"], "x")
                chose["y"] = self._lire(chose["objet"], "y")

    def _viser(self, boule):
        cible = next((e for e in self.ennemis if e["id"] == boule["lanceur"]), None)
        objet = boule["objet"]
        vx = getattr(objet, "vx", None)
        vy = getattr(objet, "vy", None)
        if cible is None or _saut_probleme_nombre(vx) or _saut_probleme_nombre(vy):
            return
        vitesse = _math.hypot(vx, vy)
        dx = cible["x"] - boule["x"]
        dy = cible["y"] - boule["y"]
        distance = _math.hypot(dx, dy)
        if vitesse > 0 and distance > 0:
            objet.vx = dx / distance * vitesse
            objet.vy = dy / distance * vitesse

    def _lancer(self):
        for e in self.ennemis:
            if not callable(getattr(e["objet"], "lancer", None)):
                continue
            if not self.cam - 20 <= e["y"] <= self.cam + _HAUTEUR + 20:
                continue
            boule = self._methode(e["objet"], "lancer", (self.x, self.y), "objet_ou_rien")
            if boule is None:
                continue
            if len(self.boules) >= _MAX_BOULES:
                raise _ErreurEleve(
                    f"Erreur dans {type(e['objet']).__name__}.lancer : il y a plus de {_MAX_BOULES} boules de neige à l'écran. "
                    "Fais attendre tes bonshommes de neige entre deux lancers."
                )
            self.boules.append(
                {
                    "id": self.suivant,
                    "objet": boule,
                    "x": self._lire(boule, "x"),
                    "y": self._lire(boule, "y"),
                    "renvoyee": False,
                    "lanceur": e["id"],
                }
            )
            self.suivant += 1

    def _bouger(self, touche):
        if self.glisse:
            vx = self._appeler("glisser", (self.vx, touche))
            self.vx = max(-_VITESSE_MAX, min(_VITESSE_MAX, vx))
            x = self.x + self.vx
        else:
            x = self._appeler("deplacer", (self.x, touche))
        if x < self.x - 0.01:
            self.dir = -1
        elif x > self.x + 0.01:
            self.dir = 1
        x = self._appeler("traverser", (x,))
        self.bord = (x < 0 and touche == "gauche") or (x > _LARGEUR and touche == "droite")
        self.x = max(0.0, min(float(_LARGEUR), x))

    def _atterrir(self, avant, apres):
        for b in sorted(self.branches, key=lambda b: -b["y"]):
            objet = b["objet"]
            if objet is None:
                args = (self.x, avant, apres, b["x"], b["y"])
                if self._appeler("atterrit", args, "booleen"):
                    return b["id"], b["y"], float(_FORCE_SAUT)
                continue
            if not self._methode(objet, "atterrit", (self.x, avant, apres), "booleen"):
                continue
            force = self._optionnel(objet, "rebond", (), "nombre")
            if force is None:
                force = float(_FORCE_SAUT)
            if force <= 0:
                raise _ErreurEleve(
                    f"Erreur dans {type(objet).__name__}.rebond : rebond() a renvoyé {_saut_nombre_texte(force)}. "
                    "Il faut une force positive, par exemple 15, sinon le lutin traverse la branche."
                )
            self._lire_branche(b)
            return b["id"], b["y"], min(float(_VITESSE_MAX), force)
        if self.vy < 0 and avant >= 0 >= apres:
            return 0, 0.0, float(_FORCE_SAUT)
        return None

    def _rebondi(self):
        self.depuis_rebond = 0
        self.pare = False

    def _perdre(self, cause):
        self.perdu = True
        self.cause = cause

    def _contacts(self, avant, apres):
        for e in list(self.ennemis):
            objet = e["objet"]
            if (
                self.vy < 0
                and callable(getattr(objet, "ecrase", None))
                and self._methode(objet, "ecrase", (self.x, avant, apres), "booleen")
            ):
                self.ennemis.remove(e)
                self.evenements.append(["ecrase", round(e["x"], 1), round(e["y"], 1)])
                self.vy = float(_FORCE_SAUT)
                self._rebondi()
                continue
            if callable(getattr(objet, "touche", None)) and self._methode(
                objet, "touche", (self.x, self.y), "booleen"
            ):
                self._perdre("ennemi")
                return
        for boule in list(self.boules):
            if boule["renvoyee"]:
                for e in self.ennemis:
                    if _math.hypot(e["x"] - boule["x"], e["y"] - boule["y"]) <= _RAYON_IMPACT:
                        self.ennemis.remove(e)
                        self.boules.remove(boule)
                        self.evenements.append(["detruit", round(e["x"], 1), round(e["y"], 1)])
                        break
                continue
            if callable(getattr(boule["objet"], "touche", None)) and self._methode(
                boule["objet"], "touche", (self.x, self.y), "booleen"
            ):
                self._perdre("boule")
                return

    def _parer(self):
        cible = None
        distance = _PORTEE_CONTRE
        for boule in self.boules:
            if boule["renvoyee"] or not callable(getattr(boule["objet"], "renvoyer", None)):
                continue
            ecart = _math.hypot(boule["x"] - self.x, boule["y"] - (self.y + _BUSTE))
            if ecart <= distance:
                cible = boule
                distance = ecart
        if cible is not None:
            self._methode(cible["objet"], "renvoyer", (), "rien")
            cible["renvoyee"] = True
            self._viser(cible)
            self.evenements.append(["contre", round(cible["x"], 1), round(cible["y"], 1)])
            return True
        if not self.avec_parade or self.pare:
            return False
        avant = self.vy
        vy = self._appeler("parade", (self.depuis_rebond, avant))
        if vy <= avant + 1e-9:
            return False
        self.vy = min(float(_VITESSE_MAX), vy)
        self.pare = True
        self.evenements.append(["parade", round(self.x, 1), round(self.y, 1), self.depuis_rebond])
        return True

    def _espace(self, espace):
        if self.recharge > 0:
            self.recharge -= 1
        if not espace:
            return
        if self.recharge > 0:
            self.recharge = _RECHARGE_PARADE
        elif self.pression == 0:
            self.pression = _PRESSION_IMAGES

    def _tenter_parade(self):
        if self.pression == 0 or self.perdu:
            return
        if self._parer():
            self.pression = 0
            return
        self.pression -= 1
        if self.pression == 0:
            self.recharge = _RECHARGE_PARADE
            self.evenements.append(["rate"])

    def avancer(self, touche, espace=False):
        self.depuis_rebond += 1
        self._espace(espace)
        self._animer()
        self._lancer()
        vy = self._appeler("gravite", (self.vy,))
        self.vy = max(-_VITESSE_MAX, min(_VITESSE_MAX, vy))
        self._bouger(touche)
        avant = self.y
        apres = self.y + self.vy
        pose = self._atterrir(avant, apres)
        if pose is not None:
            self.rebonds.append(pose[0])
            self.y = pose[1]
            self.vy = pose[2]
            self._rebondi()
        else:
            self.y = apres
            if self.vy < 0:
                for b in self.branches:
                    if b["solide"] and avant >= b["y"] >= apres and abs(self.x - b["x"]) <= b["largeur"] / 2:
                        self.traverse += 1
        self._contacts(avant, apres)
        self._tenter_parade()
        self.score = self._appeler("calculer_score", (self.score, self.y))
        if self.y > self.cam + _HAUTEUR * _CAM_SUIVI:
            self.cam = self.y - _HAUTEUR * _CAM_SUIVI
        self.branches = [b for b in self.branches if b["y"] > self.cam - 60]
        self.ennemis = [e for e in self.ennemis if e["y"] > self.cam - 120]
        self.boules = [
            b
            for b in self.boules
            if -60 <= b["x"] <= _LARGEUR + 60 and self.cam - 120 <= b["y"] <= self.cam + _HAUTEUR + 120
        ]
        self._generer()
        self.dehors = self.dehors + 1 if self.y + 60 < self.cam else 0
        if not self.perdu and self._appeler("est_tombe", (self.y, self.cam), "booleen"):
            self._perdre("chute")

    def paquet(self, prints, erreur=None):
        rebonds, self.rebonds = self.rebonds, []
        traverse, self.traverse = self.traverse, 0
        evenements, self.evenements = self.evenements, []
        plateformes = [[0, _LARGEUR / 2, 0, _LARGEUR, "sol", True, None]]
        plateformes += [
            [b["id"], round(b["x"], 1), round(b["y"], 1), round(b["largeur"], 1), b["genre"], b["solide"], b["minuteur"]]
            for b in self.branches
        ]
        return _json.dumps(
            {
                "x": round(self.x, 2),
                "y": round(self.y, 2),
                "vy": round(self.vy, 2),
                "dir": self.dir,
                "cam": round(self.cam, 2),
                "score": int(self.score) if self.score > 0 else 0,
                "perdu": self.perdu,
                "cause": self.cause,
                "bord": self.bord,
                "dehors": self.dehors,
                "traverse": traverse,
                "tenue": self.tenue,
                "plateformes": plateformes,
                "ennemis": [[e["id"], round(e["x"], 1), round(e["y"], 1)] for e in self.ennemis],
                "boules": [[b["id"], round(b["x"], 1), round(b["y"], 1), b["renvoyee"]] for b in self.boules],
                "rebonds": rebonds,
                "evenements": evenements,
                "prints": prints,
                "erreur": erreur,
            },
            ensure_ascii=False,
        )


_partie = None


def _demarrer(code):
    global _partie
    _partie = None
    fonctions = {"__name__": "__main__"}
    with _Sortie() as sortie:
        try:
            exec(compile(code, _FICHIER, "exec"), fonctions)
        except KeyboardInterrupt:
            raise
        except BaseException as exc:
            message = "Ton code a planté au lancement.\n" + _saut_erreur(
                exc, _FICHIER, 0, code
            )
            return _json.dumps({"erreur": message, "prints": sortie.lignes()})
        try:
            partie = _Partie(fonctions, code)
        except _ErreurEleve as exc:
            return _json.dumps({"erreur": exc.message, "prints": sortie.lignes()})
    _partie = partie
    return partie.paquet(sortie.lignes())


def _tick(n, touche, espace=False):
    if _partie is None:
        return _json.dumps({"erreur": "Aucune partie en cours.", "prints": []})
    erreur = None
    with _Sortie() as sortie:
        try:
            for image in range(int(n)):
                if _partie.perdu:
                    break
                _partie.avancer(str(touche), bool(espace) and image == 0)
        except _ErreurEleve as exc:
            erreur = exc.message
    return _partie.paquet(sortie.lignes(), erreur)
