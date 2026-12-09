// Açılış: battaniyenin üstünde kurdeleli iki katlı pijama. Kaydırdıkça kurdele çözülür, takımlar kumaş gibi açılır.
// Video kareleri yok: gerçek ürün fotoğrafları WebGL'de katlanıp açılır, kaydırma yumuşatılır (her ekranda akıcı).
// Arka plan: Higgsfield görseli + Kling 3.0 peri ışığı döngüsü.
const PX = 1000; // ürün fotoğrafında 1 dünya birimi = 1000 px (fotoğraf 1000×1500)
const box = (x0, y0, x1, y1) => ({ w: (x1 - x0) / PX, h: (y1 - y0) / PX, x: ((x0 + x1) / 2 - 500) / PX, y: (750 - (y0 + y1) / 2) / PX });
const OUTFITS = [
  { id: 'g', top: box(150, 28, 843, 627), pants: box(286, 634, 705, 1471), delay: 0, rot: [-0.07, 0.05] },
  { id: 's', top: box(154, 41, 826, 595), pants: box(293, 597, 701, 1436), delay: 0.07, rot: [0.06, -0.045] },
];
// Katlar (katlanma sırasıyla; açılış tersten). Çizgi yerel koordinatta: [x, y, nx, ny]; kanat n yönünde, hepsi arkaya.
const FOLDS = {
  top: (w, h) => [[-0.19 * w, 0, -1, 0], [0.19 * w, 0, 1, 0], [0, -0.02 * h, 0, -1]],
  pants: (w, h) => [[0, 0, -1, 0], [0, 0, 0, -1], [0, 0.25 * h, 0, 1]],
};
const CENTER = { top: (w, h) => [0, 0.24 * h], pants: (w, h) => [0.25 * w, 0.125 * h] };
const HINGE = [0.004, 0.009, 0.019];
const N = 96;
const STAGES = [[0.15, 'gift'], [0.64, 'open'], [0.76, 'flat'], [1.01, 'end']];

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };

