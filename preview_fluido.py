
import http.server
import os
import socketserver
import sys
import threading
import webbrowser

PORT = 8765

HUD_HTML = """    <div id="hud">Sim: <b id="simInfo">-</b> &nbsp;|&nbsp; Salida: <b>1280x720</b> &nbsp;|&nbsp; FPS: <b id="fps">60</b> &nbsp;|&nbsp; Logo activo: <b id="activeLogo">-</b></div>"""

PANEL_HTML = """  <div id="panel">
    <div>
      <h1> 2D TOPs </h1>
    </div>

    <div class="group">
      <div class="row" style="align-items:center">
        <span class="group-title">Pantalla de Salida</span>
        <span class="out-badge" id="outStatus">Sin abrir</span>
      </div>
      <button type="button" class="primary-btn" id="openVisualBtn">Abrir ventana solo visual (/visual)</button>
      <button type="button" class="blackout-btn" id="blackoutBtn" title="Atajo: tecla B">Blackout (Fundir a negro)</button>
      <label>
        <div class="row"><span>Brillo maestro (Proyector)</span><span class="val" id="v_master">1.00</span></div>
        <input type="range" id="p_master" min="0.0" max="1.0" step="0.01" value="1.00">
      </label>
      <label>
        <div class="row"><span>Viñeta de bordes (ocultar marco)</span><span class="val" id="v_vignette">0.75</span></div>
        <input type="range" id="p_vignette" min="0.0" max="1.0" step="0.05" value="0.75">
      </label>
      <p class="hint">Sin UI en /visual. Arrástrala al proyector y haz doble clic (o tecla F) para pantalla completa.</p>
    </div>

    <div class="group">
      <div class="group-title">Tus Logos (Movie File In + Switch)</div>
      <label class="file-btn">
        Agregar logos (PNG/JPG/SVG) - sin límite
        <input type="file" id="fileInput" accept="image/*" multiple>
      </label>
      <div class="logo-toolbar">
        <span class="logo-count" id="logoCount">-</span>
        <button type="button" id="rotAll" title="Meter todos los logos en la rotación">Todos</button>
        <button type="button" id="rotNone" title="Sacar todos los logos de la rotación">Ninguno</button>
        <button type="button" id="restoreExamples" title="Volver a los 5 logos geométricos de ejemplo">Ejemplos</button>
      </div>
      <div class="logo-grid" id="logoGrid"></div>
      <p class="hint">Clic en una miniatura para mostrar ese logo. Marca "Rot." en los que quieras que vayan rotando.</p>
      <label>
        <div class="row"><span>Velocidad de cambio de logo</span><span class="val" id="v_switch">0.22</span></div>
        <input type="range" id="p_switch" min="0" max="1.0" step="0.01" value="0.22">
      </label>
      <p class="hint">En 0 el logo elegido se queda fijo.</p>
      <label>
        <div class="row"><span>Pulso de disolución</span><span class="val" id="v_pulse">1.20</span></div>
        <input type="range" id="p_pulse" min="0.0" max="3.0" step="0.05" value="1.20">
      </label>
      <label>
        <div class="row"><span>Tamaño del logo</span><span class="val" id="v_lscale">1.00</span></div>
        <input type="range" id="p_lscale" min="0.30" max="1.40" step="0.05" value="1.00">
      </label>
      <label>
        <div class="row"><span>Altura del logo (Posición Y)</span><span class="val" id="v_lposy">0.00</span></div>
        <input type="range" id="p_lposy" min="-0.35" max="0.35" step="0.01" value="0.00">
      </label>
    </div>

    <div class="group">
      <div class="group-title">Bucle de Fluido (Feedback + Displace)</div>
      <label>
        <div class="row"><span>Feedback Opacity (Level)</span><span class="val" id="v_decay">0.978</span></div>
        <input type="range" id="p_decay" min="0.90" max="0.995" step="0.001" value="0.978">
      </label>
      <label>
        <div class="row"><span>Displace Weight</span><span class="val" id="v_disp">0.009</span></div>
        <input type="range" id="p_disp" min="0.001" max="0.030" step="0.001" value="0.009">
      </label>
      <label>
        <div class="row"><span>Noise Period (escala olas)</span><span class="val" id="v_period">2.5</span></div>
        <input type="range" id="p_period" min="0.8" max="6.0" step="0.1" value="2.5">
      </label>
      <label>
        <div class="row"><span>Noise Speed (Translate Z)</span><span class="val" id="v_nspeed">0.25</span></div>
        <input type="range" id="p_nspeed" min="0.02" max="1.0" step="0.01" value="0.25">
      </label>
      <label>
        <div class="row"><span>Empuje propio (Tinta/Vórtice)</span><span class="val" id="v_swirl">0.35</span></div>
        <input type="range" id="p_swirl" min="0.0" max="1.0" step="0.05" value="0.35">
      </label>
    </div>

    <div class="group">
      <div class="group-title">Acabado Líquido 2D (Lookup + Slope)</div>
      <label>
        <span>Paleta (Ramp + Lookup TOP)</span>
        <select id="p_palette">
          <option value="0">Ciber-Tinta (Cian / Violeta / Blanco)</option>
          <option value="1">Mercurio / Metal Líquido</option>
          <option value="2">Magma / Oro Fundido</option>
          <option value="3">Ácido Bio-Fluido</option>
        </select>
      </label>
      <label>
        <div class="row"><span>Transición de paleta (seg)</span><span class="val" id="v_palfade">2.0</span></div>
        <input type="range" id="p_palfade" min="0.0" max="8.0" step="0.1" value="2.0">
      </label>
      <label>
        <div class="row"><span>Slope Strength (Brillo 3D)</span><span class="val" id="v_slope">12.0</span></div>
        <input type="range" id="p_slope" min="0.0" max="30.0" step="0.5" value="12.0">
      </label>
      <button type="button" id="resetBtn">Limpiar fluido (Reset Feedback)</button>
    </div>

    <div class="group">
      <div class="group-title">Rendimiento</div>
      <label>
        <span>Calidad de simulación</span>
        <select id="p_quality">
          <option value="high">Alta (1280x720)</option>
          <option value="mid" selected>Equilibrada (960x540)</option>
          <option value="low">Ligera (640x360) - máquinas muy modestas</option>
        </select>
      </label>
      <label class="inline-check">
        <input type="checkbox" id="p_eco" checked>
        <span>Modo Eco en Control (30 FPS local si Salida activa)</span>
      </label>
    </div>
  </div>"""

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>__TITLE__</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body { background: #0b0c10; color: #e5e7eb; display: flex; height: 100vh; width: 100vw; overflow: hidden; }
  body.visual-only { background: #000; cursor: none; user-select: none; }
  #canvas-wrap { flex: 1; display: flex; align-items: center; justify-content: center; background: #050507; position: relative; }
  body.visual-only #canvas-wrap { width: 100vw; height: 100vh; background: #000; }
  canvas { width: 100%; height: 100%; object-fit: contain; display: block; }
  body.visual-only canvas { object-fit: cover; }
  #hud { position: absolute; top: 14px; left: 16px; background: rgba(15,17,23,0.78); backdrop-filter: blur(8px);
         padding: 8px 12px; border-radius: 8px; border: 1px solid #262936; font-size: 12px; color: #9ca3af; }
  #hud b { color: #38bdf8; }
  #fatal { display: none; position: absolute; inset: 0; align-items: center; justify-content: center; padding: 40px;
           text-align: center; font-size: 15px; line-height: 1.5; color: #fca5a5; background: #050507; }
  body.visual-only #fatal { display: none !important; }
  #panel { width: 330px; background: #12141c; border-left: 1px solid #232734; padding: 18px; overflow-y: auto; display: flex; flex-direction: column; gap: 14px; }
  h1 { font-size: 15px; font-weight: 600; color: #f3f4f6; }
  p.sub { font-size: 12px; color: #9ca3af; line-height: 1.4; }
  .group { background: #181b26; border: 1px solid #252a3a; border-radius: 10px; padding: 12px; display: flex; flex-direction: column; gap: 10px; }
  .group-title { font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: #38bdf8; font-weight: 600; }
  label { display: flex; flex-direction: column; gap: 4px; font-size: 12px; color: #d1d5db; }
  .row { display: flex; justify-content: space-between; }
  .val { color: #38bdf8; font-variant-numeric: tabular-nums; font-family: monospace; }
  input[type="range"] { width: 100%; accent-color: #38bdf8; cursor: pointer; }
  select, button, .file-btn {
    background: #222738; color: #f3f4f6; border: 1px solid #333a52; border-radius: 7px;
    padding: 8px 10px; font-size: 12px; cursor: pointer; text-align: center;
  }
  button:hover, .file-btn:hover { background: #2c334a; border-color: #38bdf8; }
  .primary-btn { background: #0369a1; border-color: #0284c7; font-weight: 600; }
  .primary-btn:hover { background: #0284c7; border-color: #38bdf8; }
  .blackout-btn { background: #1f2433; border-color: #374151; font-weight: 600; }
  .blackout-btn.active { background: #991b1b; border-color: #ef4444; color: #fff; }
  .out-badge { font-size: 10px; padding: 2px 7px; border-radius: 999px; background: #222738; color: #9ca3af; border: 1px solid #333a52; }
  .out-badge.live { background: rgba(16, 185, 129, 0.16); color: #34d399; border-color: #059669; }
  .out-badge.err { background: rgba(239, 68, 68, 0.18); color: #fca5a5; border-color: #dc2626; }
  label.inline-check { flex-direction: row; align-items: center; gap: 8px; cursor: pointer; font-size: 12px; color: #d1d5db; }
  input[type="file"] { display: none; }
  .hint { font-size: 11px; color: #6b7280; line-height: 1.35; }
  .logo-toolbar { display: flex; gap: 5px; align-items: center; }
  .logo-toolbar button { padding: 5px 7px; font-size: 11px; }
  .logo-count { flex: 1; font-size: 11px; color: #9ca3af; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .logo-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; max-height: 280px; overflow-y: auto; padding-right: 2px; }
  .logo-tile { background: #0b0c10; border: 1px solid #2e354b; border-radius: 7px; padding: 4px; display: flex; flex-direction: column; gap: 3px; }
  .logo-tile.active { border-color: #38bdf8; box-shadow: 0 0 0 1px #38bdf8; }
  .logo-tile.off .thumb { opacity: 0.35; }
  .thumb { width: 100%; aspect-ratio: 16 / 9; display: block; cursor: pointer; border-radius: 4px; background: #141824; }
  .tile-name { font-size: 10px; color: #9ca3af; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .tile-row { display: flex; align-items: center; justify-content: space-between; }
  label.rot { flex-direction: row; align-items: center; gap: 3px; font-size: 10px; color: #9ca3af; cursor: pointer; }
  .tile-row button.del { padding: 0 6px; font-size: 12px; line-height: 18px; }
</style>
</head>
<body__BODY_CLASS__>
  <div id="canvas-wrap">
    <canvas id="glcanvas" width="1280" height="720"></canvas>
__HUD_HTML__
    <div id="fatal"></div>
  </div>
__PANEL_HTML__

<script>
(function () {
'use strict';

const IS_VISUAL = __IS_VISUAL__;
const canvas = document.getElementById('glcanvas');
const fatalEl = document.getElementById('fatal');
const OUT_W = 1280, OUT_H = 720;            // Resolución de salida (pantalla)
const QUALITY = { high: [1280, 720], mid: [960, 540], low: [640, 360] };

// Parámetros base (compartidos por Control y Salida sin depender del DOM)
const PARAM_KEYS = ['switch', 'pulse', 'lscale', 'lposy', 'decay', 'disp', 'period', 'nspeed', 'swirl', 'slope', 'palfade', 'master', 'vignette'];
const DEFAULTS = {
  switch: 0.22, pulse: 1.20, lscale: 1.00, lposy: 0.00,
  decay: 0.978, disp: 0.009, period: 2.5, nspeed: 0.25, swirl: 0.35,
  slope: 12.0, palfade: 2.0, master: 1.00, vignette: 0.75, palette: 0
};

// Paletas con piso en negro puro (0,0,0) para no iluminar el rectángulo del tiro del proyector
const PALETTES = [
  [0.00, 0.00, 0.00,  0.28, 0.06, 0.55,  0.05, 0.72, 0.95,  0.95, 0.98, 1.00,  0.35, 0.75], // 0: Ciber-Tinta
  [0.00, 0.00, 0.00,  0.25, 0.30, 0.38,  0.75, 0.82, 0.90,  1.00, 1.00, 1.00,  0.40, 0.80], // 1: Mercurio
  [0.00, 0.00, 0.00,  0.55, 0.08, 0.05,  0.95, 0.55, 0.08,  1.00, 0.95, 0.75,  0.35, 0.75], // 2: Magma
  [0.00, 0.00, 0.00,  0.02, 0.38, 0.32,  0.35, 0.95, 0.45,  0.92, 1.00, 0.85,  0.35, 0.75]  // 3: Ácido Bio-Fluido
];
function clampPalIdx(v) {
  return Math.max(0, Math.min(PALETTES.length - 1, v | 0));
}
const P = Object.assign({}, DEFAULTS);
let qualityKey = 'mid';
let ecoControl = true;
let blackout = false, blackoutFading = false;

// Periodo exacto del Simplex 3D sobre un solo eje (verificado): permite reiniciar
// el tiempo del ruido sin saltos visibles y sin perder precisión tras horas de show.
const NOISE_PERIOD = 867.0;
const NOISE_WRAP = NOISE_PERIOD * 5.0;      // 5 * 1.4 = 7 -> ambos octavos cierran el ciclo juntos
const TWO_PI = Math.PI * 2.0;

// ---------------------------------------------------------------------------
// Persistencia local ligera (localStorage para sliders + IndexedDB para logos)
// ---------------------------------------------------------------------------
const CFG_KEY = 'fluido_cfg_v1';
const DB_NAME = 'fluido_logos_v1';
const DB_STORE = 'logos';

function loadSavedConfig() {
  try {
    const raw = typeof localStorage !== 'undefined' ? localStorage.getItem(CFG_KEY) : null;
    if (!raw) return null;
    const cfg = JSON.parse(raw);
    if (cfg && cfg.P) {
      PARAM_KEYS.forEach(k => {
        if (typeof cfg.P[k] === 'number' && isFinite(cfg.P[k])) P[k] = cfg.P[k];
      });
      if (typeof cfg.P.palette === 'number') P.palette = clampPalIdx(cfg.P.palette);
    }
    if (cfg && QUALITY[cfg.quality]) qualityKey = cfg.quality;
    if (cfg && typeof cfg.eco === 'boolean') ecoControl = cfg.eco;
    return cfg;
  } catch (_) {
    return null;
  }
}

const savedCfg = loadSavedConfig();
let simW = QUALITY[qualityKey][0], simH = QUALITY[qualityKey][1];
let dimmerCur = P.master;

const BLACKOUT_RATE = 1.25; // fundido suave a negro (~0.8 s)
const MASTER_SLEW = 8.0;

function setBlackout(val) {
  const next = !!val;
  if (next === blackout) return;
  blackout = next;
  blackoutFading = true;
}

function updateDimmer(dt) {
  const target = blackout ? 0.0 : P.master;
  if (dimmerCur === target) {
    blackoutFading = false;
    return;
  }
  const rate = blackoutFading ? BLACKOUT_RATE : MASTER_SLEW;
  if (dimmerCur < target) dimmerCur = Math.min(target, dimmerCur + dt * rate);
  else dimmerCur = Math.max(target, dimmerCur - dt * rate);
  if (dimmerCur === target) blackoutFading = false;
}

// Estado de transición gradual entre paletas (sin saltos aunque se cambie a mitad de mezcla)
let palTarget = clampPalIdx(P.palette);
const curPal = new Float32Array(PALETTES[palTarget]);
const fromPal = new Float32Array(PALETTES[palTarget]);
let palT = 1.0;
let palDirty = true;

function copyPal(dst, src) {
  for (let i = 0; i < 14; i++) dst[i] = src[i];
}

function setTargetPalette(idx, immediate) {
  const next = clampPalIdx(idx);
  P.palette = next;
  if (immediate || P.palfade <= 0.001) {
    palTarget = next;
    copyPal(curPal, PALETTES[next]);
    copyPal(fromPal, PALETTES[next]);
    palT = 1.0;
    palDirty = true;
    return;
  }
  if (next === palTarget) return;
  copyPal(fromPal, curPal);
  palTarget = next;
  palT = 0.0;
}

function getPalState() {
  return { target: palTarget, t: palT, cur: Array.from(curPal), from: Array.from(fromPal) };
}

function applyPalState(st) {
  if (!st || typeof st !== 'object') return;
  palTarget = clampPalIdx(st.target);
  P.palette = palTarget;
  palT = typeof st.t === 'number' ? Math.max(0, Math.min(1, st.t)) : 1.0;
  if (Array.isArray(st.cur) && st.cur.length === 14) copyPal(curPal, st.cur);
  else copyPal(curPal, PALETTES[palTarget]);
  if (Array.isArray(st.from) && st.from.length === 14) copyPal(fromPal, st.from);
  else copyPal(fromPal, curPal);
  palDirty = true;
}

function updatePaletteTransition(dt) {
  if (palT >= 1.0) return;
  const dur = P.palfade;
  if (dur <= 0.001) {
    palT = 1.0;
    copyPal(curPal, PALETTES[palTarget]);
    palDirty = true;
    return;
  }
  palT = Math.min(1.0, palT + dt / dur);
  const s = palT * palT * (3.0 - 2.0 * palT); // curva suave smoothstep
  const dst = PALETTES[palTarget];
  for (let i = 0; i < 14; i++) curPal[i] = fromPal[i] + (dst[i] - fromPal[i]) * s;
  palDirty = true;
}

let saveTimer = 0;
function scheduleSaveConfig() {
  if (IS_VISUAL) return;
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    try {
      if (typeof localStorage === 'undefined') return;
      const rotMap = {};
      library.forEach(l => { rotMap[l.id] = l.inRotation; });
      localStorage.setItem(CFG_KEY, JSON.stringify({
        P,
        quality: qualityKey,
        eco: ecoControl,
        activeId: curLogo ? curLogo.id : null,
        rotMap
      }));
    } catch (_) {}
  }, 180);
}

let dbPromise = null;
function openDB() {
  if (dbPromise) return dbPromise;
  dbPromise = new Promise((resolve) => {
    try {
      if (typeof indexedDB === 'undefined') return resolve(null);
      const req = indexedDB.open(DB_NAME, 1);
      req.onupgradeneeded = () => {
        const db = req.result;
        if (!db.objectStoreNames.contains(DB_STORE)) db.createObjectStore(DB_STORE, { keyPath: 'id' });
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => resolve(null);
    } catch (_) {
      resolve(null);
    }
  });
  return dbPromise;
}

async function dbLoadLogos() {
  const db = await openDB();
  if (!db) return [];
  return new Promise((resolve) => {
    try {
      const tx = db.transaction(DB_STORE, 'readonly');
      const req = tx.objectStore(DB_STORE).getAll();
      req.onsuccess = () => {
        const items = Array.isArray(req.result) ? req.result : [];
        items.sort((a, b) => (a.order || 0) - (b.order || 0));
        resolve(items);
      };
      req.onerror = () => resolve([]);
    } catch (_) {
      resolve([]);
    }
  });
}

async function dbSyncLogos() {
  if (IS_VISUAL) return;
  const db = await openDB();
  if (!db) return;
  try {
    const tx = db.transaction(DB_STORE, 'readwrite');
    const store = tx.objectStore(DB_STORE);
    store.clear();
    let order = 0;
    for (let i = 0; i < library.length; i++) {
      const l = library[i];
      if (!l.example && l.blob) {
        store.put({ id: l.id, order: order++, name: l.name, inRotation: l.inRotation, blob: l.blob, norm: true });
      }
    }
  } catch (_) {}
}

function fatal(msg) {
  if (IS_VISUAL) {
    // En el proyector jamás proyectar texto de error al público: dejar pantalla negra y avisar a Control
    postSync({ t: 'visualError', msg: String(msg || 'Error WebGL en salida') });
    return;
  }
  if (fatalEl) {
    fatalEl.textContent = msg;
    fatalEl.style.display = 'flex';
  }
}

// Wake Lock: evita que Windows apague el proyector o active el protector de pantalla en sets largos
let wakeLockSentinel = null;
async function requestWakeLock() {
  try {
    if (typeof navigator !== 'undefined' && navigator.wakeLock && !document.hidden) {
      if (wakeLockSentinel && !wakeLockSentinel.released) return;
      wakeLockSentinel = await navigator.wakeLock.request('screen');
    }
  } catch (_) {}
}
requestWakeLock();
if (typeof document.addEventListener === 'function') {
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) requestWakeLock();
  });
}

// Comportamiento limpio en la página de salida (/visual): sin UI, sin menú contextual, ocultar cursor y doble clic / F = pantalla completa
if (IS_VISUAL) {
  window.addEventListener('contextmenu', (e) => e.preventDefault());
  let cursorTimer = 0;
  window.addEventListener('mousemove', () => {
    document.body.style.cursor = 'default';
    clearTimeout(cursorTimer);
    cursorTimer = setTimeout(() => { document.body.style.cursor = 'none'; }, 1200);
  });
  const toggleFullscreen = () => {
    try {
      if (document.fullscreenElement) document.exitFullscreen();
      else if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
    } catch (_) {}
  };
  window.addEventListener('dblclick', toggleFullscreen);
  window.addEventListener('keydown', (e) => {
    if (e.key === 'f' || e.key === 'F') toggleFullscreen();
  });
}

// Contexto ligero: sin antialias/depth/stencil (solo dibujamos quads a pantalla completa)
const CTX_OPTS = { alpha: false, antialias: false, depth: false, stencil: false,
                   preserveDrawingBuffer: false, powerPreference: 'high-performance' };
const gl = canvas.getContext('webgl2', CTX_OPTS) || canvas.getContext('webgl', CTX_OPTS);
if (!gl) {
  fatal('Este navegador o equipo no soporta WebGL. Prueba con Chrome/Edge actualizado y activa la aceleración por hardware.');
  return;
}
const isWebGL2 = (typeof WebGL2RenderingContext !== 'undefined' && gl instanceof WebGL2RenderingContext);

// ---------------------------------------------------------------------------
// Biblioteca de logos (sin límite).
// Cada logo se guarda en RAM reducido a su tamaño real en pantalla (máx. 65%
// del cuadro = 832x468, con 1 px de borde transparente), ocupando mucha menos
// memoria que un canvas 1280x720. En GPU solo viven las 2 texturas activas.
// ---------------------------------------------------------------------------
const LOGO_BOX_W = Math.round(OUT_W * 0.65), LOGO_BOX_H = Math.round(OUT_H * 0.65);
const EMPTY_RECT = [0, 0, 1, 1];
const MANUAL_RATE = 1.4;    // fundido suave (~0.7 s) al escoger un logo manualmente
const library = [];         // orden de la lista = orden de rotación
let logoSeq = 0;

// Estado del Switch y tiempo sincronizable entre Control y Salida
let curLogo = null, nextLogo = null, blend = 0, manualFade = false;
let noiseZ = 0, pulsePhase = 0;

const logoGrid = document.getElementById('logoGrid');
const logoCountEl = document.getElementById('logoCount');
const activeLogoEl = document.getElementById('activeLogo');
const simInfoEl = document.getElementById('simInfo');
const fpsEl = document.getElementById('fps');
const outStatusEl = document.getElementById('outStatus');

// Canal de comunicación instantánea entre la página de Control (/) y la de Salida (/visual)
const CLIENT_ID = Math.random().toString(36).slice(2);
const bc = (typeof BroadcastChannel !== 'undefined') ? new BroadcastChannel('fluido_sync_v1') : null;
const visualClients = new Set();
let visualErrorMsg = '';
let libraryReady = false;

function postSync(msg) {
  if (bc) {
    try { bc.postMessage(msg); } catch (_) {}
  }
}

function updateOutStatus() {
  if (!outStatusEl) return;
  if (visualErrorMsg) {
    outStatusEl.textContent = 'Error GPU en salida';
    outStatusEl.title = visualErrorMsg;
    outStatusEl.classList.remove('live');
    outStatusEl.classList.add('err');
    return;
  }
  outStatusEl.classList.remove('err');
  outStatusEl.title = '';
  const n = visualClients.size;
  outStatusEl.textContent = n === 0 ? 'Sin abrir' : (n === 1 ? 'Salida activa' : n + ' salidas activas');
  outStatusEl.classList.toggle('live', n > 0);
}

function newCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}

const EXAMPLE_SHAPES = [
  (ctx, W, H) => { // Logo 1: Anillo + Triángulo
    ctx.lineWidth = 26; ctx.strokeStyle = '#fff';
    ctx.beginPath(); ctx.arc(W/2, H/2, 150, 0, Math.PI*2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(W/2, H/2-95); ctx.lineTo(W/2+88, H/2+65); ctx.lineTo(W/2-88, H/2+65); ctx.closePath(); ctx.stroke();
  },
  (ctx, W, H) => { // Logo 2: Hexágono doble
    ctx.lineWidth = 24; ctx.strokeStyle = '#fff';
    for (const r of [165, 85]) {
      ctx.beginPath();
      for (let i=0; i<6; i++) {
        const a = i * Math.PI / 3 - Math.PI / 6;
        const x = W/2 + Math.cos(a)*r, y = H/2 + Math.sin(a)*r;
        i===0 ? ctx.moveTo(x,y) : ctx.lineTo(x,y);
      }
      ctx.closePath(); ctx.stroke();
    }
  },
  (ctx, W, H) => { // Logo 3: Tipográfico abstracto "NOVA"
    ctx.fillStyle = '#fff'; ctx.font = '900 150px system-ui, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('NOVA', W/2, H/2);
  },
  (ctx, W, H) => { // Logo 4: Estrella / Destello geométrico
    ctx.lineWidth = 24; ctx.strokeStyle = '#fff';
    ctx.beginPath();
    for (let i=0; i<8; i++) {
      const r = i%2===0 ? 185 : 70;
      const a = i * Math.PI / 4;
      const x = W/2 + Math.cos(a)*r, y = H/2 + Math.sin(a)*r;
      i===0 ? ctx.moveTo(x,y) : ctx.lineTo(x,y);
    }
    ctx.closePath(); ctx.stroke();
  },
  (ctx, W, H) => { // Logo 5: Ondas concéntricas / Infinito
    ctx.lineWidth = 28; ctx.strokeStyle = '#fff';
    ctx.beginPath(); ctx.arc(W/2 - 85, H/2, 85, 0, Math.PI*2); ctx.stroke();
    ctx.beginPath(); ctx.arc(W/2 + 85, H/2, 85, 0, Math.PI*2); ctx.stroke();
  }
];

function makeExampleCanvas(idx) {
  const c = newCanvas(LOGO_BOX_W, LOGO_BOX_H);
  const fn = EXAMPLE_SHAPES[idx] || EXAMPLE_SHAPES[0];
  fn(c.getContext('2d'), LOGO_BOX_W, LOGO_BOX_H);
  return c;
}

function makeDefaultLogos(rotMap) {
  for (let i = 0; i < EXAMPLE_SHAPES.length; i++) {
    const id = 'ex_' + (i + 1);
    const inRot = (rotMap && typeof rotMap[id] === 'boolean') ? rotMap[id] : true;
    addLogo(makeExampleCanvas(i), 'Logo ' + (i + 1), true, id, inRot, null);
  }
}

function findLogo(id) {
  if (!id) return null;
  for (let i = 0; i < library.length; i++) if (library[i].id === id) return library[i];
  return null;
}

// Normaliza logos negros u oscuros una sola vez en CPU al cargarlos (costo 0 en GPU por frame):
// - PNG/SVG transparente con logo negro/oscuro -> invierte luminancia a blanco conservando alpha suave.
// - JPG/PNG opaco con logo negro sobre fondo blanco/claro -> recorta el fondo claro e ilumina el logo.
// - Logos oscuros de bajo contraste -> estira el pico a blanco para que emitan fluido con fuerza.
function normalizeLogoCanvas(c) {
  const cw = c.width, ch = c.height;
  if (cw < 3 || ch < 3) return c;
  let ctx, imgData;
  try {
    ctx = c.getContext('2d');
    imgData = ctx.getImageData(0, 0, cw, ch);
  } catch (_) {
    return c;
  }
  if (!imgData || !imgData.data) return c;
  const d = imgData.data;

  let total = 0, opaque = 0, visCount = 0;
  let lumWeightSum = 0, alphaSum = 0, brightAlphaSum = 0;
  let minVisLum = 255, maxVisLum = 0;
  let borderSum = 0, borderCount = 0;

  // Analizar el interior [1..cw-2, 1..ch-2] (el anillo exterior de 1 px es margen transparente)
  for (let y = 1; y < ch - 1; y++) {
    const isBorderY = (y === 1 || y === ch - 2);
    for (let x = 1; x < cw - 1; x++) {
      const idx = (y * cw + x) * 4;
      const a = d[idx + 3];
      const lum = 0.299 * d[idx] + 0.587 * d[idx + 1] + 0.114 * d[idx + 2];
      total++;
      if (a >= 245) opaque++;
      if (a > 16) {
        visCount++;
        const af = a / 255;
        lumWeightSum += (lum / 255) * af;
        alphaSum += af;
        if (lum > 135) brightAlphaSum += af;
        if (lum < minVisLum) minVisLum = lum;
        if (lum > maxVisLum) maxVisLum = lum;
      }
      if (isBorderY || x === 1 || x === cw - 2) {
        borderSum += (lum * a) / (255 * 255);
        borderCount++;
      }
    }
  }

  if (visCount === 0 || alphaSum <= 0) return c;

  const opaqueRatio = opaque / total;
  const avgLum = lumWeightSum / alphaSum;
  const brightRatio = brightAlphaSum / alphaSum;
  const borderLum = borderCount ? (borderSum / borderCount) : 0;

  // Caso 1: Imagen opaca (JPG/PNG sin transparencia) con fondo blanco/claro y logo negro/oscuro
  if (opaqueRatio >= 0.97 && borderLum > 0.58 && minVisLum < borderLum * 255 - 25) {
    const cutoff = Math.max(128, borderLum * 255 - 12);
    const span = Math.max(12, cutoff - minVisLum);
    for (let y = 1; y < ch - 1; y++) {
      for (let x = 1; x < cw - 1; x++) {
        const idx = (y * cw + x) * 4;
        const lum = 0.299 * d[idx] + 0.587 * d[idx + 1] + 0.114 * d[idx + 2];
        if (lum >= cutoff) {
          d[idx] = d[idx + 1] = d[idx + 2] = d[idx + 3] = 0;
        } else {
          const v = Math.min(255, Math.round(((cutoff - lum) / span) * 255));
          d[idx] = d[idx + 1] = d[idx + 2] = 255;
          d[idx + 3] = v;
        }
      }
    }
    ctx.putImageData(imgData, 0, 0);
    return c;
  }

  // Caso 2: Logo sobre fondo transparente con trazos negros u oscuros
  if (opaqueRatio < 0.97 && avgLum < 0.42 && brightRatio < 0.30) {
    const peakInv = Math.max(16, 255 - minVisLum);
    const scale = 255 / peakInv;
    for (let y = 1; y < ch - 1; y++) {
      for (let x = 1; x < cw - 1; x++) {
        const idx = (y * cw + x) * 4;
        if (d[idx + 3] > 0) {
          const lum = 0.299 * d[idx] + 0.587 * d[idx + 1] + 0.114 * d[idx + 2];
          const v = Math.min(255, Math.round((255 - lum) * scale));
          d[idx] = d[idx + 1] = d[idx + 2] = v;
        }
      }
    }
    ctx.putImageData(imgData, 0, 0);
    return c;
  }

  // Caso 3: Logo oscuro (transparente o sobre fondo negro) que no es negro puro pero tiene brillo bajo
  if (maxVisLum > 10 && maxVisLum < 175 && (opaqueRatio < 0.97 || borderLum < 0.25)) {
    const scale = 255 / maxVisLum;
    for (let y = 1; y < ch - 1; y++) {
      for (let x = 1; x < cw - 1; x++) {
        const idx = (y * cw + x) * 4;
        if (d[idx + 3] > 0) {
          d[idx] = Math.min(255, Math.round(d[idx] * scale));
          d[idx + 1] = Math.min(255, Math.round(d[idx + 1] * scale));
          d[idx + 2] = Math.min(255, Math.round(d[idx + 2] * scale));
        }
      }
    }
    ctx.putImageData(imgData, 0, 0);
  }

  return c;
}

// Fit Best dentro del 65% del cuadro con 1 px transparente alrededor para CLAMP_TO_EDGE limpio
function fitLogo(img, iw, ih) {
  const s = Math.min(LOGO_BOX_W / iw, LOGO_BOX_H / ih);
  const w = Math.max(1, Math.round(iw * s)), h = Math.max(1, Math.round(ih * s));
  const c = newCanvas(w + 2, h + 2);
  const ctx = c.getContext('2d');
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(img, 1, 1, w, h);
  return normalizeLogoCanvas(c);
}

function canvasToBlob(c) {
  return new Promise((resolve) => {
    if (!c || typeof c.toBlob !== 'function') return resolve(null);
    c.toBlob((b) => resolve(b || null), 'image/png');
  });
}

function blobToCanvas(blob) {
  return new Promise((resolve) => {
    if (!blob) return resolve(null);
    const url = URL.createObjectURL(blob);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(url);
      const w = img.naturalWidth || img.width || 64;
      const h = img.naturalHeight || img.height || 64;
      const c = newCanvas(w, h);
      c.getContext('2d').drawImage(img, 0, 0);
      resolve(c);
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      resolve(null);
    };
    img.src = url;
  });
}

function addLogo(c, name, example, customId, inRotation, blob) {
  const sw = c.width / OUT_W, sh = c.height / OUT_H;
  const logo = {
    id: customId || ('u_' + Date.now() + '_' + (++logoSeq)),
    name,
    example: !!example,
    canvas: c,
    blob: blob || null,
    inRotation: inRotation !== false,
    baseW: sw,
    baseH: sh,
    tile: null,
    check: null
  };
  library.push(logo);
  if (!IS_VISUAL) buildTile(logo);
  return logo;
}

const rectBufA = [0, 0, 1, 1], rectBufB = [0, 0, 1, 1];
function computeLogoRect(logo, out) {
  if (!logo) {
    out[0] = 0; out[1] = 0; out[2] = 1; out[3] = 1;
    return out;
  }
  const sw = Math.max(0.01, logo.baseW * P.lscale);
  const sh = Math.max(0.01, logo.baseH * P.lscale);
  out[0] = 0.5 - sw * 0.5;
  out[1] = (0.5 + P.lposy) - sh * 0.5;
  out[2] = sw;
  out[3] = sh;
  return out;
}

function buildTile(logo) {
  if (!logoGrid) return;
  const tile = document.createElement('div');
  tile.className = logo.inRotation ? 'logo-tile' : 'logo-tile off';
  tile.title = logo.name;

  const thumb = newCanvas(160, 90);
  thumb.className = 'thumb';
  const tctx = thumb.getContext('2d');
  const s = Math.min(148 / logo.canvas.width, 78 / logo.canvas.height);
  const tw = logo.canvas.width * s, th = logo.canvas.height * s;
  tctx.drawImage(logo.canvas, (160 - tw) * 0.5, (90 - th) * 0.5, tw, th);
  thumb.addEventListener('click', () => {
    selectLogo(logo);
    postSync({ t: 'select', id: logo.id });
    scheduleSaveConfig();
  });

  const name = document.createElement('div');
  name.className = 'tile-name';
  name.textContent = logo.name;

  const row = document.createElement('div');
  row.className = 'tile-row';
  const rot = document.createElement('label');
  rot.className = 'rot';
  rot.title = 'Incluir en la rotación automática';
  const check = document.createElement('input');
  check.type = 'checkbox';
  check.checked = logo.inRotation;
  check.addEventListener('change', () => {
    logo.inRotation = check.checked;
    tile.classList.toggle('off', !logo.inRotation);
    updateLogoCount();
    broadcastRotations();
    dbSyncLogos();
    scheduleSaveConfig();
  });
  rot.appendChild(check);
  rot.appendChild(document.createTextNode('Rot.'));

  const del = document.createElement('button');
  del.type = 'button';
  del.className = 'del';
  del.title = 'Quitar logo';
  del.textContent = '\u00d7';
  del.addEventListener('click', () => {
    removeLogo(logo);
    postSync({ t: 'removeLogo', id: logo.id });
    dbSyncLogos();
    scheduleSaveConfig();
  });

  row.appendChild(rot);
  row.appendChild(del);
  tile.appendChild(thumb);
  tile.appendChild(name);
  tile.appendChild(row);
  logoGrid.appendChild(tile);
  logo.tile = tile;
  logo.check = check;
}

function broadcastRotations() {
  postSync({ t: 'rot', rot: library.map(l => [l.id, l.inRotation]) });
}

function updateLogoCount() {
  if (!logoCountEl) return;
  let inRot = 0;
  for (let i = 0; i < library.length; i++) if (library[i].inRotation) inRot++;
  logoCountEl.textContent = library.length + ' logos \u00b7 ' + inRot + ' en rot.';
}

// Siguiente logo marcado para rotación después de 'logo' (cíclico). null si no hay otro.
function rotationAfter(logo) {
  const n = library.length;
  if (!n) return null;
  const start = logo ? library.indexOf(logo) : -1;
  for (let k = 1; k <= n; k++) {
    const c = library[(start + k + n) % n];
    if (c.inRotation && c !== logo) return c;
  }
  return null;
}

// El usuario escoge manualmente qué logo mostrar
function selectLogo(logo) {
  if (!logo) return;
  if (!curLogo) {
    curLogo = logo; nextLogo = null; blend = 0; manualFade = false;
  } else if (logo === curLogo && !nextLogo) {
    return;
  } else if (logo === curLogo && nextLogo) {
    // Estábamos saliendo de curLogo: invertir sin salto visual para regresar a él
    curLogo = nextLogo;
    nextLogo = logo;
    blend = 1.0 - blend;
    manualFade = true;
  } else if (logo === nextLogo) {
    manualFade = true;
  } else {
    if (nextLogo && blend >= 0.5) curLogo = nextLogo;
    nextLogo = logo;
    blend = 0;
    manualFade = true;
  }
  pruneTextures();
}

function removeLogo(logo) {
  const i = library.indexOf(logo);
  if (i < 0) return;
  if (logo === nextLogo) {
    nextLogo = null; blend = 0; manualFade = false;
  }
  if (logo === curLogo) {
    const repl = nextLogo || rotationAfter(logo) || library[i + 1] || library[i - 1] || null;
    curLogo = repl; nextLogo = null; blend = 0; manualFade = false;
  }
  library.splice(i, 1);
  if (logo.tile) logo.tile.remove();
  logo.canvas = null;
  logo.blob = null;
  pruneTextures();
  updateLogoCount();
}

function clearAllLogos() {
  while (library.length) {
    const l = library.pop();
    if (l.tile) l.tile.remove();
    l.canvas = null;
    l.blob = null;
  }
  curLogo = null; nextLogo = null; blend = 0; manualFade = false;
  pruneTextures();
}

// Avanza el Switch:
// - Velocidad > 0: rota entre los logos marcados con "Rot.".
// - Velocidad = 0: no inicia cambios y asienta cualquier mezcla automática en el logo actual.
// - Clic manual: hace un fundido suave al logo elegido incluso si la velocidad está en 0.
function updateSwitch(dt) {
  const speed = P.switch;
  if (!curLogo && library.length) curLogo = rotationAfter(null) || library[0];

  if (!nextLogo) {
    if (speed > 0 && curLogo) {
      nextLogo = rotationAfter(curLogo);
      blend = 0;
      manualFade = false;
    }
    return;
  }

  // Si era una transición automática y la velocidad pasó a 0 (o se desmarcó el destino), no avanzar a otro logo
  if (!manualFade && (speed === 0 || !nextLogo.inRotation)) {
    if (speed === 0 && blend >= 0.5 && nextLogo.inRotation) {
      blend += dt * MANUAL_RATE;
      if (blend >= 1) {
        curLogo = nextLogo; nextLogo = null; blend = 0;
        pruneTextures();
      }
    } else {
      blend -= dt * MANUAL_RATE;
      if (blend <= 0) {
        blend = 0;
        nextLogo = speed > 0 ? rotationAfter(curLogo) : null;
        pruneTextures();
      }
    }
    return;
  }

  const rate = manualFade ? Math.max(speed, MANUAL_RATE) : speed;
  blend += dt * rate;
  if (blend >= 1) {
    const rem = (!manualFade && speed > 0) ? Math.min(blend - 1, 0.5) : 0;
    curLogo = nextLogo;
    manualFade = false;
    nextLogo = speed > 0 ? rotationAfter(curLogo) : null;
    blend = nextLogo ? rem : 0;
    pruneTextures();
  }
}

// ---------------------------------------------------------------------------
// Texturas de logos en GPU: caché mínima (máximo las 2 texturas en uso)
// ---------------------------------------------------------------------------
const texCache = new Map();
let emptyTex = null;

function createTextureFromCanvas(c) {
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return tex;
}

function texFor(logo) {
  if (!logo || !logo.canvas) return emptyTex;
  let t = texCache.get(logo.id);
  if (!t) {
    t = createTextureFromCanvas(logo.canvas);
    texCache.set(logo.id, t);
  }
  return t;
}

function pruneTextures() {
  if (gl.isContextLost()) return;
  const keepA = curLogo ? curLogo.id : -1, keepB = nextLogo ? nextLogo.id : -1;
  for (const [id, t] of texCache) {
    if (id !== keepA && id !== keepB) {
      gl.deleteTexture(t);
      texCache.delete(id);
    }
  }
}

// Carga secuencial (uno por uno) para no disparar picos de RAM con decenas de archivos
function loadImageFile(file) {
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(url);
      const iw = img.naturalWidth || img.width || 512;
      const ih = img.naturalHeight || img.height || 512;
      resolve(fitLogo(img, iw, ih));
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      resolve(null);
    };
    img.src = url;
  });
}

// ---------------------------------------------------------------------------
// Shaders
// ---------------------------------------------------------------------------
const PRECISION = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
`;

const VS = `
attribute vec2 a_pos;
varying vec2 v_uv;
void main() {
  v_uv = a_pos * 0.5 + 0.5;
  gl_Position = vec4(a_pos, 0.0, 1.0);
}`;

// Shader 1: Feedback + Blur + 3D Simplex Noise Displace + Switch Blend + Pulse
const FS_SIM = PRECISION + `
varying vec2 v_uv;
uniform sampler2D u_prev;
uniform sampler2D u_logoA;
uniform sampler2D u_logoB;
uniform vec4 u_rectA;
uniform vec4 u_rectB;
uniform float u_blend;
uniform float u_pulse;
uniform float u_time1;   // tiempo del octavo base (ya envuelto en 0..867)
uniform float u_time2;   // tiempo del armónico fino (x1.4, envuelto)
uniform float u_decay;
uniform float u_floor;   // resta mínima para que el buffer de 8 bits llegue a negro
uniform float u_disp;
uniform float u_period;
uniform float u_swirl;
uniform vec2 u_texel;    // texel de referencia (1280x720) -> mismo look en cualquier calidad

// Simplex 3D Noise ligero (igual al Noise TOP de TouchDesigner)
vec4 permute(vec4 x){return mod(((x*34.0)+1.0)*x, 289.0);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159 - 0.85373472095314 * r;}
float snoise(vec3 v){
  const vec2 C = vec2(1.0/6.0, 1.0/3.0);
  const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
  vec3 i  = floor(v + dot(v, C.yyy));
  vec3 x0 = v - i + dot(i, C.xxx);
  vec3 g = step(x0.yzx, x0.xyz);
  vec3 l = 1.0 - g;
  vec3 i1 = min(g.xyz, l.zxy);
  vec3 i2 = max(g.xyz, l.zxy);
  vec3 x1 = x0 - i1 + C.xxx;
  vec3 x2 = x0 - i2 + 2.0 * C.xxx;
  vec3 x3 = x0 - 1.0 + 3.0 * C.xxx;
  i = mod(i, 289.0);
  vec4 p = permute(permute(permute(
             i.z + vec4(0.0, i1.z, i2.z, 1.0))
           + i.y + vec4(0.0, i1.y, i2.y, 1.0))
           + i.x + vec4(0.0, i1.x, i2.x, 1.0));
  float n_ = 1.0/7.0;
  vec3 ns = n_ * D.wyz - D.xzx;
  vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
  vec4 x_ = floor(j * ns.z);
  vec4 y_ = floor(j - 7.0 * x_);
  vec4 x = x_ * ns.x + ns.yyyy;
  vec4 y = y_ * ns.x + ns.yyyy;
  vec4 h = 1.0 - abs(x) - abs(y);
  vec4 b0 = vec4(x.xy, y.xy);
  vec4 b1 = vec4(x.zw, y.zw);
  vec4 s0 = floor(b0)*2.0 + 1.0;
  vec4 s1 = floor(b1)*2.0 + 1.0;
  vec4 sh = -step(h, vec4(0.0));
  vec4 a0 = b0.xzyw + s0.xzyw*sh.xxyy;
  vec4 a1 = b1.xzyw + s1.xzyw*sh.zzww;
  vec3 p0 = vec3(a0.xy,h.x);
  vec3 p1 = vec3(a0.zw,h.y);
  vec3 p2 = vec3(a1.xy,h.z);
  vec3 p3 = vec3(a1.zw,h.w);
  vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2,p2), dot(p3,p3)));
  p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
  vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
  m = m * m;
  return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
}

void main() {
  // Slope local del frame previo para auto-empuje tipo tinta (Opción 2 ligera)
  float lL = texture2D(u_prev, v_uv - vec2(u_texel.x * 2.0, 0.0)).r;
  float lR = texture2D(u_prev, v_uv + vec2(u_texel.x * 2.0, 0.0)).r;
  float lD = texture2D(u_prev, v_uv - vec2(0.0, u_texel.y * 2.0)).r;
  float lU = texture2D(u_prev, v_uv + vec2(0.0, u_texel.y * 2.0)).r;
  vec2 grad = vec2(lR - lL, lU - lD);
  vec2 curlGrad = vec2(grad.y, -grad.x) + grad * 0.6;

  // Noise TOP (Monochrome = Off -> dos canales X e Y independientes + armónico fino)
  vec2 p = (v_uv - 0.5) * vec2(16.0/9.0, 1.0) * (4.0 / u_period);
  float nx = snoise(vec3(p, u_time1)) + 0.45 * snoise(vec3(p * 2.2, u_time2));
  float ny = snoise(vec3(p + 17.3, u_time1)) + 0.45 * snoise(vec3(p * 2.2 + 31.7, u_time2));

  vec2 offset = (vec2(nx, ny) + curlGrad * u_swirl * 3.0) * u_disp;
  vec2 uvDisp = v_uv - offset;

  // Blur TOP ligero (9 taps suaves) sobre el Feedback desplazado
  vec4 acc = vec4(0.0);
  vec2 r = u_texel * 1.6;
  acc += texture2D(u_prev, uvDisp) * 0.25;
  acc += texture2D(u_prev, uvDisp + vec2( r.x, 0.0)) * 0.125;
  acc += texture2D(u_prev, uvDisp + vec2(-r.x, 0.0)) * 0.125;
  acc += texture2D(u_prev, uvDisp + vec2(0.0,  r.y)) * 0.125;
  acc += texture2D(u_prev, uvDisp + vec2(0.0, -r.y)) * 0.125;
  acc += texture2D(u_prev, uvDisp + vec2( r.x,  r.y)) * 0.0625;
  acc += texture2D(u_prev, uvDisp + vec2(-r.x,  r.y)) * 0.0625;
  acc += texture2D(u_prev, uvDisp + vec2( r.x, -r.y)) * 0.0625;
  acc += texture2D(u_prev, uvDisp + vec2(-r.x, -r.y)) * 0.0625;

  // Level TOP (Opacity decay) + piso para que el buffer de 8 bits no deje manchas fijas
  float fluid = max(acc.r * u_decay - u_floor, 0.0);

  // Switch TOP (Blend Between Inputs) + Level Pulso
  vec4 cA = texture2D(u_logoA, (v_uv - u_rectA.xy) / u_rectA.zw);
  vec4 cB = texture2D(u_logoB, (v_uv - u_rectB.xy) / u_rectB.zw);
  vec4 logo = mix(cA, cB, u_blend);
  float logoLum = dot(logo.rgb, vec3(0.299, 0.587, 0.114)) * logo.a;

  // Composite Over / Max
  float outVal = max(fluid, logoLum * u_pulse);
  gl_FragColor = vec4(vec3(clamp(outVal, 0.0, 1.0)), 1.0);
}`;

// Shader 2: Lookup TOP + Slope TOP + Soft-Clip DLP + Viñeta + Dimmer + Dithering anti-banding
const FS_POST = PRECISION + `
varying vec2 v_uv;
uniform sampler2D u_fluid;
uniform vec2 u_off;      // distancia de muestreo del slope (uv)
uniform float u_slopeK;  // compensa la distancia para que el brillo sea igual en toda calidad
uniform float u_slope;
uniform float u_vignette;
uniform float u_dimmer;
uniform vec3 u_c1;
uniform vec3 u_c2;
uniform vec3 u_c3;
uniform vec3 u_c4;
uniform vec4 u_stops;    // x = stop2, y = stop3, z = 1/(stop3-stop2), w = 1/(1-stop3)

vec3 paletteLookup(float t) {
  t = clamp(t, 0.0, 1.0);
  if (t < u_stops.x) return mix(u_c1, u_c2, t / u_stops.x);
  if (t < u_stops.y) return mix(u_c2, u_c3, (t - u_stops.x) * u_stops.z);
  return mix(u_c3, u_c4, (t - u_stops.y) * u_stops.w);
}

void main() {
  float h = texture2D(u_fluid, v_uv).r;

  // Slope TOP con Zero = 0 (detecta crestas iluminadas desde arriba-izquierda)
  float hL = texture2D(u_fluid, v_uv - vec2(u_off.x, 0.0)).r;
  float hR = texture2D(u_fluid, v_uv + vec2(u_off.x, 0.0)).r;
  float hD = texture2D(u_fluid, v_uv - vec2(0.0, u_off.y)).r;
  float hU = texture2D(u_fluid, v_uv + vec2(0.0, u_off.y)).r;

  float k = u_slope * u_slopeK;
  float dx = (hL - hR) * k;
  float dy = (hU - hD) * k;
  float spec = max(0.0, dx * 0.7 + dy * 0.7);
  spec = pow(spec, 1.8) * 0.85;

  vec3 baseCol = paletteLookup(h);
  // Mezcla Screen + Soft-knee: conserva la saturación neón en proyectores DLP sin quemar a blanco plano
  float s = clamp(spec * smoothstep(0.02, 0.2, h), 0.0, 1.25);
  vec3 hi = s * mix(vec3(1.0), u_c4, 0.35);
  vec3 col = baseCol + hi * (1.0 - baseCol * 0.68);
  col = col / (1.0 + max(vec3(0.0), col - 0.85) * 0.55);

  // Viñeta suave en los 4 bordes para fundir el tiro del proyector con la pared oscura
  vec2 edge = min(v_uv, 1.0 - v_uv);
  float vig = smoothstep(0.0, 0.13, edge.x) * smoothstep(0.0, 0.17, edge.y);
  col *= mix(1.0, vig, u_vignette) * u_dimmer;

  // Dithering IGN (±0.5/255) solo donde hay luz para eliminar banding manteniendo negro puro (0,0,0)
  float dither = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5;
  float hasLight = step(0.0008, max(col.r, max(col.g, col.b)));
  gl_FragColor = vec4(clamp(col + (dither / 255.0) * hasLight, 0.0, 1.0), 1.0);
}`;

function compile(type, src) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) {
    throw new Error('Error compilando shader: ' + gl.getShaderInfoLog(s));
  }
  return s;
}
function createProg(fs) {
  const p = gl.createProgram();
  const vs = compile(gl.VERTEX_SHADER, VS), f = compile(gl.FRAGMENT_SHADER, fs);
  gl.attachShader(p, vs);
  gl.attachShader(p, f);
  gl.bindAttribLocation(p, 0, 'a_pos'); // ambos programas comparten el atributo 0
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) {
    throw new Error('Error enlazando shaders: ' + gl.getProgramInfoLog(p));
  }
  gl.deleteShader(vs); gl.deleteShader(f);
  return p;
}
function getUniforms(prog, names) {
  const u = {};
  names.forEach(n => { u[n] = gl.getUniformLocation(prog, n); });
  return u;
}

// ---------------------------------------------------------------------------
// Estado GPU (se puede reconstruir completo si se pierde el contexto)
// ---------------------------------------------------------------------------
let progSim, progPost, uSim, uPost, fboA, fboB, floatFmt;

// Formato 16-bit float: WebGL2 nativo, o WebGL1 con extensiones half-float (GPUs antiguas)
function detectFloatFormat() {
  if (isWebGL2) {
    if (gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float')) {
      return { internal: gl.RGBA16F, type: gl.HALF_FLOAT };
    }
    return null;
  }
  const hf = gl.getExtension('OES_texture_half_float');
  const hfLinear = gl.getExtension('OES_texture_half_float_linear');
  gl.getExtension('EXT_color_buffer_half_float');
  return (hf && hfLinear) ? { internal: gl.RGBA, type: hf.HALF_FLOAT_OES } : null;
}

function createFBO(w, h) {
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);

  const fbo = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);

  let bits = 8;
  if (floatFmt) {
    gl.texImage2D(gl.TEXTURE_2D, 0, floatFmt.internal, w, h, 0, gl.RGBA, floatFmt.type, null);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) bits = 16;
  }
  if (bits === 8) {
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  }
  gl.clearColor(0, 0, 0, 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  return { fbo, tex, bits };
}

function deleteFBO(t) {
  if (!t) return;
  gl.deleteFramebuffer(t.fbo);
  gl.deleteTexture(t.tex);
}

let fboBits = 16;

function createTargets() {
  deleteFBO(fboA); deleteFBO(fboB);
  fboA = createFBO(simW, simH);
  fboB = createFBO(simW, simH);
  fboBits = Math.min(fboA.bits, fboB.bits);

  gl.useProgram(progSim);
  gl.uniform1f(uSim.u_floor, fboBits === 8 ? 0.6 / 255.0 : 0.0);

  // Slope: misma distancia que el original (1.5 px de 1280) salvo que sea menor a 1 texel de la sim
  const refX = 1.5 / OUT_W, refY = 1.5 / OUT_H;
  const offX = Math.max(refX, 1.0 / simW), offY = Math.max(refY, 1.0 / simH);
  gl.useProgram(progPost);
  gl.uniform2f(uPost.u_off, offX, offY);
  gl.uniform1f(uPost.u_slopeK, refX / offX);

  if (simInfoEl) simInfoEl.textContent = simW + 'x' + simH + ' (' + fboBits + '-bit)';
}

function clearFluid() {
  if (gl.isContextLost()) return;
  [fboA, fboB].forEach(t => {
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo);
    gl.clearColor(0, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
  });
}

function applyQuality(qKey) {
  if (!QUALITY[qKey] || qKey === qualityKey) return;
  qualityKey = qKey;
  simW = QUALITY[qKey][0];
  simH = QUALITY[qKey][1];
  if (!gl.isContextLost()) createTargets();
}

function uploadPaletteUniforms() {
  const s2 = curPal[12], s3 = curPal[13];
  gl.uniform3f(uPost.u_c1, curPal[0], curPal[1], curPal[2]);
  gl.uniform3f(uPost.u_c2, curPal[3], curPal[4], curPal[5]);
  gl.uniform3f(uPost.u_c3, curPal[6], curPal[7], curPal[8]);
  gl.uniform3f(uPost.u_c4, curPal[9], curPal[10], curPal[11]);
  gl.uniform4f(uPost.u_stops, s2, s3, 1.0 / (s3 - s2), 1.0 / (1.0 - s3));
  palDirty = false;
}

function initGL() {
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  gl.disable(gl.DEPTH_TEST);
  gl.disable(gl.BLEND);
  floatFmt = detectFloatFormat();

  progSim = createProg(FS_SIM);
  progPost = createProg(FS_POST);
  uSim = getUniforms(progSim, ['u_prev', 'u_logoA', 'u_logoB', 'u_rectA', 'u_rectB', 'u_blend', 'u_pulse',
                               'u_time1', 'u_time2', 'u_decay', 'u_floor', 'u_disp', 'u_period', 'u_swirl', 'u_texel']);
  uPost = getUniforms(progPost, ['u_fluid', 'u_off', 'u_slopeK', 'u_slope', 'u_vignette', 'u_dimmer',
                                 'u_c1', 'u_c2', 'u_c3', 'u_c4', 'u_stops']);

  // Quad a pantalla completa: un solo buffer y atributo 0 configurados una vez
  const quad = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, quad);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

  // Uniforms estáticos (se guardan en cada programa, no hace falta enviarlos cada frame)
  gl.useProgram(progSim);
  gl.uniform1i(uSim.u_prev, 0);
  gl.uniform1i(uSim.u_logoA, 1);
  gl.uniform1i(uSim.u_logoB, 2);
  gl.uniform2f(uSim.u_texel, 1.0 / OUT_W, 1.0 / OUT_H);
  gl.useProgram(progPost);
  gl.uniform1i(uPost.u_fluid, 0);
  palDirty = true;

  fboA = fboB = null;
  createTargets();
  texCache.clear();
  emptyTex = createTextureFromCanvas(newCanvas(1, 1));
}

try {
  initGL();
} catch (err) {
  console.error(err);
  fatal('No se pudo iniciar el visual en esta GPU. ' + err.message);
  return;
}

// ---------------------------------------------------------------------------
// Sincronización Control (/) <-> Salida (/visual)
// ---------------------------------------------------------------------------
function sendFullState() {
  if (IS_VISUAL || !libraryReady) return;
  postSync({
    t: 'fullState',
    P,
    quality: qualityKey,
    logos: library.map((l, idx) => ({
      id: l.id,
      name: l.name,
      example: l.example,
      exampleIdx: l.example ? (parseInt(l.id.slice(3), 10) - 1) : idx,
      inRotation: l.inRotation,
      blob: l.example ? null : l.blob
    })),
    curId: curLogo ? curLogo.id : null,
    nextId: nextLogo ? nextLogo.id : null,
    blend,
    manualFade,
    noiseZ,
    pulsePhase,
    blackout,
    dimmerCur,
    palState: getPalState()
  });
}

async function restoreInitialLogos() {
  const savedLogos = await dbLoadLogos();
  const rotMap = savedCfg && savedCfg.rotMap ? savedCfg.rotMap : null;
  let migrated = false;
  if (savedLogos.length) {
    for (let i = 0; i < savedLogos.length; i++) {
      const item = savedLogos[i];
      const c = await blobToCanvas(item.blob);
      if (c) {
        let blob = item.blob;
        if (!item.norm) {
          normalizeLogoCanvas(c);
          blob = (await canvasToBlob(c)) || blob;
          migrated = true;
        }
        const inRot = (rotMap && typeof rotMap[item.id] === 'boolean') ? rotMap[item.id] : (item.inRotation !== false);
        addLogo(c, item.name, false, item.id, inRot, blob);
      }
    }
  }
  if (migrated && !IS_VISUAL) dbSyncLogos();
  if (!library.length) makeDefaultLogos(rotMap);
  const preferred = savedCfg && savedCfg.activeId ? findLogo(savedCfg.activeId) : null;
  curLogo = preferred || rotationAfter(null) || library[0] || null;
  updateLogoCount();
}

if (!IS_VISUAL) {
  // --- Controles de la página de modificación (/) ---
  const decimals = {
    switch: 2, pulse: 2, lscale: 2, lposy: 2, decay: 3, disp: 3,
    period: 1, nspeed: 2, swirl: 2, slope: 1, palfade: 1, master: 2, vignette: 2
  };
  PARAM_KEYS.forEach(k => {
    const el = document.getElementById('p_' + k);
    const vl = document.getElementById('v_' + k);
    el.value = String(P[k]);
    vl.textContent = Number(P[k]).toFixed(decimals[k]);
    el.addEventListener('input', () => {
      P[k] = parseFloat(el.value);
      vl.textContent = Number(P[k]).toFixed(decimals[k]);
      if (k === 'master' && !blackout) blackoutFading = false;
      postSync({ t: 'params', P, quality: qualityKey });
      scheduleSaveConfig();
    });
  });

  const blackoutBtn = document.getElementById('blackoutBtn');
  const syncBlackoutUI = () => {
    blackoutBtn.classList.toggle('active', blackout);
    blackoutBtn.textContent = blackout ? '● BLACKOUT ACTIVO (Mostrar)' : 'Blackout (Fundir a negro)';
  };
  const toggleBlackout = () => {
    setBlackout(!blackout);
    syncBlackoutUI();
    postSync({ t: 'blackout', v: blackout });
  };
  blackoutBtn.onclick = toggleBlackout;
  window.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = e.target && e.target.tagName;
    if (tag === 'TEXTAREA' || (tag === 'INPUT' && e.target.type === 'text')) return;
    if (e.key === 'b' || e.key === 'B') toggleBlackout();
  });

  const ecoEl = document.getElementById('p_eco');
  ecoEl.checked = ecoControl;
  ecoEl.addEventListener('change', () => {
    ecoControl = ecoEl.checked;
    scheduleSaveConfig();
  });

  const paletteEl = document.getElementById('p_palette');
  paletteEl.value = String(P.palette);
  paletteEl.addEventListener('change', () => {
    setTargetPalette(parseInt(paletteEl.value, 10) || 0, false);
    postSync({ t: 'params', P, quality: qualityKey });
    scheduleSaveConfig();
  });

  const qualityEl = document.getElementById('p_quality');
  qualityEl.value = qualityKey;
  qualityEl.addEventListener('change', () => {
    applyQuality(qualityEl.value);
    postSync({ t: 'params', P, quality: qualityKey });
    scheduleSaveConfig();
  });

  document.getElementById('resetBtn').onclick = () => {
    clearFluid();
    postSync({ t: 'reset' });
  };

  document.getElementById('openVisualBtn').onclick = () => {
    window.open('/visual', 'fluido_salida', 'width=1280,height=720');
  };

  const fileInput = document.getElementById('fileInput');
  fileInput.addEventListener('change', async (e) => {
    const files = Array.from(e.target.files);
    fileInput.value = ''; // permite volver a elegir los mismos archivos
    if (!files.length) return;

    const added = [], failed = [];
    for (const file of files) {
      const c = await loadImageFile(file);
      const cleanName = file.name.replace(/\.[^.]+$/, '') || file.name;
      if (c) {
        const blob = await canvasToBlob(c);
        added.push(addLogo(c, cleanName, false, null, true, blob));
      } else {
        failed.push(file.name);
      }
    }

    if (added.length) {
      const hadExamples = library.some(l => l.example);
      if (hadExamples) {
        library.filter(l => l.example).forEach(removeLogo);
        curLogo = added[0]; nextLogo = null; blend = 0; manualFade = false;
        pruneTextures();
      } else {
        selectLogo(added[0]);
      }
      updateLogoCount();
      postSync({
        t: 'addLogos',
        replaceExamples: hadExamples,
        activeId: added[0].id,
        items: added.map(l => ({ id: l.id, name: l.name, inRotation: l.inRotation, blob: l.blob }))
      });
      dbSyncLogos();
      scheduleSaveConfig();
    }
    if (failed.length) {
      console.warn('No se pudieron cargar:', failed);
      alert('No se pudieron cargar: ' + failed.join(', ') + '. Usa PNG, JPG o SVG válidos.');
    }
  });

  document.getElementById('rotAll').onclick = () => {
    library.forEach(l => { l.inRotation = true; if (l.check) l.check.checked = true; if (l.tile) l.tile.classList.remove('off'); });
    updateLogoCount();
    broadcastRotations();
    dbSyncLogos();
    scheduleSaveConfig();
  };
  document.getElementById('rotNone').onclick = () => {
    library.forEach(l => { l.inRotation = false; if (l.check) l.check.checked = false; if (l.tile) l.tile.classList.add('off'); });
    updateLogoCount();
    broadcastRotations();
    dbSyncLogos();
    scheduleSaveConfig();
  };
  document.getElementById('restoreExamples').onclick = () => {
    if (library.some(l => !l.example) && typeof confirm === 'function') {
      if (!confirm('¿Reemplazar tus logos cargados por los 5 logos de ejemplo?')) return;
    }
    clearAllLogos();
    makeDefaultLogos(null);
    curLogo = library[0] || null;
    updateLogoCount();
    dbSyncLogos();
    scheduleSaveConfig();
    sendFullState();
  };

  if (bc) {
    bc.onmessage = (ev) => {
      const msg = ev.data;
      if (!msg || typeof msg !== 'object') return;
      if (msg.t === 'hello' || msg.t === 'pong') {
        visualErrorMsg = '';
        if (msg.clientId) { visualClients.add(msg.clientId); }
        updateOutStatus();
        sendFullState();
      } else if (msg.t === 'bye') {
        if (msg.clientId) { visualClients.delete(msg.clientId); }
        if (visualClients.size === 0) visualErrorMsg = '';
        updateOutStatus();
      } else if (msg.t === 'visualError') {
        visualErrorMsg = msg.msg || 'Error WebGL en salida';
        updateOutStatus();
      } else if (msg.t === 'visualPhase') {
        // Al volver a la pestaña de control, alinearse con la fase real del proyector
        const cL = findLogo(msg.curId), nL = findLogo(msg.nextId);
        if (cL) curLogo = cL;
        nextLogo = nL || null;
        blend = typeof msg.blend === 'number' ? msg.blend : 0;
        manualFade = !!msg.manualFade;
        if (typeof msg.noiseZ === 'number') noiseZ = msg.noiseZ;
        if (typeof msg.pulsePhase === 'number') pulsePhase = msg.pulsePhase;
        if (msg.palState) applyPalState(msg.palState);
        pruneTextures();
      }
    };
  }

  if (typeof document.addEventListener === 'function') {
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden && visualClients.size > 0) postSync({ t: 'queryPhase' });
    });
  }

  restoreInitialLogos().then(() => {
    libraryReady = true;
    postSync({ t: 'ping' });
    if (visualClients.size > 0) sendFullState();
  });
} else {
  // --- Página de salida limpia (/visual): recibe cambios en tiempo real ---
  let syncedFromControl = false;
  let msgQueue = Promise.resolve();

  const applyIncomingParams = (newP, qKey, skipPaletteFade) => {
    if (newP) {
      PARAM_KEYS.forEach(k => { if (typeof newP[k] === 'number') P[k] = newP[k]; });
      if (!skipPaletteFade && typeof newP.palette === 'number') setTargetPalette(newP.palette, false);
    }
    if (qKey) applyQuality(qKey);
  };

  const handleVisualMessage = async (msg) => {
    if (!msg || typeof msg !== 'object') return;
    if (msg.t === 'ping') {
      postSync({ t: 'pong', clientId: CLIENT_ID });
    } else if (msg.t === 'queryPhase') {
      postSync({
        t: 'visualPhase',
        curId: curLogo ? curLogo.id : null,
        nextId: nextLogo ? nextLogo.id : null,
        blend,
        manualFade,
        noiseZ,
        pulsePhase,
        palState: getPalState()
      });
    } else if (msg.t === 'params') {
      applyIncomingParams(msg.P, msg.quality);
    } else if (msg.t === 'blackout') {
      setBlackout(msg.v);
    } else if (msg.t === 'reset') {
      clearFluid();
    } else if (msg.t === 'select') {
      selectLogo(findLogo(msg.id));
    } else if (msg.t === 'rot' && Array.isArray(msg.rot)) {
      msg.rot.forEach(pair => {
        const l = findLogo(pair[0]);
        if (l) l.inRotation = !!pair[1];
      });
    } else if (msg.t === 'removeLogo') {
      const l = findLogo(msg.id);
      if (l) removeLogo(l);
    } else if (msg.t === 'addLogos' && Array.isArray(msg.items)) {
      for (let i = 0; i < msg.items.length; i++) {
        const it = msg.items[i];
        if (!findLogo(it.id)) {
          const c = await blobToCanvas(it.blob);
          if (c) addLogo(c, it.name, false, it.id, it.inRotation, null);
        }
      }
      if (msg.replaceExamples) {
        library.filter(l => l.example).forEach(removeLogo);
        curLogo = findLogo(msg.activeId) || library[0] || null;
        nextLogo = null; blend = 0; manualFade = false;
        pruneTextures();
      } else {
        selectLogo(findLogo(msg.activeId));
      }
    } else if (msg.t === 'fullState') {
      syncedFromControl = true;
      applyIncomingParams(msg.P, msg.quality, true);
      if (msg.palState) applyPalState(msg.palState);
      else if (msg.P && typeof msg.P.palette === 'number') setTargetPalette(msg.P.palette, true);
      const existing = new Map();
      library.forEach(l => existing.set(l.id, l));
      library.length = 0;

      const incoming = Array.isArray(msg.logos) ? msg.logos : [];
      for (let i = 0; i < incoming.length; i++) {
        const it = incoming[i];
        const prev = existing.get(it.id);
        if (prev && prev.canvas) {
          prev.name = it.name;
          prev.inRotation = it.inRotation !== false;
          library.push(prev);
          existing.delete(it.id);
        } else {
          const c = it.example ? makeExampleCanvas(it.exampleIdx || 0) : await blobToCanvas(it.blob);
          if (c) addLogo(c, it.name, !!it.example, it.id, it.inRotation !== false, null);
        }
      }
      for (const unused of existing.values()) unused.canvas = null;

      curLogo = findLogo(msg.curId) || library[0] || null;
      nextLogo = findLogo(msg.nextId);
      blend = nextLogo && typeof msg.blend === 'number' ? msg.blend : 0;
      manualFade = !!msg.manualFade;
      if (typeof msg.noiseZ === 'number') noiseZ = msg.noiseZ;
      if (typeof msg.pulsePhase === 'number') pulsePhase = msg.pulsePhase;
      if (typeof msg.blackout === 'boolean') blackout = msg.blackout;
      if (typeof msg.dimmerCur === 'number') dimmerCur = msg.dimmerCur;
      blackoutFading = dimmerCur !== (blackout ? 0.0 : P.master);
      pruneTextures();
    }
  };

  if (bc) {
    bc.onmessage = (ev) => {
      msgQueue = msgQueue.then(() => handleVisualMessage(ev.data)).catch(console.error);
    };
  }
  window.addEventListener('pagehide', () => postSync({ t: 'bye', clientId: CLIENT_ID }));
  postSync({ t: 'hello', clientId: CLIENT_ID });

  // Si la página de Control no está abierta, cargar el último estado guardado de forma autónoma
  setTimeout(() => {
    msgQueue = msgQueue.then(async () => {
      if (!syncedFromControl && !library.length) await restoreInitialLogos();
    }).catch(console.error);
  }, 150);
}

// ---------------------------------------------------------------------------
// Bucle de render
// ---------------------------------------------------------------------------
let lastTime = null, frames = 0, fpsTimer = 0, shownLogo = undefined;
let rafId = 0, running = true;

function render(now) {
  if (!running) return;
  // Modo Eco: cuando el proyector (/visual) está activo, limitar la vista local a ~30 FPS para liberar GPU
  if (!IS_VISUAL && ecoControl && visualClients.size > 0) {
    if (lastTime !== null && (now - lastTime) < 31.8) {
      rafId = requestAnimationFrame(render);
      return;
    }
  }
  if (lastTime === null) lastTime = now;
  // dt nunca negativo (el primer timestamp de rAF puede ser anterior) ni enorme (pestaña oculta)
  const dt = Math.min(0.06, Math.max(0, (now - lastTime) / 1000));
  lastTime = now;
  const stepScale = dt > 0 ? Math.min(2.5, Math.max(0.25, dt * 60.0)) : 1.0;

  if (fpsEl) {
    frames++; fpsTimer += dt;
    if (fpsTimer >= 0.5) {
      fpsEl.textContent = Math.round(frames / fpsTimer);
      frames = 0; fpsTimer = 0;
    }
  }

  noiseZ = (noiseZ + dt * P.nspeed) % NOISE_WRAP;
  const time1 = noiseZ % NOISE_PERIOD;
  const time2 = (noiseZ * 1.4) % NOISE_PERIOD;

  updateSwitch(dt);
  updateDimmer(dt);
  const logoA = curLogo;
  const logoB = nextLogo || curLogo;
  const blendVal = nextLogo ? blend : 0.0;

  if (!IS_VISUAL) {
    const domLogo = (manualFade && nextLogo) ? nextLogo : ((nextLogo && blend >= 0.5) ? nextLogo : curLogo);
    if (domLogo !== shownLogo) { // tocar el DOM solo cuando cambia el logo activo
      if (shownLogo && shownLogo.tile) shownLogo.tile.classList.remove('active');
      if (domLogo && domLogo.tile) domLogo.tile.classList.add('active');
      shownLogo = domLogo;
      if (activeLogoEl) activeLogoEl.textContent = domLogo ? domLogo.name : 'Ninguno';
    }
  }

  const pulseFreq = P.pulse;
  pulsePhase = (pulsePhase + dt * pulseFreq) % TWO_PI;
  const pulseVal = pulseFreq === 0 ? 0.65 : Math.max(0.0, Math.sin(pulsePhase));

  // Paso 1: Simular bucle de Feedback + Displace en fboB (resolución de simulación)
  gl.bindFramebuffer(gl.FRAMEBUFFER, fboB.fbo);
  gl.viewport(0, 0, simW, simH);
  gl.useProgram(progSim);

  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, fboA.tex);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texFor(logoA));
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texFor(logoB));

  const rA = computeLogoRect(logoA, rectBufA);
  const rB = computeLogoRect(logoB, rectBufB);
  gl.uniform4f(uSim.u_rectA, rA[0], rA[1], rA[2], rA[3]);
  gl.uniform4f(uSim.u_rectB, rB[0], rB[1], rB[2], rB[3]);
  gl.uniform1f(uSim.u_blend, blendVal);
  gl.uniform1f(uSim.u_pulse, pulseVal);
  gl.uniform1f(uSim.u_time1, time1);
  gl.uniform1f(uSim.u_time2, time2);
  gl.uniform1f(uSim.u_decay, Math.pow(P.decay, stepScale));
  gl.uniform1f(uSim.u_floor, fboBits === 8 ? Math.max(0.6 / 255.0, (0.6 / 255.0) * stepScale) : 0.0);
  gl.uniform1f(uSim.u_disp, P.disp * stepScale);
  gl.uniform1f(uSim.u_period, P.period);
  gl.uniform1f(uSim.u_swirl, P.swirl);

  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);

  // Paso 2: Post-procesado Lookup + Slope Líquido a pantalla (resolución de salida)
  updatePaletteTransition(dt);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.viewport(0, 0, OUT_W, OUT_H);
  gl.useProgram(progPost);

  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, fboB.tex);
  gl.uniform1f(uPost.u_slope, P.slope);
  gl.uniform1f(uPost.u_vignette, P.vignette);
  gl.uniform1f(uPost.u_dimmer, dimmerCur);
  if (palDirty) uploadPaletteUniforms();

  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);

  // Swap Ping-Pong (equivale a arrastrar el Composite sobre el Feedback TOP)
  const tmp = fboA; fboA = fboB; fboB = tmp;
  rafId = requestAnimationFrame(render);
}

// Si el driver de la GPU se reinicia (pasa en shows largos), reconstruimos todo sin recargar
canvas.addEventListener('webglcontextlost', (e) => {
  e.preventDefault();
  running = false;
  cancelAnimationFrame(rafId);
  if (simInfoEl) simInfoEl.textContent = 'GPU reiniciándose...';
}, false);
canvas.addEventListener('webglcontextrestored', () => {
  try {
    initGL();
  } catch (err) {
    console.error(err);
    fatal('No se pudo recuperar la GPU. Recarga la página. ' + err.message);
    return;
  }
  shownLogo = undefined;
  lastTime = null;
  running = true;
  rafId = requestAnimationFrame(render);
}, false);

rafId = requestAnimationFrame(render);
})();
</script>
</body>
</html>
"""


def build_html(visual_only: bool) -> bytes:
    html = (
        HTML_TEMPLATE
        .replace("__TITLE__", "Visual - Salida" if visual_only else "Control - Logos Fluidos")
        .replace("__BODY_CLASS__", ' class="visual-only"' if visual_only else "")
        .replace("__HUD_HTML__", "" if visual_only else HUD_HTML)
        .replace("__PANEL_HTML__", "" if visual_only else PANEL_HTML)
        .replace("__IS_VISUAL__", "true" if visual_only else "false")
    )
    return html.encode("utf-8")


HTML_CONTROL_BYTES = build_html(False)
HTML_VISUAL_BYTES = build_html(True)


class PreviewHandler(http.server.BaseHTTPRequestHandler):
    def _send_html(self, data: bytes):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?", 1)[0].rstrip("/") or "/"
        if path in ("/", "/index.html", "/control"):
            self._send_html(HTML_CONTROL_BYTES)
        elif path in ("/visual", "/salida", "/output"):
            self._send_html(HTML_VISUAL_BYTES)
        elif path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
        else:
            self.send_error(404, "No encontrado")

    def log_message(self, format, *args):
        pass  # Silenciar logs en consola


class PreviewServer(socketserver.TCPServer):
    # En Windows SO_REUSEADDR permite que dos procesos usen el mismo puerto a la vez;
    # solo se activa en Linux/macOS, donde evita el error "Address already in use" al reiniciar.
    allow_reuse_address = os.name != "nt"


if __name__ == "__main__":
    try:
        httpd = PreviewServer(("127.0.0.1", PORT), PreviewHandler)
    except OSError as exc:
        print(f"No se pudo abrir el puerto {PORT} ({exc}).")
        print("Probablemente ya hay otro previsualizador abierto: cierralo o cambia PORT al inicio del archivo.")
        sys.exit(1)

    with httpd:
        url_control = f"http://127.0.0.1:{PORT}/"
        url_visual = f"http://127.0.0.1:{PORT}/visual"
        print(f"Pagina de control:          {url_control}")
        print(f"Pagina solo visual (sin UI): {url_visual}")
        print("Presiona Ctrl+C en esta ventana para cerrar.")
        threading.Timer(0.4, lambda: webbrowser.open(url_control)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nCerrando previsualizador...")
