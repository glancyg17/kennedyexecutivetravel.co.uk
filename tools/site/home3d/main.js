// Kennedy Executive Travel: the homepage showroom.
// A dark gallery hall where each car hangs as a lit print, at the photo's own shape (never cropped).
// The camera glides from print to print as you scroll. Built into /assets/js/home3d.js (see README.md here).
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';

const root = document.documentElement;
const GOLD = new THREE.Color('#c8a45a');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = Math.min(innerWidth, innerHeight) < 700 || /Mobi|Android/i.test(navigator.userAgent);
const Q = small ? 'low' : 'high';
const canvas = document.getElementById('stage');
const show = document.getElementById('show');
if (!canvas || !show || root.classList.contains('no-gl')) throw new Error('no stage');

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
} catch (e) { root.classList.add('no-gl'); root.classList.remove('gl'); throw e; }
const DPR_MAX = Math.min(devicePixelRatio || 1, 2);
let DPR = DPR_MAX;
renderer.setPixelRatio(DPR);
renderer.setSize(innerWidth, innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
const FOG = new THREE.Color('#0a0908');
scene.background = FOG;
scene.fog = new THREE.FogExp2(FOG, 0.03);
const camera = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, 0.1, 140);

// soft studio light, baked into the environment so the metal frames catch it
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new RoomEnvironment();
function softbox(rgb, w, h, pos) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(...rgb), side: THREE.DoubleSide }));
  m.position.set(...pos); m.lookAt(0, 0, 0); envScene.add(m);
}
softbox([9, 8, 6.6], 6, 2.2, [1.5, 9, 6]);
softbox([7, 4.6, 1.6], 0.5, 8, [-9, 2, -6]);
softbox([2, 2.4, 3.4], 5, 1.8, [-10, 2, 6]);
scene.environment = pmrem.fromScene(envScene, 0.04).texture;
scene.environmentIntensity = 0.4;
const key = new THREE.DirectionalLight('#fff1e0', 1.2); key.position.set(3, 6, 6); scene.add(key);

// ---------- the prints ----------
const prints = (window.__PRINTS || []);
const loader = new THREE.TextureLoader();
const frameMat = new THREE.MeshPhysicalMaterial({ color: '#2a2118', metalness: 1, roughness: 0.28, envMapIntensity: 1.8 });
const goldMat = new THREE.MeshPhysicalMaterial({ color: GOLD, metalness: 1, roughness: 0.3, envMapIntensity: 2.2 });
const shadowTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d'); const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(0,0,0,.85)'); g.addColorStop(.45, 'rgba(0,0,0,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
})();
const H = 2.0, Y = 1.75, GAP = 4.6;
const items = prints.map((p, i) => {
  const W = H * p.w / p.h; // the photo's own shape
  const g = new THREE.Group();
  const tex = loader.load(p.img);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  // each print owns its materials, so it can fade on its own (see spotlight)
  const frameM = frameMat.clone(), goldM = goldMat.clone();
  frameM.transparent = goldM.transparent = true;
  const back = new THREE.Mesh(new THREE.BoxGeometry(W + 0.16, H + 0.16, 0.08), frameM);
  back.position.z = -0.04; g.add(back);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, fog: false, transparent: true }));
  pic.position.z = 0.002; g.add(pic);
  const line = new THREE.Mesh(new THREE.BoxGeometry(W * 0.32, 0.012, 0.012), goldM); // a thin gold rule under each print
  line.position.set(0, -H / 2 - 0.26, 0); g.add(line);
  const side = i % 2 ? 1 : -1;
  g.position.set(side * 2.1, Y, -5 - i * GAP);
  g.rotation.y = -side * 0.5;
  scene.add(g);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: 0.6, fog: false }));
  sh.rotation.set(-Math.PI / 2, 0, g.rotation.y); sh.scale.set(W * 0.9, 0.7, 1); sh.position.set(g.position.x, 0.004, g.position.z + 0.3);
  scene.add(sh);
  const mats = [pic.material, frameM, goldM].map(m => ({ m, base: m.color.clone() }));
  return { g, W, sh, mats };
});

// a soft gold glow on the floor under each print (no beams or dust in front of the photos)
items.forEach(it => { const { g } = it; const pl = new THREE.PointLight(GOLD, 8, 6, 2); pl.position.set(g.position.x * 0.6, 0.4, g.position.z + 1.2); scene.add(pl); it.pl = pl; });

// One car holds the stage at a time. `focus` runs 0, 1, 2… as the camera settles on each print (-1 is the opening).
// A print fades out completely as the camera leaves it, before the next car's words arrive;
// the ones still to come wait in low light and brighten on approach.
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const WAITING = 0.3;
function spotlight(focus) {
  items.forEach(({ g, sh, pl, mats }, i) => {
    const d = focus - i; // above 0: already passed
    const alpha = 1 - smooth(0.08, 0.5, d), light = 1 - (1 - WAITING) * smooth(0.45, 0.9, -d);
    g.visible = sh.visible = alpha > 0.002;
    mats.forEach(({ m, base }) => { m.opacity = alpha; m.color.copy(base).multiplyScalar(light); });
    sh.material.opacity = 0.6 * alpha;
    pl.intensity = 8 * alpha * light;
  });
}

