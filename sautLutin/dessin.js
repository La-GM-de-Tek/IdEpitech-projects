export const LARGEUR = 360;
export const HAUTEUR = 560;

const BOULES = ["#e63946", "#f4c542", "#3fa7d6", "#c77dff"];
const GUIRLANDE = ["#ff5d6c", "#ffd25a", "#6ee7b7", "#7cc4ff"];
const SANS_BONNET = "#c6cedb";
const SANS_TUNIQUE = "#aeb7c6";
const TENUE_ACCUEIL = { nom: null, bonnet: "#d62839", tunique: "#2f9e4f" };

function hasard(graine) {
  let a = graine >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const borne = (v, min, max) => Math.max(min, Math.min(max, v));
const mod = (v, m) => ((v % m) + m) % m;

function nuance(hex, k) {
  const n = Number.parseInt(hex.slice(1), 16);
  const canal = (decalage) => Math.round(((n >> decalage) & 255) * (1 - k));
  return `rgb(${canal(16)}, ${canal(8)}, ${canal(0)})`;
}

function nouveauFlocon(r, partout) {
  const proche = r() < 0.3;
  return {
    x: r() * LARGEUR,
    y: partout ? r() * HAUTEUR : -6,
    v: proche ? 38 + r() * 30 : 14 + r() * 18,
    t: proche ? 1.6 + r() * 1.2 : 0.7 + r() * 0.8,
    phase: r() * Math.PI * 2,
    ampleur: 8 + r() * 14,
    parallaxe: proche ? 0.9 : 0.45,
  };
}

export function creerDecor() {
  const r = hasard(2412);
  return {
    r,
    etoiles: Array.from({ length: 70 }, () => ({
      x: r() * LARGEUR,
      y: r() * HAUTEUR,
      vitesse: 0.6 + r() * 1.8,
      phase: r() * Math.PI * 2,
      taille: r() < 0.15 ? 1.6 : 0.9,
    })),
    flocons: Array.from({ length: 80 }, () => nouveauFlocon(r, true)),
    particules: [],
    secousses: new Map(),
    camPrecedente: 0,
  };
}

export function etatAccueil() {
  return {
    x: LARGEUR / 2,
    y: 0,
    vy: 0,
    dir: 1,
    cam: -40,
    score: 0,
    tenue: TENUE_ACCUEIL,
    plateformes: [
      [0, LARGEUR / 2, 0, LARGEUR, "sol"],
      [1, 90, 110, 70, "branche"],
      [2, 250, 190, 70, "branche"],
      [3, 140, 290, 70, "branche"],
      [4, 285, 380, 70, "branche"],
      [5, 70, 450, 70, "branche"],
    ],
  };
}

export function ajouterRebonds(decor, etat, ids, temps) {
  for (const id of ids) {
    const p = etat.plateformes.find((plateforme) => plateforme[0] === id);
    if (!p) continue;
    decor.secousses.set(id, temps);
    for (let i = 0; i < 9; i += 1) {
      decor.particules.push({
        x: etat.x + (decor.r() - 0.5) * 26,
        y: p[2] + 2,
        vx: (decor.r() - 0.5) * 110,
        vy: 30 + decor.r() * 70,
        vie: 0,
        duree: 0.35 + decor.r() * 0.3,
        rayon: 1.2 + decor.r() * 1.8,
      });
    }
  }
}

function ciel(ctx, cam, temps) {
  const k = borne(cam / 6000, 0, 1);
  const fond = ctx.createLinearGradient(0, 0, 0, HAUTEUR);
  fond.addColorStop(0, k < 0.5 ? "#0a1230" : "#140c33");
  fond.addColorStop(0.55, "#132656");
  fond.addColorStop(1, "#22407a");
  ctx.fillStyle = fond;
  ctx.fillRect(0, 0, LARGEUR, HAUTEUR);

  ctx.save();
  ctx.globalCompositeOperation = "lighter";
  for (let i = 0; i < 3; i += 1) {
    const base = 70 + i * 38;
    const voile = ctx.createLinearGradient(0, base - 30, 0, base + 60);
    const alpha = 0.07 + 0.16 * k + 0.03 * Math.sin(temps * 0.7 + i);
    const teinte = i === 1 ? "120, 220, 255" : "90, 255, 170";
    voile.addColorStop(0, `rgba(${teinte}, 0)`);
    voile.addColorStop(0.45, `rgba(${teinte}, ${alpha})`);
    voile.addColorStop(1, `rgba(${teinte}, 0)`);
    ctx.fillStyle = voile;
    ctx.beginPath();
    ctx.moveTo(0, base + 60);
    for (let x = 0; x <= LARGEUR; x += 12) {
      const onde =
        Math.sin(x * 0.018 + temps * 0.35 + i * 1.7) * 16 +
        Math.sin(x * 0.041 - temps * 0.22 + i) * 7;
      ctx.lineTo(x, base + onde - 30);
    }
    ctx.lineTo(LARGEUR, base + 60);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();
}

function etoiles(ctx, decor, cam, temps) {
  for (const e of decor.etoiles) {
    const y = mod(e.y + cam * 0.04, HAUTEUR);
    const a = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(temps * e.vitesse + e.phase));
    ctx.fillStyle = `rgba(255, 250, 230, ${a})`;
    ctx.fillRect(e.x, y, e.taille, e.taille);
  }
}

function lune(ctx) {
  const halo = ctx.createRadialGradient(292, 86, 18, 292, 86, 70);
  halo.addColorStop(0, "rgba(255, 246, 210, 0.35)");
  halo.addColorStop(1, "rgba(255, 246, 210, 0)");
  ctx.fillStyle = halo;
  ctx.fillRect(222, 16, 140, 140);
  ctx.fillStyle = "#f7f1d6";
  ctx.beginPath();
  ctx.arc(292, 86, 24, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "rgba(200, 190, 160, 0.45)";
  for (const [dx, dy, r] of [
    [-8, -6, 5],
    [7, 5, 4],
    [-2, 11, 3],
  ]) {
    ctx.beginPath();
    ctx.arc(292 + dx, 86 + dy, r, 0, Math.PI * 2);
    ctx.fill();
  }
}

function sapin(ctx, x, bas, h, couleur, neige) {
  const l = h * 0.62;
  for (let etage = 0; etage < 3; etage += 1) {
    const haut = bas - h + etage * h * 0.24;
    const base = haut + h * 0.42;
    const demi = (l / 2) * (0.55 + etage * 0.22);
    ctx.fillStyle = couleur;
    ctx.beginPath();
    ctx.moveTo(x, haut);
    ctx.lineTo(x + demi, base);
    ctx.lineTo(x - demi, base);
    ctx.closePath();
    ctx.fill();
    if (neige) {
      ctx.fillStyle = neige;
      ctx.beginPath();
      ctx.moveTo(x, haut);
      ctx.lineTo(x + demi * 0.35, haut + h * 0.15);
      ctx.lineTo(x - demi * 0.35, haut + h * 0.15);
      ctx.closePath();
      ctx.fill();
    }
  }
}

function collines(ctx, cam, temps) {
  const loin = HAUTEUR - 150 + cam * 0.35;
  if (loin < HAUTEUR + 40) {
    ctx.fillStyle = "#4d6aa6";
    ctx.beginPath();
    ctx.moveTo(0, HAUTEUR);
    ctx.lineTo(0, loin + 30);
    ctx.quadraticCurveTo(70, loin - 30, 150, loin + 10);
    ctx.quadraticCurveTo(230, loin + 45, 300, loin - 5);
    ctx.quadraticCurveTo(335, loin - 25, LARGEUR, loin);
    ctx.lineTo(LARGEUR, HAUTEUR);
    ctx.closePath();
    ctx.fill();
    for (const [x, d, h] of [
      [40, 8, 34],
      [62, 4, 26],
      [212, 24, 30],
      [330, -2, 36],
    ]) {
      sapin(ctx, x, loin + d, h, "#22365f", null);
    }
  }

  const pres = HAUTEUR - 95 + cam * 0.6;
  if (pres < HAUTEUR + 60) {
    ctx.fillStyle = "#a9bfe3";
    ctx.beginPath();
    ctx.moveTo(0, HAUTEUR);
    ctx.lineTo(0, pres);
    ctx.quadraticCurveTo(90, pres - 40, 190, pres + 5);
    ctx.quadraticCurveTo(280, pres + 40, LARGEUR, pres - 15);
    ctx.lineTo(LARGEUR, HAUTEUR);
    ctx.closePath();
    ctx.fill();

    const cx = 268;
    const cy = pres + 12;
    ctx.fillStyle = "#6b4630";
    ctx.fillRect(cx - 16, cy - 18, 32, 20);
    ctx.fillStyle = "#f4f8ff";
    ctx.beginPath();
    ctx.moveTo(cx - 21, cy - 16);
    ctx.lineTo(cx, cy - 33);
    ctx.lineTo(cx + 21, cy - 16);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = "#5a3a28";
    ctx.fillRect(cx + 7, cy - 34, 5, 10);
    const lueur = 0.75 + 0.25 * Math.sin(temps * 2.3);
    ctx.fillStyle = `rgba(255, 205, 100, ${lueur})`;
    ctx.fillRect(cx - 10, cy - 12, 7, 7);
    ctx.fillRect(cx + 3, cy - 12, 7, 7);
    for (let i = 0; i < 3; i += 1) {
      const t = (temps * 0.4 + i / 3) % 1;
      ctx.fillStyle = `rgba(220, 225, 240, ${0.35 * (1 - t)})`;
      ctx.beginPath();
      ctx.arc(cx + 10 + t * 10, cy - 38 - t * 30, 3 + t * 5, 0, Math.PI * 2);
      ctx.fill();
    }

    for (const [x, d, h] of [
      [28, -14, 46],
      [70, -24, 38],
      [176, 0, 42],
      [330, -12, 50],
    ]) {
      sapin(ctx, x, pres + d + 6, h, "#174a33", "#e9f1ff");
    }
  }
}

function sol(ctx, y) {
  if (y > HAUTEUR + 10) return;
  ctx.fillStyle = "#e7effc";
  ctx.beginPath();
  ctx.moveTo(0, HAUTEUR + 10);
  ctx.lineTo(0, y + 2);
  for (let x = 0; x <= LARGEUR; x += 30) {
    ctx.quadraticCurveTo(x + 15, y - 6, x + 30, y + 2);
  }
  ctx.lineTo(LARGEUR, HAUTEUR + 10);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#c3d3ee";
  ctx.fillRect(0, y + 16, LARGEUR, HAUTEUR);
  ctx.fillStyle = "#b2c5e6";
  ctx.fillRect(0, y + 40, LARGEUR, HAUTEUR);
}

function branche(ctx, p, y, temps, decor) {
  const [id, x, , l] = p;
  const depuis = decor.secousses.get(id);
  let creux = 0;
  if (depuis != null) {
    const t = temps - depuis;
    if (t > 0.3) decor.secousses.delete(id);
    else creux = Math.sin((t / 0.3) * Math.PI) * 4;
  }
  const gauche = x - l / 2;
  const haut = y + creux;

  ctx.fillStyle = "#5a3a22";
  ctx.fillRect(gauche + 6, haut + 6, l - 12, 3);

  ctx.fillStyle = "#1c5f37";
  for (let i = 0; i <= l - 8; i += 7) {
    ctx.beginPath();
    ctx.moveTo(gauche + i, haut + 8);
    ctx.lineTo(gauche + i + 4, haut + 15);
    ctx.lineTo(gauche + i + 8, haut + 8);
    ctx.closePath();
    ctx.fill();
  }
  ctx.beginPath();
  ctx.roundRect(gauche, haut + 1, l, 10, 5);
  ctx.fill();
  ctx.fillStyle = "#2d8a50";
  ctx.beginPath();
  ctx.roundRect(gauche + 4, haut + 3, l - 8, 4, 2);
  ctx.fill();

  ctx.fillStyle = "#f4f8ff";
  ctx.beginPath();
  ctx.moveTo(gauche + 1, haut + 4);
  const bosses = Math.max(3, Math.round(l / 14));
  const pas = (l - 2) / bosses;
  for (let i = 0; i < bosses; i += 1) {
    const x0 = gauche + 1 + i * pas;
    ctx.quadraticCurveTo(
      x0 + pas / 2,
      haut - 5 - ((id + i) % 2) * 2,
      x0 + pas,
      haut + 3,
    );
  }
  ctx.lineTo(gauche + l - 3, haut + 6);
  ctx.lineTo(gauche + 3, haut + 6);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#cddcf3";
  ctx.fillRect(gauche + 4, haut + 5, l - 8, 1.5);

  if (id % 3 === 1) {
    const bx = gauche + 12 + ((id * 37) % Math.max(1, l - 24));
    const by = haut + 22 + Math.sin(temps * 2 + id) * 0.8;
    ctx.strokeStyle = "rgba(240, 220, 160, 0.8)";
    ctx.lineWidth = 0.8;
    ctx.beginPath();
    ctx.moveTo(bx, haut + 10);
    ctx.lineTo(bx, by - 4);
    ctx.stroke();
    ctx.fillStyle = BOULES[id % BOULES.length];
    ctx.beginPath();
    ctx.arc(bx, by, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255, 255, 255, 0.75)";
    ctx.beginPath();
    ctx.arc(bx - 1.5, by - 1.5, 1.3, 0, Math.PI * 2);
    ctx.fill();
  } else if (id % 3 === 2) {
    for (let i = 0; i < Math.floor(l / 11); i += 1) {
      const lx = gauche + 6 + i * 11;
      const ly = haut + 10 + (i % 2) * 2;
      const allume =
        0.45 + 0.55 * (0.5 + 0.5 * Math.sin(temps * 3 + i * 1.3 + id));
      ctx.fillStyle = GUIRLANDE[(i + id) % GUIRLANDE.length];
      ctx.globalAlpha = allume;
      ctx.beginPath();
      ctx.arc(lx, ly, 1.8, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = allume * 0.25;
      ctx.beginPath();
      ctx.arc(lx, ly, 4.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1;
    }
  }
}

function lutin(ctx, x, y, dir, vy, temps, tenue) {
  const bonnet = tenue?.bonnet ?? SANS_BONNET;
  const tunique = tenue?.tunique ?? SANS_TUNIQUE;
  const etirement = borne(vy * 0.012, -0.12, 0.18);
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(dir * (1 - etirement * 0.5), 1 + etirement);

  for (const jambe of [-6, 1]) {
    ctx.fillStyle = "#f8f8f8";
    ctx.fillRect(jambe, -13, 5, 11);
    ctx.fillStyle = bonnet;
    for (let s = -12; s < -2; s += 4) ctx.fillRect(jambe, s, 5, 2);
    ctx.fillStyle = nuance(bonnet, 0.45);
    ctx.beginPath();
    ctx.ellipse(jambe + 3.5, -1.5, 5, 2.4, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#f4c542";
    ctx.beginPath();
    ctx.arc(jambe + 8.5, -3, 1.4, 0, Math.PI * 2);
    ctx.fill();
  }

  const leve = vy > 4;
  ctx.strokeStyle = tunique;
  ctx.lineWidth = 3.5;
  ctx.lineCap = "round";
  for (const cote of [-1, 1]) {
    const mainX = cote * (leve ? 13 : 12);
    const mainY = leve ? -38 : -18;
    ctx.beginPath();
    ctx.moveTo(cote * 7, -25);
    ctx.lineTo(mainX, mainY);
    ctx.stroke();
    ctx.fillStyle = "#f6c9a3";
    ctx.beginPath();
    ctx.arc(mainX, mainY, 2.2, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.fillStyle = tunique;
  ctx.beginPath();
  ctx.moveTo(-7, -28);
  ctx.lineTo(7, -28);
  ctx.lineTo(10.5, -12);
  for (let i = 0; i < 4; i += 1) {
    const x0 = 10.5 - i * 5.25;
    ctx.lineTo(x0 - 2.6, -9);
    ctx.lineTo(x0 - 5.25, -12);
  }
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = nuance(tunique, 0.2);
  ctx.fillRect(-7, -24, 3, 10);
  ctx.fillStyle = "#2b2b2b";
  ctx.fillRect(-9, -18.5, 18, 3);
  ctx.strokeStyle = "#f4c542";
  ctx.lineWidth = 1;
  ctx.strokeRect(-2.5, -19, 5, 4);
  ctx.fillStyle = bonnet;
  for (let i = -6; i <= 6; i += 4) {
    ctx.beginPath();
    ctx.moveTo(i - 2, -28);
    ctx.lineTo(i + 2, -28);
    ctx.lineTo(i, -24.5);
    ctx.closePath();
    ctx.fill();
  }

  ctx.fillStyle = "#f6c9a3";
  for (const cote of [-1, 1]) {
    ctx.beginPath();
    ctx.moveTo(cote * 7, -37);
    ctx.lineTo(cote * 14, -42);
    ctx.lineTo(cote * 7.5, -32);
    ctx.closePath();
    ctx.fill();
  }
  ctx.beginPath();
  ctx.arc(0, -34, 8.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "rgba(240, 120, 130, 0.5)";
  ctx.beginPath();
  ctx.arc(-1.5, -31.5, 2, 0, Math.PI * 2);
  ctx.arc(7, -31.5, 1.6, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#1d1d2b";
  const cligne = mod(temps, 3.7) < 0.12;
  for (const ox of [1.5, 5.5]) {
    ctx.beginPath();
    ctx.ellipse(ox, -35.5, 1.2, cligne ? 0.2 : 1.6, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.strokeStyle = "#7a3b2e";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.arc(3.5, -32, 2.2, 0.15 * Math.PI, 0.85 * Math.PI);
  ctx.stroke();

  const pointe = borne(-vy * 0.35, -5, 7);
  ctx.fillStyle = bonnet;
  ctx.beginPath();
  ctx.moveTo(-9, -40);
  ctx.quadraticCurveTo(-3, -52, -14, -56 + pointe);
  ctx.quadraticCurveTo(3, -52, 9, -40);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#ffffff";
  ctx.beginPath();
  ctx.arc(-14, -56 + pointe, 3.2, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.roundRect(-10, -42.5, 20, 5, 2.5);
  ctx.fill();

  ctx.restore();
}

function particules(ctx, decor, cam, dt) {
  ctx.fillStyle = "#ffffff";
  decor.particules = decor.particules.filter((p) => {
    p.vie += dt;
    if (p.vie > p.duree) return false;
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.vy -= 260 * dt;
    ctx.globalAlpha = 1 - p.vie / p.duree;
    ctx.beginPath();
    ctx.arc(p.x, HAUTEUR - (p.y - cam), p.rayon, 0, Math.PI * 2);
    ctx.fill();
    return true;
  });
  ctx.globalAlpha = 1;
}

function neige(ctx, decor, cam, dt, temps) {
  const montee = cam - decor.camPrecedente;
  decor.camPrecedente = cam;
  for (const f of decor.flocons) {
    f.y += f.v * dt + montee * f.parallaxe;
    f.x += Math.cos(temps * 0.8 + f.phase) * f.ampleur * dt;
    if (f.y > HAUTEUR + 6) Object.assign(f, nouveauFlocon(decor.r, false));
    if (f.y < -10) f.y = HAUTEUR + 5;
    f.x = mod(f.x, LARGEUR);
    ctx.fillStyle = `rgba(255, 255, 255, ${f.parallaxe > 0.5 ? 0.9 : 0.55})`;
    ctx.beginPath();
    ctx.arc(f.x, f.y, f.t, 0, Math.PI * 2);
    ctx.fill();
  }
}

function texte(ctx, contenu, x, y, taille, align) {
  ctx.font = `700 ${taille}px system-ui, sans-serif`;
  ctx.textAlign = align;
  ctx.fillStyle = "rgba(5, 10, 30, 0.55)";
  ctx.fillText(contenu, x + 1, y + 1.5);
  ctx.fillStyle = "#ffffff";
  ctx.fillText(contenu, x, y);
}

export function dessiner(ctx, decor, etat, { dt, temps, record, hud }) {
  const echelle = ctx.canvas.width / LARGEUR;
  ctx.setTransform(echelle, 0, 0, echelle, 0, 0);
  const cam = etat.cam;
  const ecranY = (y) => HAUTEUR - (y - cam);

  ciel(ctx, cam, temps);
  etoiles(ctx, decor, cam, temps);
  lune(ctx);
  collines(ctx, cam, temps);

  for (const p of etat.plateformes) {
    if (p[4] === "sol") sol(ctx, ecranY(p[2]));
    else branche(ctx, p, ecranY(p[2]), temps, decor);
  }

  particules(ctx, decor, cam, dt);
  for (const decalage of [0, -LARGEUR, LARGEUR]) {
    const x = etat.x + decalage;
    if (x < -30 || x > LARGEUR + 30) continue;
    lutin(ctx, x, ecranY(etat.y), etat.dir, etat.vy, temps, etat.tenue);
  }
  if (etat.tenue?.nom) {
    const x = borne(etat.x, 40, LARGEUR - 40);
    texte(ctx, etat.tenue.nom, x, ecranY(etat.y) - 80, 11, "center");
  }
  neige(ctx, decor, cam, dt, temps);

  if (hud) {
    texte(ctx, "SCORE", 14, 24, 10, "left");
    texte(ctx, `${etat.score ?? 0}`, 14, 46, 20, "left");
    if (record > 0) {
      texte(ctx, "RECORD", LARGEUR - 14, 24, 10, "right");
      texte(ctx, `${record}`, LARGEUR - 14, 46, 20, "right");
    }
  }
}
