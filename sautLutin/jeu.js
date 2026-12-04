import commun from "./commun.py?raw";
import moteur from "./moteur.py?raw";
import sonParade from "./assets/parade.ogg";
import {
  ajouterEvenements,
  ajouterRebonds,
  creerDecor,
  dessiner,
  etatAccueil,
} from "./dessin";

const PAS_MS = 1000 / 60;
const LIMITE_TICK_MS = 2500;
const LIMITE_DEMARRAGE_MS = 6000;
const DUREE_INDICE_MS = 7000;
const IMAGES_DEHORS = 45;
const MAX_PRINTS = 40;
const GEL_PARADE_MS = 170;
const GEL_COUP_MS = 60;
const RATES_AVANT_CONSEIL = 4;
const GAUCHE = new Set(["arrowleft", "q", "a"]);
const DROITE = new Set(["arrowright", "d"]);

const INDICES = [
  [
    "gravite",
    "Ton lutin ne saute pas : complète la fonction gravite (étape 2).",
  ],
  [
    "deplacer",
    "Les flèches ne font rien : complète la fonction deplacer (étape 3).",
  ],
  [
    "atterrit",
    "Ton lutin passe à travers les branches : complète la fonction atterrit (étape 4).",
  ],
  [
    "branches",
    "Trop facile ? Les branches sont toutes alignées : place-les au hasard avec nouvelle_branche (étape 5).",
  ],
  [
    "traverser",
    "Ton lutin est bloqué au bord : complète traverser (étape 6) pour qu'il passe de l'autre côté.",
  ],
  ["fin", "Ton score reste à 0 : complète calculer_score (étape 7)."],
];

const CONSEIL_PARADE =
  "Pour parer, appuie sur Espace pile au moment où ton lutin rebondit !";

const partage = { worker: null, pret: false, ecoute: null };

function lancerWorker() {
  partage.pret = false;
  const worker = new Worker(new URL("./jeu.worker.js", import.meta.url));
  worker.onmessage = ({ data }) => {
    if (worker !== partage.worker) return;
    if (data.type === "pret") partage.pret = true;
    if (data.type === "fatal") partage.worker = null;
    partage.ecoute?.(data);
  };
  worker.onerror = (event) => {
    if (worker !== partage.worker) return;
    partage.worker = null;
    partage.ecoute?.({ type: "fatal", message: event.message ?? "" });
  };
  worker.postMessage({ type: "init", moteur: commun + moteur });
  partage.worker = worker;
}

function relancerWorker() {
  partage.worker?.terminate();
  partage.worker = null;
  lancerWorker();
}