// glossy black floor with soft, fading reflections
const RES = Q === 'low' ? 0.25 : 0.33;
const floor = new Reflector(new THREE.PlaneGeometry(120, 120), {
  textureWidth: innerWidth * DPR * RES, textureHeight: innerHeight * DPR * RES, clipBias: 0.003, multisample: 0,
  shader: {
    name: 'GlossFloor',
    uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, uFog: { value: FOG }, uCam: { value: new THREE.Vector3() }, uBlur: { value: Q === 'low' ? 0.010 : 0.014 } },
    vertexShader: `uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vW;
      void main(){ vUv=textureMatrix*vec4(position,1.); vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec3 uFog; uniform vec3 uCam; uniform float uBlur; varying vec4 vUv; varying vec3 vW;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){
        vec2 uv=vUv.xy/vUv.w; vec3 acc=vec3(0.);
        float j=h(gl_FragCoord.xy)*6.283;
        for(int i=0;i<16;i++){ float a=j+float(i)*2.39996; float r=sqrt(float(i)+.5)/4.;
          acc+=texture2D(tDiffuse,uv+vec2(cos(a),sin(a))*r*uBlur*vec2(1.,1.6)).rgb; }
        vec3 refl=acc/16.;
        float d=length(vW-uCam);
        vec3 V=normalize(uCam-vW); float fres=.04+.96*pow(1.-max(V.y,0.),5.);
        vec3 col=vec3(.013,.012,.011)+h(floor(vW.xz*220.))*.01+refl*mix(.2,.8,fres);
        gl_FragColor=vec4(mix(col,uFog,clamp(1.-exp(-pow(d*.042,2.)),0.,1.)),1.);
      }`,
  },
});
floor.rotation.x = -Math.PI / 2; scene.add(floor);
const reflect = floor.onBeforeRender;
floor.onBeforeRender = function (...a) { reflect.apply(this, a); };

