// Interactive STL viewer for the {{< stl >}} shortcode.
// three.js comes from jsDelivr through the import map that head.html adds on pages using the shortcode.
// Each <figure class="stl"> is set up when it scrolls near the screen, and only redraws while
// something changes (orbiting, auto-rotate, resize, theme switch), so idle viewers cost nothing.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { STLLoader } from "three/addons/loaders/STLLoader.js";

const root = document.documentElement;
const cssVar = (name, fallback) => getComputedStyle(root).getPropertyValue(name).trim() || fallback;
const isDark = () => root.getAttribute("data-theme") !== "light";
const fmt = (n) => (n >= 100 ? n.toFixed(0) : n.toFixed(1)).replace(/\.0$/, "");

function setup(fig) {
  const stage = fig.querySelector(".stl-stage");
  const status = fig.querySelector(".stl-status");
  const info = fig.querySelector(".stl-info");
  const opt = fig.dataset;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (e) {
    status.textContent = opt.msgNoWebgl;
    fig.classList.add("is-error");
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.domElement.className = "stl-canvas";
  renderer.domElement.setAttribute("aria-label", opt.label);
  renderer.domElement.setAttribute("role", "img");
  stage.prepend(renderer.domElement);

  // Printers and slicers use Z up, so the viewer does too: the model sits on a build plate.
  THREE.Object3D.DEFAULT_UP.set(0, 0, 1);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 10000);
  camera.up.set(0, 0, 1);

  const hemi = new THREE.HemisphereLight(0xffffff, 0x445066, 1.4);
  hemi.position.set(0, 0, 1);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xffffff, 2.0); // follows the camera, lights what you look at
  const rim = new THREE.DirectionalLight(0xffffff, 0.6);
  rim.position.set(-1, -1, 0.4);
  scene.add(key, rim, camera);
  camera.add(key);
  key.position.set(1, 1.5, 2);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.autoRotateSpeed = 1.6;
  controls.autoRotate = opt.rotate === "true";

  const material = new THREE.MeshStandardMaterial({ roughness: 0.55, metalness: 0.05, flatShading: false });
  const edgeMat = new THREE.LineBasicMaterial({ transparent: true, opacity: 0.35 });
  let mesh, edges, grid, home;

  function applyTheme() {
    const dark = isDark();
    material.color.set(opt.color || cssVar("--green", dark ? "#52f2a6" : "#0b8a63"));
    if (!opt.color && !dark) material.color.offsetHSL(0, 0, 0.12);
    edgeMat.color.set(dark ? 0x05070f : 0x0b1222);
    if (grid) {
      const c = new THREE.Color(cssVar("--muted", "#8f9bb6"));
      grid.material.color = c;
      grid.material.opacity = dark ? 0.35 : 0.5;
    }
    hemi.groundColor.set(dark ? 0x30384f : 0x9aa3b8);
    request();
  }

  // Redraw only when needed.
  let pending = false, visible = true;
  function request() {
    if (pending || !visible) return;
    pending = true;
    requestAnimationFrame(frame);
  }
  function frame() {
    pending = false;
    const moving = controls.update(); // true while damping or auto-rotating
    renderer.render(scene, camera);
    if (moving || controls.autoRotate) request();
  }
  controls.addEventListener("change", request);

  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    request();
  }
  new ResizeObserver(resize).observe(stage);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) request(); }).observe(stage);
  new MutationObserver(applyTheme).observe(root, { attributes: true, attributeFilter: ["data-theme"] });

  function frameModel(box) {
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const radius = size.length() / 2 || 1;
    const fov = THREE.MathUtils.degToRad(camera.fov);
    const fit = Math.max(1, 1 / Math.min(camera.aspect || 1, 1));
    const dist = (radius / Math.sin(fov / 2)) * 1.05 * Math.sqrt(fit);
    const dir = new THREE.Vector3(1, -1.25, 0.8).normalize(); // front-right, slightly above
    home = { target: center.clone(), pos: center.clone().addScaledVector(dir, dist) };
    camera.near = dist / 100;
    camera.far = dist * 20;
    camera.updateProjectionMatrix();
    controls.minDistance = radius * 0.3;
    controls.maxDistance = dist * 6;
    resetView();
  }
  function resetView() {
    if (!home) return;
    camera.position.copy(home.pos);
    controls.target.copy(home.target);
    controls.update();
    request();
  }

  status.textContent = opt.msgLoading;
  const loader = new STLLoader();
  loader.load(
    opt.src,
    (geometry) => {
      geometry.computeBoundingBox();
      const bb = geometry.boundingBox;
      // Centre on X/Y and put the lowest point on the plate.
      geometry.translate(-(bb.min.x + bb.max.x) / 2, -(bb.min.y + bb.max.y) / 2, -bb.min.z);
      if (!geometry.attributes.normal) geometry.computeVertexNormals();
      geometry.computeBoundingBox();
      const box = geometry.boundingBox;
      const size = box.getSize(new THREE.Vector3());

      mesh = new THREE.Mesh(geometry, material);
      scene.add(mesh);
      edges = new THREE.LineSegments(new THREE.EdgesGeometry(geometry, 30), edgeMat);
      edges.visible = opt.edges !== "false";
      scene.add(edges);

      if (opt.grid !== "false") {
        const span = Math.max(size.x, size.y) * 1.6;
        const step = span > 400 ? 50 : span > 120 ? 10 : span > 30 ? 5 : 1; // a line every step mm
        const cells = Math.ceil(span / step / 2) * 2;
        grid = new THREE.GridHelper(cells * step, cells);
        grid.rotation.x = Math.PI / 2; // GridHelper lies in XZ; turn it into the XY plate
        grid.material.transparent = true;
        grid.material.depthWrite = false;
        scene.add(grid);
      }

      applyTheme();
      frameModel(box);
      const tris = geometry.attributes.position.count / 3;
      info.textContent = `${fmt(size.x)} × ${fmt(size.y)} × ${fmt(size.z)} mm · ${tris.toLocaleString()} ${opt.msgTriangles}`;
      status.textContent = "";
      fig.classList.add("is-ready");
    },
    (e) => {
      if (e.lengthComputable && e.total) status.textContent = `${opt.msgLoading} ${Math.round((100 * e.loaded) / e.total)}%`;
    },
    () => {
      status.textContent = opt.msgError;
      fig.classList.add("is-error");
    }
  );

  // Toolbar
  const btn = (name) => fig.querySelector(`[data-act="${name}"]`);
  const press = (b, on) => b && b.setAttribute("aria-pressed", String(on));
  press(btn("rotate"), controls.autoRotate);
  press(btn("edges"), opt.edges !== "false");
  btn("reset")?.addEventListener("click", resetView);
  btn("rotate")?.addEventListener("click", (e) => {
    controls.autoRotate = !controls.autoRotate;
    press(e.currentTarget, controls.autoRotate);
    request();
  });
  btn("edges")?.addEventListener("click", (e) => {
    if (!edges) return;
    edges.visible = !edges.visible;
    press(e.currentTarget, edges.visible);
    request();
  });
  btn("wire")?.addEventListener("click", (e) => {
    material.wireframe = !material.wireframe;
    press(e.currentTarget, material.wireframe);
    request();
  });
  btn("full")?.addEventListener("click", () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else (fig.requestFullscreen || fig.webkitRequestFullscreen)?.call(fig);
  });
  // Stop auto-rotate as soon as the reader grabs the model.
  renderer.domElement.addEventListener("pointerdown", () => {
    if (controls.autoRotate) { controls.autoRotate = false; press(btn("rotate"), false); }
  });
  document.addEventListener("fullscreenchange", resize);
}

const figs = document.querySelectorAll("figure.stl[data-src]");
const io = new IntersectionObserver(
  (entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      io.unobserve(e.target);
      setup(e.target);
    }
  },
  { rootMargin: "300px 0px" }
);
figs.forEach((f) => io.observe(f));
