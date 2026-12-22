// catalog.json 의 모든 모델을 그려 thumbnails/ 에 둔다. 그리지 못하거나 6축이 아닌 모델이 있으면 실패한다.
//   node tools/thumbnails.mjs <three·urdf-loader·@playwright/test 가 설치된 폴더>
import fs from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const DEPS = path.resolve(process.argv[2]);
const { chromium } = createRequire(DEPS + '/package.json')('@playwright/test');
const PAGE = `<script type="importmap">{"imports":{"three":"/nm/three/build/three.module.js","three/examples/jsm/":"/nm/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import URDFLoader from '/nm/urdf-loader/src/URDFLoader.js';
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
R.setSize(240, 240);
window.shot = async (brand, id) => {
  const S = new THREE.Scene(), sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.set(2, 4, 3);
  S.add(new THREE.HemisphereLight(0xffffff, 0x778899, 1.5), sun);
  const missing = [];
  let robot;
  await new Promise((ok, no) => {
    const m = new THREE.LoadingManager(ok);
    m.onError = u => missing.push(u);
    new URDFLoader(m).load('/' + brand + '/' + id + '/robot.urdf', r => { robot = r; }, undefined, no);
  });
  if (brand === 'yaskawa') {                      // 원본 STL 에는 색이 없다
    const blue = new THREE.MeshStandardMaterial({ color: 0x2a5db0, metalness: 0.2, roughness: 0.5 });
    robot.traverse(o => { if (o.isMesh) o.material = blue; });
  }
  const J = Object.values(robot.joints).filter(j => j.jointType !== 'fixed');
  (brand === 'hyundai' ? [0, 1.57, 0, 0, -1.57, 0] : [0, 0.2, 0.2, 0, -1.2, 0]).forEach((v, i) => J[i]?.setJointValue(v));
  robot.rotation.x = -Math.PI / 2;
  S.add(robot);
  robot.updateMatrixWorld(true);
  let lights = 0;
  robot.traverse(o => { if (o.isLight) lights++; });
  const box = new THREE.Box3().setFromObject(robot, true), c = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3()).length();
  const cam = new THREE.PerspectiveCamera(30, 1, 0.01, 100);
  cam.position.copy(c).add(new THREE.Vector3(0.75, 0.35, 1).normalize().multiplyScalar(size * 0.46 / Math.sin(Math.PI / 12)));
  cam.lookAt(c);
  R.render(S, cam);
  robot.traverse(o => o.geometry?.dispose());
  return { png: R.domElement.toDataURL('image/png').split(',')[1], ok: !missing.length && !lights && J.length === 6 && size > 0.3 && size < 8 };
};
window.ready = true;
</script>`;
const TYPES = { '.js': 'text/javascript', '.urdf': 'text/xml', '.dae': 'text/xml' };
const server = http.createServer((q, r) => {
  if (q.url === '/') return r.writeHead(200, { 'content-type': 'text/html' }).end(PAGE);
  const u = decodeURI(q.url);
  fs.readFile(u.startsWith('/nm/') ? path.join(DEPS, 'node_modules', u.slice(4)) : path.join(ROOT, u), (e, b) =>
    r.writeHead(e ? 404 : 200, { 'content-type': TYPES[path.extname(u)] ?? 'application/octet-stream' }).end(b));
}).listen(0, '127.0.0.1');
const { robots } = JSON.parse(fs.readFileSync(path.join(ROOT, 'catalog.json'), 'utf8'));
fs.rmSync(path.join(ROOT, 'thumbnails'), { recursive: true, force: true });
fs.mkdirSync(path.join(ROOT, 'thumbnails'));
const browser = await chromium.launch(), bad = [], todo = [...robots];
await Promise.all([0, 1, 2, 3].map(async () => {
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.waitForFunction('window.ready');
  for (let r; (r = todo.shift());) {
    const { png, ok } = await page.evaluate(([b, i]) => window.shot(b, i), [r.brand, r.id]);
    fs.writeFileSync(path.join(ROOT, r.thumbnail), Buffer.from(png, 'base64'));
    if (!ok) bad.push(`${r.brand}/${r.id}`);
  }
}));
await browser.close();
server.close();
console.log(robots.length, '종, 문제', bad.length, bad.join(' '));
process.exitCode = bad.length ? 1 : 0;