// ---------- post: tone map and a soft, still vignette (no blur, bloom or grain, so the photos stay crisp) ----------
const size = new THREE.Vector2(innerWidth * DPR, innerHeight * DPR);
const rt = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: Q === 'low' ? 2 : 4, depthTexture: new THREE.DepthTexture(size.x, size.y, THREE.UnsignedIntType) });
const composer = new EffectComposer(renderer, rt);
composer.setPixelRatio(1);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv;
    void main(){ vec2 c=vUv-.5; float r2=dot(c,c); vec3 col=texture2D(tDiffuse,vUv).rgb;
      col*=1.-smoothstep(.2,.8,r2)*.4; gl_FragColor=vec4(col,1.); }`,
});
composer.addPass(grade);

// ---------- camera: one shot per section, scroll blends between them ----------
const SHOTS = {};
function shots() {
  const tall = innerWidth / innerHeight < 0.8;
  // opening: looking down the hall
  SHOTS.hero = tall ? { p: [0.2, 2.2, 3.6], t: [-0.4, 1.0, -12], f: 8.6, a: 4 } : { p: [0.9, 1.95, 2.6], t: [-0.9, 1.55, -12], f: 7.8, a: 4 };
  items.forEach(({ g, W }, i) => {
    const ry = g.rotation.y, n = [Math.sin(ry), 0, Math.cos(ry)], r = [Math.cos(ry), 0, -Math.sin(ry)], c = g.position;
    if (tall) {
      // phones: the whole print fits the width, in the top half; the words sit below
      const vfov = 46 * Math.PI / 180, need = (W * 1.12) / (innerWidth / innerHeight); // visible height needed
      const dist = need / 2 / Math.tan(vfov / 2);
      const drop = need * 0.2; // aim below the print, so it sits high on the screen
      SHOTS['w' + i] = { p: [c.x + n[0] * dist, Y - drop * 0.3, c.z + n[2] * dist], t: [c.x, Y - drop, c.z], f: dist, a: 5 };
    } else {
      const side = i % 2 ? 1 : -1; // print on the left for even sections, words on the right
      const dist = 7.4, off = 1.35 * -side * (innerWidth / innerHeight > 1.9 ? 1.2 : 1);
      SHOTS['w' + i] = { p: [c.x + n[0] * dist + r[0] * off * 0.3, Y + 0.05, c.z + n[2] * dist + r[2] * off * 0.3], t: [c.x + r[0] * off, Y - 0.05, c.z + r[2] * off], f: dist, a: 5.5 };
    }
  });
  const last = items[items.length - 1];
  SHOTS.end = { p: [0, 2.6, last ? last.g.position.z + 3 : 0], t: [0, 1, last ? last.g.position.z - 14 : -10], f: 12, a: 4 };
}
const sections = [...show.querySelectorAll('[data-shot]')];
let anchors = [];
function measure() {
  anchors = sections.map(s => { const r = s.getBoundingClientRect(); return { y: r.top + scrollY + r.height / 2 - innerHeight / 2, key: s.dataset.shot, shot: SHOTS[s.dataset.shot] || SHOTS.hero }; });
}
const ease = t => t * t * (3 - 2 * t);
const focusOf = key => key[0] === 'w' ? +key.slice(1) : key === 'end' ? items.length : -1;
function target(y) {
  if (!anchors.length) return [SHOTS.hero.p, SHOTS.hero.t, -1];
  const at = ({ shot, key }) => [shot.p, shot.t, focusOf(key)];
  if (y <= anchors[0].y) return at(anchors[0]);
  for (let i = 0; i < anchors.length - 1; i++) {
    const a = anchors[i], b = anchors[i + 1];
    if (y <= b.y) {
      const k = ease((y - a.y) / Math.max(1, b.y - a.y)), mix = (u, v) => u + (v - u) * k, lerp = (u, v) => u.map((x, j) => mix(x, v[j]));
      return [lerp(a.shot.p, b.shot.p), lerp(a.shot.t, b.shot.t), mix(focusOf(a.key), focusOf(b.key))];
    }
  }
  return at(anchors[anchors.length - 1]);
}
shots();
const camP = new THREE.Vector3(...SHOTS.hero.p), camT = new THREE.Vector3(...SHOTS.hero.t), tmpP = new THREE.Vector3(), tmpT = new THREE.Vector3();
let focus = -1; // eased with the camera, so the fade always matches what is in view
const mouse = new THREE.Vector2(), mouseS = new THREE.Vector2();
addEventListener('pointermove', e => { mouse.set(e.clientX / innerWidth - 0.5, e.clientY / innerHeight - 0.5); }, { passive: true });

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setPixelRatio(DPR); renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.fov = w / h < 0.8 ? 46 : w / h < 1.2 ? 38 : 32; camera.updateProjectionMatrix();
  size.set(w * DPR, h * DPR); composer.setSize(size.x, size.y);
  floor.getRenderTarget().setSize(size.x * RES, size.y * RES);
  shots(); measure();
}
addEventListener('resize', resize);
addEventListener('load', measure);
new ResizeObserver(measure).observe(document.body);

// only draw while the showroom is on screen
let onScreen = true;
new IntersectionObserver(es => { onScreen = es[0].isIntersecting; root.classList.toggle('gl-off', !onScreen); }).observe(show);
// fade the hall out as its last car scrolls away, so the page below takes over gently
function fade() {
  const b = show.getBoundingClientRect().bottom, v = Math.min(1, Math.max(0, (b - innerHeight * 0.1) / (innerHeight * 0.7)));
  root.style.setProperty('--fade', v.toFixed(3));
}
addEventListener('scroll', fade, { passive: true }); addEventListener('resize', fade); fade();

const clock = new THREE.Clock();
let last = 0, running = true, visible = true, lastScroll = 0, slow = 0;
document.addEventListener('visibilitychange', () => { visible = !document.hidden; });
addEventListener('scroll', () => { lastScroll = performance.now(); }, { passive: true });
function frame() {
  if (!running) return;
  requestAnimationFrame(frame);
  if (!visible || !onScreen) return;
  const t = clock.getElapsedTime();
  const settled = performance.now() - lastScroll > 1200 && camP.distanceToSquared(tmpP) < 1e-4;
  if (settled && t - last < 1 / 31) return;
  const raw = t - last, dt = Math.min(0.05, raw); last = t;
  if (!settled && raw < 0.2) {
    // a slow device steps its resolution down (never back up, so it can't flicker between sizes)
    if (raw > 0.024) slow++; else slow = Math.max(0, slow - 1);
    if (slow > 40 && DPR > 1) { DPR = Math.max(1, DPR * 0.8); slow = 0; resize(); }
  }
  const [p, tg, fc] = target(scrollY);
  tmpP.set(...p);
  const k = reduce ? 1 : 1 - Math.exp(-dt * 2.6);
  camP.lerp(tmpP, k); camT.lerp(tmpT.set(...tg), k); focus += (fc - focus) * k;
  spotlight(focus);
  mouseS.lerp(mouse, reduce ? 0 : 1 - Math.exp(-dt * 1.5));
  const breathe = reduce ? 0 : Math.sin(t * 0.35) * 0.04;
  camera.position.set(camP.x + mouseS.x * 0.3, camP.y - mouseS.y * 0.15 + breathe, camP.z);
  camera.lookAt(camT);
  floor.material.uniforms.uCam.value.copy(camera.position);
  composer.render();
}
resize();
frame();
requestAnimationFrame(() => root.classList.add('gl-ready'));
window.__stop = () => { running = false; };
window.__renderAt = (y) => { // test hook: one settled frame at a scroll position
  const [p, tg, fc] = target(y);
  spotlight(fc);
  camera.position.set(...p); camera.lookAt(...tg);
  floor.material.uniforms.uCam.value.copy(camera.position);
  composer.render();
};