const VS_G = `
in vec2 a_uv;
uniform mat4 u_vp; uniform vec2 u_size; uniform vec4 u_fl[3]; uniform vec4 u_fp[3];
uniform vec2 u_anchor; uniform vec3 u_T; uniform float u_rot; uniform vec2 u_sh;
out vec2 v_uv; out vec3 v_n; out float v_z;
vec3 fold(vec3 p, vec4 L, vec4 F) {
  float th = F.x;
  if (th < 1e-4) return p;
  vec2 n = L.zw;
  float d = dot(p.xy - L.xy, n);
  if (d <= 0.) return p;
  p.z = -p.z;
  float zc = F.y + F.z * sin(th);
  float rho = max(zc - p.z, 1e-4);
  float arc = th * rho, dd, z;
  if (d < arc) { float ph = d / rho; dd = rho * sin(ph); z = zc - rho * cos(ph); }
  else { float e = d - arc; dd = rho * sin(th) + e * cos(th); z = zc - rho * cos(th) + e * sin(th); }
  p.xy += (dd - d) * n;
  p.z = -z;
  return p;
}
vec3 local(vec2 uv) {
  vec3 p = vec3((uv - .5) * u_size, 0.);
  for (int i = 0; i < 3; i++) p = fold(p, u_fl[i], u_fp[i]);
  return p;
}
void main() {
  vec3 p = local(a_uv);
  float e = 1. / ${N}.;
  vec3 n = normalize(cross(local(a_uv + vec2(e, 0.)) - p, local(a_uv + vec2(0., e)) - p));
  float c = cos(u_rot), s = sin(u_rot);
  vec2 q = p.xy - u_anchor;
  vec3 w = vec3(c * q.x - s * q.y + u_T.x, s * q.x + c * q.y + u_T.y, p.z + u_T.z);
  v_n = vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z);
  v_uv = a_uv; v_z = w.z;
#ifdef SHADOW
  w.xy += u_sh * (w.z + .012); w.z = 0.;
#endif
  gl_Position = u_vp * vec4(w, 1.);
}`;
const FS_G = `
uniform sampler2D u_tex; uniform vec3 u_L;
in vec2 v_uv; in vec3 v_n; in float v_z;
out vec4 o;
void main() {
  vec4 t = texture(u_tex, v_uv);
  if (t.a < .02) discard;
  // eğik açıda küçük mip seviyeleri kenar saydamlığını içeri taşır; alfayı keskinleştir
  float a = smoothstep(.2, .7, t.a);
  vec3 col = t.rgb / t.a;
  vec3 n = normalize(v_n);
  if (n.z < 0.) n = -n;
  float k = dot(n, u_L) / u_L.z;
  float sh = clamp(mix(1., k, .55), .5, 1.05);
  if (!gl_FrontFacing) sh *= .9;
  o = vec4(col * sh * a, a);
}`;
const FS_S = `
uniform sampler2D u_tex;
in vec2 v_uv; in vec3 v_n; in float v_z;
out vec4 o;
void main() {
  float a = step(.35, texture(u_tex, v_uv).a) * (1. - .6 * smoothstep(0., .3, v_z));
  o = vec4(0., 0., 0., a);
}`;
const VS_Q = `
in vec2 a_p; out vec2 v_uv;
void main() { v_uv = a_p * .5 + .5; gl_Position = vec4(a_p, 0., 1.); }`;
const FS_BLUR = `
uniform sampler2D u_tex; uniform vec2 u_d;
in vec2 v_uv; out vec4 o;
void main() {
  float w[5] = float[](.227, .1945, .1216, .054, .0162);
  float a = texture(u_tex, v_uv).a * w[0];
  for (int i = 1; i < 5; i++) a += (texture(u_tex, v_uv + u_d * float(i)).a + texture(u_tex, v_uv - u_d * float(i)).a) * w[i];
  o = vec4(0., 0., 0., a);
}`;
const FS_COMP = `
uniform sampler2D u_tex; uniform float u_k;
in vec2 v_uv; out vec4 o;
void main() { float a = texture(u_tex, v_uv).a * u_k; o = vec4(vec3(.15, .06, .03) * a, a); }`;
const VS_R = `
in vec3 a_p; in vec2 a_uv; in vec2 a_k;
uniform mat4 u_vp;
out vec2 v_uv; out vec2 v_k;
void main() { v_uv = a_uv; v_k = a_k; gl_Position = u_vp * vec4(a_p, 1.); }`;
const FS_R = `
uniform sampler2D u_bow;
in vec2 v_uv; in vec2 v_k; out vec4 o;
void main() {
  if (v_k.x > .5) { o = texture(u_bow, v_uv) * v_k.y; return; }
  float y = v_uv.y, ay = abs(y);
  float sheen = .6 + .62 * exp(-pow((y - .3) * 2.3, 2.)) - .2 * ay * ay;
  float a = (1. - smoothstep(.84, 1., ay)) * (1. - smoothstep(.96, 1., v_uv.x)) * v_k.y;
  vec3 c = vec3(.76, .07, .13) * sheen * (1. + .035 * sin(y * 46.));
  o = vec4(c * a, a);
}`;

