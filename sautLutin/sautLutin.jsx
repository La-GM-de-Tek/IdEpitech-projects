import { useEffect, useMemo, useRef, useState } from "react";
import Icon from "../../components/Icon";
import { HAUTEUR, LARGEUR } from "./dessin";
import { creerJeu } from "./jeu";

const MARQUEUR = "__SAUT__";

const CONSEILS = {
  NameError:
    "Un nom est inconnu : vérifie l'orthographe et les majuscules. Si c'est un texte, mets-le entre guillemets.",
  SyntaxError:
    "Python ne comprend pas cette ligne : vérifie les deux-points, les parenthèses et les guillemets.",
  IndentationError:
    "Le décalage en début de ligne n'est pas bon : le code d'une fonction ou d'un if doit être décalé.",
  TypeError:
    "Une valeur n'a pas le bon type, ou une fonction n'a pas reçu le bon nombre de paramètres.",
};

function avecConseil(texte) {
  const type = texte
    .split("\n")
    .at(-1)
    ?.match(/^(\w+Error)\b/)?.[1];
  return CONSEILS[type] ? `${texte}\n\n${CONSEILS[type]}` : texte;
}

function nettoyerErreur(texte, decalage, code) {
  const source = (code ?? "").split("\n");
  const lignes = texte.split("\n");
  const sortie = [];
  for (let i = 0; i < lignes.length; i += 1) {
    const cadre = lignes[i].match(/^(\s*)File "([^"]+)", line (\d+)(.*)$/);
    if (!cadre) {
      if (!lignes[i].startsWith("Traceback")) sortie.push(lignes[i]);
      continue;
    }
    const [, retrait, fichier, numero, reste] = cadre;
    if (fichier === "<exec>" && Number(numero) > decalage) {
      const ligne = Number(numero) - decalage;
      sortie.push(
        `${retrait}Ligne ${ligne}${reste.replace(", in <module>", "")}`,
      );
      const suivante = lignes[i + 1] ?? "";
      const dejaLa = /^\s{4,}\S/.test(suivante) && !/^\s*File "/.test(suivante);
      if (!dejaLa && source[ligne - 1]?.trim())
        sortie.push(`${retrait}    ${source[ligne - 1].trim()}`);
      continue;
    }
    while (
      i + 1 < lignes.length &&
      /^\s{4,}\S/.test(lignes[i + 1]) &&
      !/^\s*File "/.test(lignes[i + 1])
    ) {
      i += 1;
    }
  }
  return avecConseil(sortie.join("\n").trim());
}

function lireExecution(lines, decalage, code) {
  let debut = -1;
  let numero = 0;
  lines.forEach((line, index) => {
    if (line.stream === "system" && line.text.includes("$ run")) {
      debut = index;
      numero += 1;
    }
  });
  if (debut < 0) return null;
  let resultats = null;
  const sortie = [];
  let erreurs = "";
  for (const line of lines.slice(debut + 1)) {
    if (line.stream === "stderr") {
      erreurs += line.text;
      continue;
    }
    for (const texte of line.text.split("\n")) {
      if (texte.startsWith(MARQUEUR)) {
        try {
          resultats = JSON.parse(texte.slice(MARQUEUR.length));
        } catch {
          resultats = null;
        }
      } else if (texte.trim()) {
        sortie.push({ stream: line.stream, text: texte });
      }
    }
  }
  if (!resultats) {
    return {
      numero,
      resultats,
      sortie,
      erreur:
        nettoyerErreur(erreurs, decalage, code) || "Ton code s'est arrêté.",
    };
  }
  for (const texte of erreurs.split("\n")) {
    if (texte.trim()) sortie.push({ stream: "stderr", text: texte });
  }
  return { numero, resultats, sortie, erreur: null };
}

const FINS = {
  ennemi: "S'EST FAIT ATTRAPER !",
  boule: "A PRIS UNE BOULE DE NEIGE !",
};

const TONS = {
  stdout: "var(--text)",
  result: "var(--success)",
  stderr: "var(--warning)",
};

function Carte({ tone, icon, titre, children }) {
  return (
    <div
      className="callout pointer-events-auto w-full max-w-[85%] animate-[pop-in_420ms_cubic-bezier(0.2,0.8,0.2,1)] p-4 shadow-[var(--shadow-md)]"
      style={{
        "--tone": tone,
        background: "color-mix(in oklab, var(--tone) 12%, var(--surface))",
      }}
    >
      <div className="mb-2 flex items-center gap-2 text-xs font-bold tracking-[0.08em]">
        <Icon name={icon} size={15} />
        {titre}
      </div>
      {children}
    </div>
  );
}

