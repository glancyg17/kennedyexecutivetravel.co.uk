// Kennedy Executive Travel: the homepage showroom.
// A dark gallery hall where each car hangs as a lit print, at the photo's own shape (never cropped).
// The camera glides from print to print as you scroll. Built into /assets/js/home3d.js (see README.md here).
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { Pass, FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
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
const DPR_MAX = Math.min(devicePixelRatio || 1, Q === 'low' ? 1 : 1.25);
let DPR = DPR_MAX;
renderer.setPixelRatio(DPR);
renderer.setSize(innerWidth, innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
const FOG = new THREE.Color('#0a0908');
scene.background = FOG;
scene.fog = new THREE.FogExp2(FOG, 0.04);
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
  const tex = loader.load(p.img, () => { forceReflect = true; });
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const back = new THREE.Mesh(new THREE.BoxGeometry(W + 0.16, H + 0.16, 0.08), frameMat);
  back.position.z = -0.04; g.add(back);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(0.93, 0.93, 0.93), toneMapped: false }));
  pic.position.z = 0.002; g.add(pic);
  const line = new THREE.Mesh(new THREE.BoxGeometry(W * 0.32, 0.012, 0.012), goldMat); // a thin gold rule under each print
  line.position.set(0, -H / 2 - 0.26, 0); g.add(line);
  const side = i % 2 ? 1 : -1;
  g.position.set(side * 2.1, Y, -5 - i * GAP);
  g.rotation.y = -side * 0.5;
  scene.add(g);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: 0.6, fog: false }));
  sh.rotation.set(-Math.PI / 2, 0, g.rotation.y); sh.scale.set(W * 0.9, 0.7, 1); sh.position.set(g.position.x, 0.004, g.position.z + 0.3);
  scene.add(sh);
  return { g, W, phase: i * 1.7 };
});