function init(sec) {
  const cv = sec.querySelector('.unfold-cv');
  const bg = sec.querySelector('.unfold-bg');
  const tags = [...sec.querySelectorAll('.unfold-tag')];
  const bar = sec.querySelector('.unfold-bar i');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still) sec.classList.add('is-still');

  function setStage(p) {
    const stage = still ? 'end' : STAGES.find(([to]) => p < to)[1];
    if (sec.dataset.stage !== stage) sec.dataset.stage = stage;
    sec.classList.toggle('is-moving', p > 0.02);
    if (bar) bar.style.transform = `scaleX(${p})`;
  }

  const gl = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true });
  if (!gl) { sec.classList.add('is-still', 'no-gl'); setStage(1); return; }

  const prog = (vs, fs, defs = '', attr = null) => {
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, `#version 300 es\nprecision highp float;\n${defs}${src}`);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    if (attr) gl.bindAttribLocation(p, 0, attr);
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(p));
    const u = {};
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) { const name = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[name] = gl.getUniformLocation(p, name); }
    return { p, u };
  };
  const P = {
    g: prog(VS_G, FS_G, '', 'a_uv'),
    s: prog(VS_G, FS_S, '#define SHADOW\n', 'a_uv'),
    blur: prog(VS_Q, FS_BLUR, '', 'a_p'),
    comp: prog(VS_Q, FS_COMP, '', 'a_p'),
    r: prog(VS_R, FS_R),
  };

  // Izgara: tüm parçalar aynı ızgarayı kullanır, şekli gölgelendirici verir
  const uv = new Float32Array((N + 1) * (N + 1) * 2);
  for (let j = 0, k = 0; j <= N; j++) for (let i = 0; i <= N; i++) { uv[k++] = i / N; uv[k++] = j / N; }
  const idx = new Uint16Array(N * N * 6);
  for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const a = j * (N + 1) + i, b = a + 1, c = a + N + 2, d = a + N + 1;
    idx.set([a, b, c, a, c, d], k); k += 6;
  }
  const grid = gl.createVertexArray();
  gl.bindVertexArray(grid);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, uv, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);

  const tri = gl.createVertexArray();
  gl.bindVertexArray(tri);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

  const RQ = OUTFITS.length * 5 * 6;
  const rData = new Float32Array(RQ * 7);
  const rib = gl.createVertexArray();
  gl.bindVertexArray(rib);
  const rBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, rBuf);
  gl.bufferData(gl.ARRAY_BUFFER, rData.byteLength, gl.DYNAMIC_DRAW);
  [['a_p', 3, 0], ['a_uv', 2, 12], ['a_k', 2, 20]].forEach(([n, s, o]) => {
    const l = gl.getAttribLocation(P.r.p, n);
    gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, s, gl.FLOAT, false, 28, o);
  });
  gl.bindVertexArray(null);

  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  const texture = (src) => {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameterf(gl.TEXTURE_2D, gl.TEXTURE_MAX_LOD, 4);
    if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    return t;
  };
  const bowTex = texture(drawBow());

  // Gölge: düşük çözünürlüklü iki doku arasında yatay/dikey bulanıklaştırma
  const fbo = [0, 1].map(() => {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return { t, f: gl.createFramebuffer(), w: 0, h: 0 };
  });
  const sizeFbo = (w, h) => {
    for (const b of fbo) {
      if (b.w === w && b.h === h) continue;
      b.w = w; b.h = h;
      gl.bindTexture(gl.TEXTURE_2D, b.t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      gl.bindFramebuffer(gl.FRAMEBUFFER, b.f);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, b.t, 0);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  };

  // Parçalar (her takım: önce pantolon, üstüne üst)
  const pieces = [];
  OUTFITS.forEach((o, oi) => {
    for (const kind of ['pants', 'top']) {
      const b = o[kind];
      pieces.push({
        o, oi, kind, b, tex: null,
        lines: new Float32Array(FOLDS[kind](b.w, b.h).flat()),
        fc: CENTER[kind](b.w, b.h),
        rot: o.rot[kind === 'top' ? 0 : 1],
        src: `assets/acilis/kat/${o.id}_${kind}.webp`,
      });
    }
  });
  const ready = Promise.all(pieces.map((pc) => new Promise((ok) => {
    const im = new Image();
    im.onload = () => { pc.tex = texture(im); ok(); };
    im.onerror = () => ok();
    im.src = pc.src;
  })));

  const L = (() => { const v = [-0.45, 0.55, 1]; const l = Math.hypot(...v); return v.map((x) => x / l); })();
  let view = null, vp = null, cur = still ? 1 : 0, target = cur, raf = 0, last = 0, loaded = false;

  function layout() {
    const W = cv.clientWidth, H = cv.clientHeight;
    if (!W || !H) return;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    sizeFbo(Math.max(1, Math.round(cv.width / 3)), Math.max(1, Math.round(cv.height / 3)));
    const A = W / H;
    const portrait = A < 1 || W <= 700;
    // Z0: başta kamera paketlere yakın (açıldıkça geri çekilir); pc: paketler başta birbirine yakın durur
    let Hv, cx, cy, t0, Z0, pc;
    if (!portrait) {
      Hv = Math.max(1.84, 1.66 / (0.56 * A));
      const rx = (0.71 - 0.5) * Hv * A;
      cx = [rx - 0.41, rx + 0.41]; cy = -0.05; Z0 = 0.6; pc = 0.62;
      t0 = [rx - (0.71 - 0.5) * Hv * Z0 * A, cy - 0.05];
    } else {
      Hv = Math.max(1.7 / (0.95 * A), 2.5);
      cx = [-0.42, 0.42]; cy = (0.5 - 0.64) * Hv; Z0 = 0.74; pc = 0.48;
      t0 = [0, cy - 0.05 + (0.66 - 0.5) * Hv * Z0];
    }
    view = { W, H, A, Hv, cx, cy, portrait, Z0, t0, pc };
    render(cur);
  }

  // Kamera: üstten, hafif eğik. Paketlerin yakınından başlar, takımlar açıldıkça geri çekilir.
  function camera(e) {
    const { A, Hv, Z0, t0 } = view;
    const h = Hv * (Z0 + (1 - Z0) * e);
    const tx = t0[0] * (1 - e), ty = t0[1] * (1 - e);
    const fov = 0.52, tilt = 0.16;
    const D = h / 2 / Math.tan(fov / 2);
    const eye = [tx, ty - D * Math.sin(tilt), D * Math.cos(tilt)];
    if (bg) {
      const s = Hv / h, k = view.H / Hv;
      bg.style.transform = `translate(${(-tx * k * s).toFixed(1)}px, ${(ty * k * s).toFixed(1)}px) scale(${s.toFixed(4)})`;
    }
    return mul(perspective(fov, A, D * 0.3, D * 3), lookAt(eye, [tx, ty, 0], [0, 1, 0]));
  }

  function pieceState(pc, p) {
    const { o, oi, kind, b, fc, rot } = pc;
    const t = clamp((p - (kind === 'top' ? 0.14 : 0.26) - o.delay) / 0.3);
    const m = ease(smooth(0.08, 1, t));
    const fp = new Float32Array(12);
    for (let i = 0; i < 3; i++) {
      const s = 0.04 + (2 - i) * 0.24;
      fp.set([Math.PI * (1 - ease(clamp((t - s) / 0.42))), HINGE[i], 0.07, 0], i * 4);
    }
    const ox = view.cx[oi], oy = view.cy;
    const px = (view.cx[0] + view.cx[1]) / 2 + (ox - (view.cx[0] + view.cx[1]) / 2) * view.pc;
    const pile = kind === 'top' ? [px + 0.012, oy - 0.07] : [px - 0.01, oy - 0.11];
    const fin = [ox + b.x, oy + b.y];
    const lift = Math.sin(Math.PI * clamp(t / 0.92)) * (kind === 'top' ? 0.17 : 0.1);
    const zPile = kind === 'top' ? 0.085 : 0.04, zFlat = kind === 'top' ? 0.003 : 0;
    return {
      fp,
      anchor: [fc[0] * (1 - m), fc[1] * (1 - m)],
      T: [pile[0] + (fin[0] - pile[0]) * m, pile[1] + (fin[1] - pile[1]) * m, zPile + (zFlat - zPile) * m + lift],
      rot: rot * (1 - m),
    };
  }

  function drawPieces(pr, states) {
    gl.useProgram(pr.p);
    gl.uniformMatrix4fv(pr.u.u_vp, false, vp);
    if (pr.u.u_L) gl.uniform3fv(pr.u.u_L, L);
    if (pr.u.u_sh) gl.uniform2f(pr.u.u_sh, 0.45, -0.55);
    gl.uniform1i(pr.u.u_tex, 0);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindVertexArray(grid);
    pieces.forEach((pc, i) => {
      if (!pc.tex) return;
      const s = states[i];
      gl.uniform2f(pr.u.u_size, pc.b.w, pc.b.h);
      gl.uniform4fv(pr.u.u_fl, pc.lines);
      gl.uniform4fv(pr.u.u_fp, s.fp);
      gl.uniform2fv(pr.u.u_anchor, s.anchor);
      gl.uniform3fv(pr.u.u_T, s.T);
      gl.uniform1f(pr.u.u_rot, s.rot);
      gl.bindTexture(gl.TEXTURE_2D, pc.tex);
      gl.drawElements(gl.TRIANGLES, idx.length, gl.UNSIGNED_SHORT, 0);
    });
  }

  // Kurdele: iki şerit (dört yarım) ve fiyonk; çözülünce yarımlar dışarı kayar, fiyonk söner
  function ribbons(p, states) {
    let k = 0;
    const put = (x, y, z, u, v, kind, a) => { rData.set([x, y, z, u, v, kind, a], k); k += 7; };
    const band = (c, z, ax, s0, s1, hw, a) => {
      const px = -ax[1], py = ax[0];
      const at = (s, w) => [c[0] + ax[0] * s + px * w, c[1] + ax[1] * s + py * w];
      const q = [[at(s0, -hw), 0, -1], [at(s1, -hw), 1, -1], [at(s1, hw), 1, 1], [at(s0, hw), 0, 1]];
      for (const i of [0, 1, 2, 0, 2, 3]) put(q[i][0][0], q[i][0][1], z, q[i][1], q[i][2], 0, a);
    };
    OUTFITS.forEach((o, oi) => {
      const ti = pieces.findIndex((pc) => pc.oi === oi && pc.kind === 'top');
      const st = states[ti], pc = pieces[ti];
      const r = clamp((p - 0.03 - o.delay * 0.5) / 0.11);
      const c = [st.T[0], st.T[1]], z = st.T[2] + 0.004;
      const ca = Math.cos(st.rot), sa = Math.sin(st.rot);
      const hx = 0.19 * pc.b.w + 0.008, hy = 0.26 * pc.b.h + 0.008;
      const slide = ease(r) * 0.13, a = 1 - smooth(0.12, 0.75, r), lift = r * 0.02;
      for (const [dx, dy, len] of [[ca, sa, hx], [-ca, -sa, hx], [-sa, ca, hy], [sa, -ca, hy]]) {
        band(c, z + lift, [dx, dy], slide, slide + len, 0.0135, a);
      }
      const ba = 1 - smooth(0, 0.38, r), sc = 0.1 * (1 + 0.25 * r), ang = st.rot + r * 0.4;
      const cb = Math.cos(ang) * sc, sb = Math.sin(ang) * sc;
      const cn = [[-1, -1, 0, 0], [1, -1, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]]
        .map(([x, y, u, v]) => [c[0] + x * cb - y * sb, c[1] + x * sb + y * cb, u, v]);
      for (const i of [0, 1, 2, 0, 2, 3]) put(cn[i][0], cn[i][1], z + 0.006 + lift, cn[i][2], cn[i][3], 1, ba);
    });
    gl.useProgram(P.r.p);
    gl.uniformMatrix4fv(P.r.u.u_vp, false, vp);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, bowTex);
    gl.uniform1i(P.r.u.u_bow, 0);
    gl.bindVertexArray(rib);
    gl.bindBuffer(gl.ARRAY_BUFFER, rBuf);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, rData);
    gl.drawArrays(gl.TRIANGLES, 0, RQ);
  }

  function render(p) {
    if (!view || !loaded) return;
    vp = camera(smooth(0.06, 0.5, p));
    const states = pieces.map((pc) => pieceState(pc, p));

    // 1) gölge dokusu
    gl.disable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo[0].f);
    gl.viewport(0, 0, fbo[0].w, fbo[0].h);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.blendEquation(gl.MAX);
    gl.blendFunc(gl.ONE, gl.ONE);
    drawPieces(P.s, states);
    gl.blendEquation(gl.FUNC_ADD);
    gl.disable(gl.BLEND);
    gl.useProgram(P.blur.p);
    gl.bindVertexArray(tri);
    gl.uniform1i(P.blur.u.u_tex, 0);
    gl.activeTexture(gl.TEXTURE0);
    for (const [from, to, dx, dy] of [[0, 1, 1, 0], [1, 0, 0, 1], [0, 1, 1, 0], [1, 0, 0, 1]]) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, fbo[to].f);
      gl.bindTexture(gl.TEXTURE_2D, fbo[from].t);
      gl.uniform2f(P.blur.u.u_d, (dx * 1.6) / fbo[0].w, (dy * 1.6) / fbo[0].h);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }

    // 2) sahne
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, cv.width, cv.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(P.comp.p);
    gl.bindVertexArray(tri);
    gl.bindTexture(gl.TEXTURE_2D, fbo[0].t);
    gl.uniform1i(P.comp.u.u_tex, 0);
    gl.uniform1f(P.comp.u.u_k, 0.62);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(true);
    drawPieces(P.g, states);
    gl.depthMask(false);
    ribbons(p, states);
    gl.depthMask(true);
    placeTags();
  }

  function project(x, y, z) {
    const m = vp;
    const X = m[0] * x + m[4] * y + m[8] * z + m[12], Y = m[1] * x + m[5] * y + m[9] * z + m[13], Wc = m[3] * x + m[7] * y + m[11] * z + m[15];
    return [((X / Wc + 1) / 2) * view.W, ((1 - Y / Wc) / 2) * view.H];
  }
  function placeTags() {
    for (const t of tags) {
      const oi = +t.dataset.o, o = OUTFITS[oi];
      const x = view.cx[oi], y = view.cy;
      const [sx, sy] = view.portrait
        ? project(x, y + o.pants.y - o.pants.h / 2 - 0.07, 0)
        : project(x + o.top.w * 0.42, y + o.top.y + o.top.h * 0.36, 0);
      const half = t.offsetWidth / 2 + 8;
      t.style.left = `${Math.min(view.W - half, Math.max(half, sx))}px`;
      t.style.top = `${Math.min(view.H - 26, sy)}px`;
    }
  }

  function tick(now) {
    raf = 0;
    const dt = Math.min(0.05, Math.max(0.001, (now - last) / 1000));
    last = now;
    cur += (target - cur) * (1 - Math.exp(-dt * 7));
    if (Math.abs(target - cur) < 0.0003) cur = target;
    render(cur);
    if (cur !== target) raf = requestAnimationFrame(tick);
  }
  function onScroll() {
    const r = sec.getBoundingClientRect();
    const span = sec.offsetHeight - innerHeight;
    target = still ? 1 : clamp(-r.top / Math.max(1, span));
    setStage(target);
    if (!raf && loaded) { last = performance.now(); raf = requestAnimationFrame(tick); }
  }

  ready.then(() => { loaded = true; sec.classList.add('is-ready'); layout(); onScroll(); });
  addEventListener('scroll', onScroll, { passive: true });
  new ResizeObserver(layout).observe(cv);
  cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); sec.classList.add('is-still', 'no-gl'); });
  setStage(target);

  // Arka plan videosu yalnızca görünürken oynar
  const vid = sec.querySelector('.unfold-bg video');
  if (vid && !still) {
    new IntersectionObserver(([e]) => { if (e.isIntersecting) vid.play().catch(() => {}); else vid.pause(); }).observe(sec);
  }
}