export default function SautLutin({ lines, status, onClear, project, code }) {
  const running = status === "running";
  const decalage = useMemo(
    () => (project.beforeCode ?? "").split("\n").length - 1,
    [project.beforeCode],
  );
  const execution = useMemo(
    () => (running ? null : lireExecution(lines, decalage, code)),
    [running, lines, decalage, code],
  );
  const jouable = Boolean(execution?.resultats) && code != null;
  const parade = Boolean(execution?.resultats?.parade);
  const numero = execution?.numero ?? 0;
  const cleResultats = JSON.stringify(execution?.resultats ?? null);

  const zoneRef = useRef(null);
  const sceneRef = useRef(null);
  const canvasRef = useRef(null);
  const jeuRef = useRef(null);
  const [taille, setTaille] = useState({ l: LARGEUR, h: HAUTEUR });
  const [vue, setVue] = useState({
    phase: "accueil",
    actif: false,
    erreur: null,
    indice: null,
    dehors: false,
    nom: null,
    cause: null,
    score: 0,
    record: 0,
    prints: [],
  });

  useEffect(() => {
    const jeu = creerJeu({
      canvas: canvasRef.current,
      scene: sceneRef.current,
      onChange: setVue,
    });
    jeuRef.current = jeu;
    return () => {
      jeu.detruire();
      jeuRef.current = null;
    };
  }, []);

  useEffect(() => {
    const observateur = new ResizeObserver(([entree]) => {
      const { width, height } = entree.contentRect;
      const echelle = Math.min(width / LARGEUR, height / HAUTEUR);
      setTaille({
        l: Math.max(1, Math.floor(LARGEUR * echelle)),
        h: Math.max(1, Math.floor(HAUTEUR * echelle)),
      });
    });
    observateur.observe(zoneRef.current);
    return () => observateur.disconnect();
  }, []);

  useEffect(() => {
    const jeu = jeuRef.current;
    if (!jeu || running) return;
    if (jouable) {
      jeu.demarrer(code, JSON.parse(cleResultats));
      sceneRef.current?.focus({ preventScroll: true });
    } else {
      jeu.arreter();
    }
  }, [numero, jouable, code, running, cleResultats]);

  const rejouer = () => {
    jeuRef.current?.rejouer();
    sceneRef.current?.focus({ preventScroll: true });
  };

  let carte = null;
  if (running) {
    carte = (
      <Carte tone="var(--accent)" icon="scan" titre="VÉRIFICATION">
        <p className="text-sm">Vérification de ton code…</p>
      </Carte>
    );
  } else if (execution?.erreur) {
    carte = (
      <Carte tone="var(--danger)" icon="alert" titre="ERREUR PYTHON">
        <pre className="thin-scroll max-h-60 overflow-auto font-mono text-[13px] leading-relaxed whitespace-pre-wrap">
          {execution.erreur}
        </pre>
      </Carte>
    );
  } else if (vue.phase === "erreur") {
    carte = (
      <Carte tone="var(--danger)" icon="alert" titre="LE JEU S'EST ARRÊTÉ">
        <pre className="thin-scroll max-h-60 overflow-auto font-mono text-[13px] leading-relaxed whitespace-pre-wrap">
          {vue.erreur}
        </pre>
      </Carte>
    );
  } else if (vue.phase === "chargement") {
    carte = (
      <Carte tone="var(--accent)" icon="clock" titre="CHARGEMENT">
        <p className="text-sm">Préparation du jeu…</p>
      </Carte>
    );
  } else if (vue.phase === "perdu") {
    carte = (
      <Carte
        tone="var(--gold)"
        icon="trophy"
        titre={`${(vue.nom ?? "le lutin").toUpperCase()} ${FINS[vue.cause] ?? "EST TOMBÉ !"}`}
      >
        <p className="mb-3 text-sm">
          Score : <strong>{vue.score}</strong> · record :{" "}
          <strong>{vue.record}</strong>
        </p>
        <button onClick={rejouer} className="btn btn-primary btn-sm">
          <Icon name="replay" size={12} />
          Rejouer
          <kbd className="kbd">Espace</kbd>
        </button>
      </Carte>
    );
  } else if (vue.phase === "jeu" && vue.dehors) {
    carte = (
      <Carte
        tone="var(--warning)"
        icon="lightbulb"
        titre="OÙ EST PASSÉ TON LUTIN ?"
      >
        <p className="mb-3 text-sm leading-relaxed">
          Il est tombé sous l'écran, mais la partie continue : complète{" "}
          <strong>est_tombe</strong> (étape 7) pour qu'elle s'arrête.
        </p>
        <button onClick={rejouer} className="btn btn-primary btn-sm">
          <Icon name="replay" size={12} />
          Rejouer
          <kbd className="kbd">Espace</kbd>
        </button>
      </Carte>
    );
  } else if (vue.phase === "jeu" && !vue.actif) {
    carte = (
      <Carte tone="var(--accent)" icon="play" titre="PAUSE">
        <p className="text-sm">Clique sur le jeu pour jouer.</p>
      </Carte>
    );
  } else if (vue.phase === "accueil") {
    carte = (
      <Carte tone="var(--learn)" icon="play" titre="LE SAUT DU LUTIN">
        <p className="text-sm leading-relaxed">
          Aide le lutin à grimper le plus haut possible dans le grand sapin !
          Complète ton code, puis clique sur <strong>Exécuter</strong> pour
          lancer ton jeu.
        </p>
      </Carte>
    );
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col bg-[var(--bg)]">
      <div className="panel-head">
        <span className="panel-title whitespace-nowrap">SAUT DU LUTIN</span>
        <div className="flex items-center gap-2">
          {jouable && (
            <button onClick={rejouer} className="btn btn-ghost btn-sm">
              <Icon name="replay" size={12} />
              Rejouer
            </button>
          )}
          <button onClick={onClear} className="btn btn-ghost btn-sm">
            <Icon name="stop" size={12} />
            Arrêter
          </button>
        </div>
      </div>

      <div className="thin-scroll flex min-h-0 flex-1 flex-wrap gap-4 overflow-auto p-4">
        <div
          ref={zoneRef}
          className="relative flex min-h-[320px] min-w-[220px] flex-[2_1_300px] items-center justify-center"
        >
          <div
            ref={sceneRef}
            tabIndex={0}
            role="application"
            aria-label={`Jeu du Saut du Lutin : flèches gauche et droite pour bouger, Espace pour ${parade ? "parer ou " : ""}rejouer`}
            className="relative overflow-hidden rounded-xl border border-[var(--border)] shadow-[var(--shadow-md)] outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]"
            style={{ width: taille.l, height: taille.h }}
          >
            <canvas
              ref={canvasRef}
              className="absolute inset-0 h-full w-full"
            />
            <div
              role="status"
              aria-live="polite"
              className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center gap-3 p-4"
            >
              {carte}
            </div>
            {vue.indice && vue.phase === "jeu" && (
              <div className="pointer-events-none absolute inset-x-3 top-16 flex justify-center">
                <div
                  className="callout flex items-center gap-2 px-3 py-2 text-center text-xs font-semibold shadow-[var(--shadow-md)]"
                  style={{
                    "--tone": "var(--warning)",
                    background:
                      "color-mix(in oklab, var(--tone) 16%, var(--surface))",
                  }}
                >
                  <Icon name="lightbulb" size={14} />
                  {vue.indice}
                </div>
              </div>
            )}
          </div>
        </div>

        <aside className="flex min-w-[220px] flex-[1_1_220px] flex-col gap-3 text-sm">
          <section className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">
            <h2 className="mb-2 text-xs font-bold tracking-[0.08em] text-[var(--text-muted)]">
              COMMANDES
            </h2>
            <p className="flex flex-wrap items-center gap-1.5 text-[var(--text-muted)]">
              <kbd className="kbd">←</kbd>
              <kbd className="kbd">→</kbd> ou <kbd className="kbd">Q</kbd>
              <kbd className="kbd">D</kbd> pour bouger,{" "}
              <kbd className="kbd">Espace</kbd> pour{" "}
              {parade ? "parer en jeu, et pour rejouer." : "rejouer."}
            </p>
          </section>

          {execution?.sortie.length > 0 && (
            <section className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">
              <h2 className="mb-2 text-xs font-bold tracking-[0.08em] text-[var(--text-muted)]">
                VÉRIFICATION
              </h2>
              <div className="thin-scroll max-h-72 overflow-auto font-mono text-[12.5px] leading-relaxed whitespace-pre-wrap">
                {execution.sortie.map((ligne, index) => (
                  <div key={index} style={{ color: TONS[ligne.stream] }}>
                    {ligne.text}
                  </div>
                ))}
              </div>
            </section>
          )}

          {vue.prints.length > 0 && (
            <section className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">
              <h2 className="mb-2 text-xs font-bold tracking-[0.08em] text-[var(--text-muted)]">
                TES PRINT() PENDANT LE JEU
              </h2>
              <pre className="thin-scroll max-h-48 overflow-auto font-mono text-[12.5px] leading-relaxed whitespace-pre-wrap text-[var(--text)]">
                {vue.prints.join("\n")}
              </pre>
            </section>
          )}
        </aside>
      </div>
    </div>
  );
}