// warm light falling on each print
const shaftMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  uniforms: { uTime: { value: 0 }, uColor: { value: new THREE.Color('#ffe0b0') }, uStr: { value: 0.1 } },
  vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
    void main(){ vUv=uv; vec4 mv=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform float uTime; uniform vec3 uColor; uniform float uStr; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
    float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
    void main(){ float edge=pow(abs(dot(vN,vV)),2.2); float fall=pow(vUv.y,1.6);
      float streak=.65+.35*n(vec2(vUv.x*18.,vUv.y*2.-uTime*.05));
      gl_FragColor=vec4(uColor*edge*fall*streak*uStr,1.); }`,
});
items.forEach(({ g }, i) => {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 1.7, 6.5, 48, 1, true), shaftMat);
  m.position.set(g.position.x * 0.85, 3.25, g.position.z + 0.9);
  m.rotation.z = (i % 2 ? -1 : 1) * 0.06;
  m.renderOrder = 2; scene.add(m);
  const pl = new THREE.PointLight(GOLD, 10, 6, 2); pl.position.set(g.position.x * 0.6, 0.4, g.position.z + 1.2); scene.add(pl);
});

// dust in the light
const N = Q === 'low' ? 350 : 900, END = 6 + prints.length * GAP;
const dpos = new Float32Array(N * 3), dseed = new Float32Array(N);
for (let i = 0; i < N; i++) { dpos[i * 3] = (Math.random() - 0.5) * 10; dpos[i * 3 + 1] = Math.random() * 5; dpos[i * 3 + 2] = 5 - Math.random() * END; dseed[i] = Math.random(); }
const dgeo = new THREE.BufferGeometry();
dgeo.setAttribute('position', new THREE.BufferAttribute(dpos, 3));
dgeo.setAttribute('seed', new THREE.BufferAttribute(dseed, 1));
const dustMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  uniforms: { uTime: { value: 0 }, uPR: { value: 1 } },
  vertexShader: `attribute float seed; uniform float uTime; uniform float uPR; varying float vA;
    void main(){ vec3 p=position; float t=uTime*.04+seed*6.28;
      p.x+=sin(t*1.3)*.35; p.y=mod(p.y+uTime*.03*(.3+seed),5.); p.z+=cos(t)*.35;
      vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv;
      gl_PointSize=(1.2+seed*2.2)*uPR*(8./-mv.z);
      vA=(.25+.75*seed)*smoothstep(0.,.6,p.y)*smoothstep(5.,3.5,p.y)*smoothstep(22.,4.,-mv.z); }`,
  fragmentShader: `varying float vA; void main(){ float d=length(gl_PointCoord-.5); float a=smoothstep(.5,0.,d);
    gl_FragColor=vec4(vec3(1.,.9,.75)*a*vA*.5,1.); }`,
});
scene.add(new THREE.Points(dgeo, dustMat));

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
const reflect = floor.onBeforeRender; let frameN = 0, forceReflect = true;
floor.onBeforeRender = function (...a) { if (forceReflect || (frameN & 1) === 0) reflect.apply(this, a); };

// ---------- post: depth of field, bloom, tone map, grain ----------
const size = new THREE.Vector2(innerWidth * DPR, innerHeight * DPR);
const rt = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: Q === 'low' ? 0 : 2, depthTexture: new THREE.DepthTexture(size.x, size.y, THREE.UnsignedIntType) });
const composer = new EffectComposer(renderer, rt);
composer.setPixelRatio(1);
composer.addPass(new RenderPass(scene, camera));
class DOFPass extends Pass {
  constructor() {
    super();
    this.needsSwap = true;
    this.mat = new THREE.ShaderMaterial({
      uniforms: { tColor: { value: null }, tDepth: { value: null }, uTexel: { value: new THREE.Vector2() }, uNear: { value: camera.near }, uFar: { value: camera.far }, uFocus: { value: 6 }, uAperture: { value: 6 }, uMax: { value: Q === 'low' ? 5 : 9 } },
      vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
      fragmentShader: `#include <packing>
        uniform sampler2D tColor; uniform sampler2D tDepth; uniform vec2 uTexel; uniform float uNear; uniform float uFar; uniform float uFocus; uniform float uAperture; uniform float uMax;
        varying vec2 vUv;
        float lin(vec2 uv){ float z=texture2D(tDepth,uv).x; return -perspectiveDepthToViewZ(z,uNear,uFar); }
        float coc(float d){ return clamp(abs(1./uFocus-1./d)*uAperture*uFocus,0.,1.)*uMax; }
        void main(){
          float cd=lin(vUv); float cs=coc(cd); vec3 col=texture2D(tColor,vUv).rgb; float tot=1.; float r=1.2;
          for(float a=0.; a<240.; a+=2.39996){
            if(r>=uMax) break;
            vec2 tc=vUv+vec2(cos(a),sin(a))*uTexel*r; vec3 sc=texture2D(tColor,tc).rgb; float sd=lin(tc); float ss=coc(sd);
            if(sd>cd) ss=clamp(ss,0.,cs*2.);
            float m=smoothstep(r-.5,r+.5,ss); col+=mix(col/tot,sc,m); tot+=1.; r+=1.35/r;
          }
          gl_FragColor=vec4(col/tot,1.);
        }`,
    });
    this.fsq = new FullScreenQuad(this.mat);
  }
  render(r, write, read) {
    this.mat.uniforms.tColor.value = read.texture; this.mat.uniforms.tDepth.value = read.depthTexture;
    this.mat.uniforms.uTexel.value.set(1 / read.width, 1 / read.height);
    r.setRenderTarget(this.renderToScreen ? null : write); this.fsq.render(r);
  }
}
const dof = new DOFPass(); composer.addPass(dof);
const bloom = new UnrealBloomPass(new THREE.Vector2(size.x / 4, size.y / 4), 0.35, 0.6, 0.9); composer.addPass(bloom);
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uRes: { value: size.clone() } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime; uniform vec2 uRes; varying vec2 vUv;
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    void main(){ vec2 c=vUv-.5; float r2=dot(c,c); vec3 col=texture2D(tDiffuse,vUv).rgb;
      col*=1.-smoothstep(.12,.75,r2)*.5; col+=(h(vUv*uRes+fract(uTime)*91.)-.5)*.03; gl_FragColor=vec4(col,1.); }`,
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
function target(y) {
  if (!anchors.length) return [SHOTS.hero.p, SHOTS.hero.t, SHOTS.hero.f, SHOTS.hero.a];
  if (y <= anchors[0].y) { const s = anchors[0].shot; return [s.p, s.t, s.f, s.a]; }
  for (let i = 0; i < anchors.length - 1; i++) {
    const a = anchors[i], b = anchors[i + 1];
    if (y <= b.y) {
      const k = ease((y - a.y) / Math.max(1, b.y - a.y)), lerp = (u, v) => u.map((x, j) => x + (v[j] - x) * k);
      return [lerp(a.shot.p, b.shot.p), lerp(a.shot.t, b.shot.t), a.shot.f + (b.shot.f - a.shot.f) * k, a.shot.a + (b.shot.a - a.shot.a) * k];
    }
  }
  const s = anchors[anchors.length - 1].shot; return [s.p, s.t, s.f, s.a];
}
shots();
const camP = new THREE.Vector3(...SHOTS.hero.p), camT = new THREE.Vector3(...SHOTS.hero.t), tmpP = new THREE.Vector3(), tmpT = new THREE.Vector3();
let focus = SHOTS.hero.f, aper = SHOTS.hero.a;
const mouse = new THREE.Vector2(), mouseS = new THREE.Vector2();
addEventListener('pointermove', e => { mouse.set(e.clientX / innerWidth - 0.5, e.clientY / innerHeight - 0.5); }, { passive: true });

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setPixelRatio(DPR); dustMat.uniforms.uPR.value = DPR; renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.fov = w / h < 0.8 ? 46 : w / h < 1.2 ? 38 : 32; camera.updateProjectionMatrix();
  size.set(w * DPR, h * DPR); composer.setSize(size.x, size.y); bloom.setSize(size.x / 4, size.y / 4);
  floor.getRenderTarget().setSize(size.x * RES, size.y * RES); grade.uniforms.uRes.value.copy(size);
  shots(); measure(); forceReflect = true;
}
addEventListener('resize', resize);
addEventListener('load', measure);
new ResizeObserver(measure).observe(document.body);