function drawBow() {
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const x = c.getContext('2d');
  x.translate(256, 250);
  const grad = (x0, y0, x1, y1) => {
    const g = x.createLinearGradient(x0, y0, x1, y1);
    g.addColorStop(0, '#ff6670'); g.addColorStop(0.42, '#d42232'); g.addColorStop(1, '#7a0a15');
    return g;
  };
  x.shadowColor = 'rgba(40, 8, 4, .45)'; x.shadowBlur = 22; x.shadowOffsetX = 8; x.shadowOffsetY = 12;
  for (const s of [-1, 1]) { // kuyruklar
    x.save(); x.rotate(s * 0.42);
    x.beginPath();
    x.moveTo(-20, 0); x.bezierCurveTo(-24, 80, -30 + s * 8, 150, -30, 214); x.lineTo(0, 188); x.lineTo(30, 214);
    x.bezierCurveTo(30 + s * 8, 150, 24, 80, 20, 0); x.closePath();
    x.fillStyle = grad(-30, 0, 30, 0); x.fill();
    x.restore();
  }
  for (const s of [-1, 1]) { // ilmekler
    x.beginPath();
    x.moveTo(0, 0);
    x.bezierCurveTo(s * 50, -150, s * 236, -160, s * 214, -40);
    x.bezierCurveTo(s * 200, 30, s * 70, 40, 0, 0);
    x.fillStyle = grad(0, -140, s * 40, 40); x.fill();
  }
  x.shadowColor = 'transparent';
  for (const s of [-1, 1]) { // ilmek içi ve parlama
    x.beginPath(); x.ellipse(s * 128, -52, 58, 20, s * -0.42, 0, Math.PI * 2);
    x.fillStyle = 'rgba(70, 4, 12, .55)'; x.fill();
    x.beginPath(); x.moveTo(s * 30, -40); x.bezierCurveTo(s * 70, -120, s * 170, -130, s * 196, -70);
    x.strokeStyle = 'rgba(255, 190, 190, .5)'; x.lineWidth = 7; x.lineCap = 'round'; x.stroke();
  }
  const g = x.createRadialGradient(-10, -12, 4, 0, 0, 48); // düğüm
  g.addColorStop(0, '#ff7a82'); g.addColorStop(0.5, '#cf1f2e'); g.addColorStop(1, '#850c18');
  x.beginPath();
  if (x.roundRect) x.roundRect(-38, -32, 76, 64, 22); else x.rect(-38, -32, 76, 64);
  x.fillStyle = g; x.fill();
  return c;
}

function perspective(fov, a, n, f) {
  const f1 = 1 / Math.tan(fov / 2), nf = 1 / (n - f);
  return [f1 / a, 0, 0, 0, 0, f1, 0, 0, 0, 0, (f + n) * nf, -1, 0, 0, 2 * f * n * nf, 0];
}
function lookAt(e, c, up) {
  const nrm = (v) => { const l = Math.hypot(...v); return v.map((q) => q / l); };
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const z = nrm(e.map((v, i) => v - c[i])), x = nrm(cross(up, z)), y = cross(z, x);
  return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1];
}
function mul(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    let s = 0;
    for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
    o[c * 4 + r] = s;
  }
  return o;
}

const sec = document.querySelector('.unfold');
if (sec) init(sec);
