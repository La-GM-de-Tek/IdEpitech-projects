const PYODIDE_VERSION = "0.28.3";
const INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

importScripts(`${INDEX_URL}pyodide.js`);

let api = null;

async function init(moteur) {
  const pyodide = await loadPyodide({ indexURL: INDEX_URL });
  pyodide.setStdout({ batched: () => {} });
  pyodide.setStderr({ batched: () => {} });
  pyodide.runPython(moteur);
  api = {
    demarrer: pyodide.globals.get("_demarrer"),
    tick: pyodide.globals.get("_tick"),
  };
  self.postMessage({ type: "pret" });
}

function repondre(id, appel) {
  try {
    self.postMessage({ type: "etat", id, data: appel() });
  } catch (error) {
    self.postMessage({
      type: "panne",
      id,
      message: String(error?.message ?? error),
    });
  }
}

self.onmessage = ({ data: msg }) => {
  if (msg.type === "init") {
    init(msg.moteur).catch((error) =>
      self.postMessage({ type: "fatal", message: String(error) }),
    );
    return;
  }
  if (!api) return;
  if (msg.type === "demarrer") repondre(msg.id, () => api.demarrer(msg.code));
  else if (msg.type === "tick")
    repondre(msg.id, () => api.tick(msg.n, msg.touche, Boolean(msg.espace)));
};