// only draw while the showroom is on screen
let onScreen = true;
new IntersectionObserver(es => { onScreen = es[0].isIntersecting; root.classList.toggle('gl-off', !onScreen); }).observe(show);

const clock = new THREE.Clock();
let last = 0, running = true, visible = true, lastScroll = 0, slow = 0, fast = 0;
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
    if (raw > 0.022) { slow++; fast = 0; } else if (raw < 0.0135) { fast++; slow = 0; }
    if (slow > 20 && DPR > 0.6) { DPR = Math.max(0.6, DPR * 0.85); slow = 0; resize(); }
    if (fast > 180 && DPR < DPR_MAX) { DPR = Math.min(DPR_MAX, DPR * 1.1); fast = 0; resize(); }
  }
  frameN++; forceReflect = false;
  const [p, tg, f, ap] = target(scrollY);
  tmpP.set(...p);
  const k = reduce ? 1 : 1 - Math.exp(-dt * 2.6);
  camP.lerp(tmpP, k); camT.lerp(tmpT.set(...tg), k);
  focus += (f - focus) * k; aper += (ap - aper) * k;
  mouseS.lerp(mouse, reduce ? 0 : 1 - Math.exp(-dt * 1.5));
  const breathe = reduce ? 0 : Math.sin(t * 0.35) * 0.04;
  camera.position.set(camP.x + mouseS.x * 0.3, camP.y - mouseS.y * 0.15 + breathe, camP.z);
  camera.lookAt(camT);
  dof.mat.uniforms.uFocus.value = Math.max(0.5, focus); dof.mat.uniforms.uAperture.value = aper;
  floor.material.uniforms.uCam.value.copy(camera.position);
  if (!reduce) {
    items.forEach(({ g, phase }) => { g.position.y = Y + Math.sin(t * 0.5 + phase) * 0.02; });
    shaftMat.uniforms.uTime.value = t; dustMat.uniforms.uTime.value = t;
  }
  grade.uniforms.uTime.value = t;
  composer.render();
}
resize();
frame();
requestAnimationFrame(() => root.classList.add('gl-ready'));
window.__stop = () => { running = false; };
window.__renderAt = (y) => { // test hook: one settled frame at a scroll position
  forceReflect = true;
  const [p, tg, f, ap] = target(y);
  camera.position.set(...p); camera.lookAt(...tg);
  dof.mat.uniforms.uFocus.value = f; dof.mat.uniforms.uAperture.value = ap;
  floor.material.uniforms.uCam.value.copy(camera.position);
  composer.render();
};