export function creerJeu({ canvas, scene, onChange }) {
  const ctx = canvas.getContext("2d");
  const decor = creerDecor();
  let etat = etatAccueil();
  let phase = "accueil";
  let actif = document.activeElement === scene;
  let code = null;
  let resultats = {};
  let enAttente = null;
  let requete = null;
  let prochainId = 1;
  let accumulateur = 0;
  let dernier = performance.now();
  let record = 0;
  let erreur = null;
  let indice = null;
  let finIndice = 0;
  let dehors = false;
  let prints = [];
  let printsAEnvoyer = false;
  let dernierEnvoiPrints = 0;
  let animation = 0;
  let espace = false;
  let gelJusqua = 0;
  let horloge = 0;
  const son = typeof Audio === "function" ? new Audio(sonParade) : null;
  if (son) son.preload = "auto";
  const vus = new Set();
  const compteurs = {};
  const touches = [];

  const signaler = () =>
    onChange({
      phase,
      actif,
      erreur,
      indice,
      dehors,
      nom: etat.tenue?.nom ?? null,
      cause: etat.cause ?? null,
      score: etat.score ?? 0,
      record,
      prints,
    });

  const toucheActuelle = () => touches.at(-1) ?? "aucune";

  function remettreCompteurs() {
    Object.assign(compteurs, {
      immobile: 0,
      flechesSansEffet: 0,
      traversees: 0,
      rebondsBranches: 0,
      auBord: 0,
      parades: 0,
      rates: 0,
    });
  }

  function envoyer(type, contenu) {
    const id = prochainId;
    prochainId += 1;
    requete = { id, type, debut: performance.now(), ...contenu };
    partage.worker.postMessage({ type, id, ...contenu });
  }

  function echouer(message) {
    phase = "erreur";
    erreur = message;
    requete = null;
    dehors = false;
    signaler();
  }

  function ajouterPrints(lignes) {
    if (!lignes?.length) return;
    prints = [...prints, ...lignes].slice(-MAX_PRINTS);
    printsAEnvoyer = true;
  }

  function montrerIndice(texte) {
    indice = texte;
    finIndice = performance.now() + DUREE_INDICE_MS;
    signaler();
  }

  function jouerSon() {
    if (!son) return;
    son.currentTime = 0;
    son.volume = 0.5;
    son.play().catch(() => {});
  }

  function geler(duree) {
    gelJusqua = Math.max(gelJusqua, performance.now() + duree);
  }

  function reagir(evenements = []) {
    for (const [type] of evenements) {
      if (type === "parade" || type === "contre") {
        compteurs.parades += 1;
        geler(GEL_PARADE_MS);
        jouerSon();
      } else if (type === "ecrase" || type === "detruit") {
        geler(GEL_COUP_MS);
      } else if (type === "rate") {
        compteurs.rates += 1;
      }
    }
  }

  function surveiller(suivant, demande) {
    const n = demande.n;
    const c = compteurs;
    c.immobile = suivant.y === 0 && suivant.vy === 0 ? c.immobile + n : 0;
    if (demande.touche !== "aucune") {
      const surPlace = Math.abs(suivant.x - etat.x) < 0.01 && !suivant.bord;
      c.flechesSansEffet = surPlace ? c.flechesSansEffet + n : 0;
    }
    c.traversees += suivant.traverse;
    c.rebondsBranches += suivant.rebonds.filter((id) => id !== 0).length;
    c.auBord = suivant.bord ? c.auBord + n : 0;
    const declencheurs = {
      gravite: c.immobile > 90,
      deplacer: c.flechesSansEffet > 45,
      atterrit: c.traversees >= 2,
      branches: c.rebondsBranches >= 8,
      traverser: c.auBord > 30,
      fin: c.rebondsBranches >= 5 && suivant.score === 0,
    };
    const prochaine = INDICES.find(([etape]) => !resultats[etape]);
    if (!indice && prochaine) {
      const [etape, texte] = prochaine;
      if (declencheurs[etape] && !vus.has(etape)) {
        vus.add(etape);
        montrerIndice(texte);
      }
    }
    if (
      !indice &&
      resultats.parade &&
      !vus.has("parade") &&
      c.parades === 0 &&
      c.rates >= RATES_AVANT_CONSEIL
    ) {
      vus.add("parade");
      montrerIndice(CONSEIL_PARADE);
    }
    const sorti = suivant.dehors > IMAGES_DEHORS;
    if (sorti !== dehors) {
      dehors = sorti;
      signaler();
    }
  }

  function recevoir(message) {
    if (message.type === "pret") {
      if (enAttente != null) {
        const suivant = enAttente;
        enAttente = null;
        demarrer(suivant.code, suivant.resultats);
      }
      return;
    }
    if (message.type === "fatal") {
      enAttente = null;
      echouer(
        "Le moteur du jeu n'a pas pu se charger. Vérifie ta connexion internet, puis clique sur Exécuter.",
      );
      return;
    }
    if (!requete || message.id !== requete.id) return;
    const demande = requete;
    requete = null;
    if (message.type === "panne") {
      echouer(`Le moteur du jeu a eu un problème :\n${message.message}`);
      return;
    }
    const data = JSON.parse(message.data);
    ajouterPrints(data.prints);
    if (data.erreur) {
      echouer(data.erreur);
      return;
    }
    reagir(data.evenements);
    if (demande.type === "tick") surveiller(data, demande);
    ajouterRebonds(decor, data, data.rebonds, horloge);
    ajouterEvenements(decor, data.evenements, performance.now() / 1000);
    etat = data;
    record = Math.max(record, data.score);
    if (demande.type === "demarrer") {
      phase = "jeu";
      signaler();
    } else if (data.perdu) {
      phase = "perdu";
      dehors = false;
      signaler();
    }
  }

  function demarrer(nouveau, nouveauxResultats = resultats) {
    code = nouveau;
    resultats = nouveauxResultats ?? {};
    erreur = null;
    indice = null;
    dehors = false;
    prints = [];
    espace = false;
    gelJusqua = 0;
    vus.clear();
    remettreCompteurs();
    decor.particules.length = 0;
    decor.textes.length = 0;
    decor.flash = null;
    decor.secousse = null;
    requete = null;
    phase = "chargement";
    if (!partage.worker) lancerWorker();
    if (!partage.pret) {
      enAttente = { code: nouveau, resultats };
      signaler();
      return;
    }
    envoyer("demarrer", { code: nouveau });
    signaler();
  }

  function rejouer() {
    if (code != null) demarrer(code);
  }

  function arreter() {
    code = null;
    enAttente = null;
    requete = null;
    erreur = null;
    indice = null;
    dehors = false;
    prints = [];
    etat = etatAccueil();
    phase = "accueil";
    signaler();
  }

  function bloque() {
    relancerWorker();
    echouer(
      "Ton code met trop de temps à répondre : une boucle ne s'arrête peut-être jamais. Corrige-la, puis clique sur Exécuter.",
    );
  }

  function boucle(maintenant) {
    const dt = Math.min(100, maintenant - dernier);
    dernier = maintenant;
    const gele = maintenant < gelJusqua;
    const fige = gele || phase === "perdu" || (phase === "jeu" && !actif);
    if (!fige) horloge += dt / 1000;
    if (requete) {
      const limite =
        requete.type === "demarrer" ? LIMITE_DEMARRAGE_MS : LIMITE_TICK_MS;
      if (maintenant - requete.debut > limite) bloque();
    }
    if (phase === "jeu" && actif && !gele) {
      accumulateur += dt;
      if (!requete && accumulateur >= PAS_MS) {
        const n = Math.min(4, Math.floor(accumulateur / PAS_MS));
        accumulateur = Math.min(accumulateur - n * PAS_MS, PAS_MS * 4);
        envoyer("tick", { n, touche: toucheActuelle(), espace });
        espace = false;
      }
    } else {
      accumulateur = 0;
    }
    if (indice && maintenant > finIndice) {
      indice = null;
      signaler();
    }
    if (printsAEnvoyer && maintenant - dernierEnvoiPrints > 300) {
      printsAEnvoyer = false;
      dernierEnvoiPrints = maintenant;
      signaler();
    }
    dessiner(ctx, decor, etat, {
      dt: fige ? 0 : dt / 1000,
      temps: horloge,
      fige,
      reel: maintenant / 1000,
      record,
      hud: phase !== "accueil",
    });
    animation = requestAnimationFrame(boucle);
  }

  function surTouche(event, appuye) {
    const touche = event.key.toLowerCase();
    const sens = GAUCHE.has(touche)
      ? "gauche"
      : DROITE.has(touche)
        ? "droite"
        : null;
    if (sens) {
      event.preventDefault();
      const index = touches.indexOf(sens);
      if (index >= 0) touches.splice(index, 1);
      if (appuye) touches.push(sens);
      return;
    }
    if (appuye && (event.key === " " || event.key === "Enter")) {
      event.preventDefault();
      if (event.repeat) return;
      if (phase === "perdu" || dehors) rejouer();
      else if (phase === "jeu" && event.key === " ") espace = true;
    }
  }

  const appui = (event) => surTouche(event, true);
  const relache = (event) => surTouche(event, false);
  const focus = () => {
    actif = true;
    signaler();
  };
  const flou = () => {
    actif = false;
    touches.length = 0;
    signaler();
  };

  const redimension = new ResizeObserver(([entree]) => {
    const ratio = window.devicePixelRatio || 1;
    canvas.width = Math.max(1, Math.round(entree.contentRect.width * ratio));
    canvas.height = Math.max(1, Math.round(entree.contentRect.height * ratio));
  });

  remettreCompteurs();
  scene.addEventListener("keydown", appui);
  scene.addEventListener("keyup", relache);
  scene.addEventListener("focus", focus);
  scene.addEventListener("blur", flou);
  redimension.observe(canvas);
  partage.ecoute = recevoir;
  if (!partage.worker) lancerWorker();
  animation = requestAnimationFrame(boucle);

  return {
    demarrer,
    rejouer,
    arreter,
    detruire() {
      cancelAnimationFrame(animation);
      redimension.disconnect();
      scene.removeEventListener("keydown", appui);
      scene.removeEventListener("keyup", relache);
      scene.removeEventListener("focus", focus);
      scene.removeEventListener("blur", flou);
      if (partage.ecoute === recevoir) partage.ecoute = null;
    },
  };
}
