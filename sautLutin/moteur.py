import io as _io
import sys as _sys

_HAUTEUR = 560
_CAM_DEPART = -40.0
_CAM_SUIVI = 0.45
_FICHIER = "<ton code>"
_MAX_PRINTS = 50
_MAX_BRANCHES = 120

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


class _Partie:
    def __init__(self, fonctions, code):
        self.fonctions = fonctions
        self.code = code
        self.tenue = _saut_tenue(fonctions)
        self.glisse = callable(fonctions.get("glisser"))
        self.x = _LARGEUR / 2
        self.y = 0.0
        self.vy = 0.0
        self.vx = 0.0
        self.dir = 1
        self.cam = _CAM_DEPART
        self.score = 0.0
        self.perdu = False
        self.bord = False
        self.dehors = 0
        self.traverse = 0
        self.rebonds = []
        self.branches = []
        self.suivant = 1
        self.haut = 0.0
        self._generer()

    def _appeler(self, nom, args, forme="nombre"):
        valeur, erreur = _saut_appeler(
            self.fonctions, nom, args, _FICHIER, 0, self.code, forme
        )
        if erreur:
            raise _ErreurEleve(f"Erreur dans {nom} : {erreur}")
        return valeur

    def _generer(self):
        limite = self.cam + _HAUTEUR + 150
        while self.haut < limite:
            if len(self.branches) >= _MAX_BRANCHES:
                raise _ErreurEleve(
                    "Erreur dans nouvelle_branche : tes branches sont beaucoup trop serrées, "
                    f"il y en a plus de {_MAX_BRANCHES} sur l'écran. Laisse plus d'espace entre deux branches."
                )
            x, y = self._appeler("nouvelle_branche", (self.haut,), "paire")
            if y <= self.haut:
                appel = _saut_appel_texte("nouvelle_branche", (self.haut,))
                raise _ErreurEleve(
                    f"Erreur dans nouvelle_branche : {appel} a renvoyé y = {_saut_nombre_texte(y)}. "
                    "La nouvelle branche doit être plus haute que la précédente : "
                    f"y doit être plus grand que {_saut_nombre_texte(self.haut)}."
                )
            self.branches.append({"id": self.suivant, "x": x, "y": y})
            self.suivant += 1
            self.haut = y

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
        for branche in sorted(self.branches, key=lambda b: -b["y"]):
            args = (self.x, avant, apres, branche["x"], branche["y"])
            if self._appeler("atterrit", args, "booleen"):
                return branche["id"], branche["y"]
        if self.vy < 0 and avant >= 0 >= apres:
            return 0, 0.0
        return None

    def avancer(self, touche):
        vy = self._appeler("gravite", (self.vy,))
        self.vy = max(-_VITESSE_MAX, min(_VITESSE_MAX, vy))
        self._bouger(touche)
        avant = self.y
        apres = self.y + self.vy
        pose = self._atterrir(avant, apres)
        if pose is not None:
            self.rebonds.append(pose[0])
            self.y = pose[1]
            self.vy = float(_FORCE_SAUT)
        else:
            self.y = apres
            if self.vy < 0:
                for b in self.branches:
                    if avant >= b["y"] >= apres and abs(self.x - b["x"]) <= _DEMI_BRANCHE:
                        self.traverse += 1
        self.score = self._appeler("calculer_score", (self.score, self.y))
        if self.y > self.cam + _HAUTEUR * _CAM_SUIVI:
            self.cam = self.y - _HAUTEUR * _CAM_SUIVI
        self.branches = [b for b in self.branches if b["y"] > self.cam - 60]
        self._generer()
        self.dehors = self.dehors + 1 if self.y + 60 < self.cam else 0
        if self._appeler("est_tombe", (self.y, self.cam), "booleen"):
            self.perdu = True

    def paquet(self, prints, erreur=None):
        rebonds, self.rebonds = self.rebonds, []
        traverse, self.traverse = self.traverse, 0
        plateformes = [[0, _LARGEUR / 2, 0, _LARGEUR, "sol"]]
        plateformes += [
            [b["id"], round(b["x"], 1), round(b["y"], 1), 2 * _DEMI_BRANCHE, "branche"]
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
                "bord": self.bord,
                "dehors": self.dehors,
                "traverse": traverse,
                "tenue": self.tenue,
                "plateformes": plateformes,
                "rebonds": rebonds,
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


def _tick(n, touche):
    if _partie is None:
        return _json.dumps({"erreur": "Aucune partie en cours.", "prints": []})
    erreur = None
    with _Sortie() as sortie:
        try:
            for _ in range(int(n)):
                if _partie.perdu:
                    break
                _partie.avancer(str(touche))
        except _ErreurEleve as exc:
            erreur = exc.message
    return _partie.paquet(sortie.lignes(), erreur)
