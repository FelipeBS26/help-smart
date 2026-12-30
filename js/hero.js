/* Foto viva do hero.
   A mesma cena foi fotografada (renderizada) com quatro luzes separadas, mais o brilho da tela
   e um mapa de profundidade. O shader mistura as luzes conforme o cursor, então as sombras
   mudam de lugar de verdade. Na rolagem, a câmera entra na tela do celular. */
window.Hero = (() => {
  const canvas = document.querySelector('.hero-live');
  const stage = document.querySelector('.hero-stage');
  const api = { progress: 0, start() {} };
  const VS = 'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}';
  const FS = `precision highp float;varying vec2 v;
  uniform sampler2D L0,L1,L2,L3,G,D;uniform float ar,ia,z,e,key,glow,fill,t;uniform vec4 w;uniform vec2 c,m;
  vec3 lin(sampler2D s,vec2 u){return pow(texture2D(s,u).rgb,vec3(2.2));}
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
  vec2 map(vec2 p){float s=max(1.,ar/1.9);float r=ia/ar*s;return vec2((p.x-.5)*s+.5,p.y*r+(r<1.&&ia>1.?.035:0.));}
  void main(){
    vec2 u=map(v);vec2 ctr=mix(c,map(vec2(.5)),e);u=c+(u-ctr)/z;
    vec2 o=m*vec2(.011,.011*ia)/z,q=u;for(int i=0;i<4;i++){q=u-o*(texture2D(D,q).r-.35);}
    float below=smoothstep(1.,1.7,q.y);q=clamp(q,.001,.999);
    vec3 k=lin(L0,q)*w.x+lin(L1,q)*w.y+lin(L2,q)*w.z+lin(L3,q)*w.w;
    vec3 col=k*key+lin(G,q)*glow;
    col=pow(clamp(col,0.,1.),vec3(1./2.2));
    col=mix(col,vec3(.075,.075,.083),below);
    col+=(h(v*917.+fract(t))-.5)*.022;
    col=mix(col,vec3(1.,.5412,0.),fill);
    gl_FragColor=vec4(col,1.);}`;

  api.start = (gsap, onReady) => {
    const gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'high-performance' });
    if (!gl) return;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a');
    gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
    const U = n => gl.getUniformLocation(pr, n);
    const u = Object.fromEntries(['ar', 'ia', 'z', 'e', 'key', 'glow', 'fill', 't', 'w', 'c', 'm'].map(n => [n, U(n)]));

    const kinds = {
      d: { aspect: 1.6, c: window.PECAS.hero.d },
      m: { aspect: 1200 / 2130, c: window.PECAS.hero.m }
    };
    const names = ['l0', 'l1', 'l2', 'l3', 'glow', 'depth'];
    const cache = {};
    let kind = null, live = false, visible = true;
    const load = k => cache[k] ||= Promise.all(names.map(async n => {
      const img = new Image(); img.src = `assets/img/hero-${k}-${n}.webp?v=3`; await img.decode();
      const tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
      for (const [p, val] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, p, val);
      return tx;
    }));
    async function pick() {
      const k = innerWidth / innerHeight <= 0.625 ? 'm' : 'd';
      if (k === kind) return;
      const tx = await load(k);
      kind = k;
      tx.forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); });
      ['L0', 'L1', 'L2', 'L3', 'G', 'D'].forEach((n, i) => gl.uniform1i(U(n), i));
    }
    function size() {
      const d = Math.min(devicePixelRatio || 1, innerWidth < 901 ? 1.5 : 1.75);
      if (canvas.width === Math.floor(stage.clientWidth * d) && canvas.height === Math.floor(stage.clientHeight * d)) return;
      canvas.width = stage.clientWidth * d; canvas.height = stage.clientHeight * d;
      gl.viewport(0, 0, canvas.width, canvas.height);
    }

    const s = { x: 0.35, lx: 0.35, y: 0, key: 0.3, glow: 1, px: 0, py: 0 };
    const to = { x: 0.35, y: 0 };
    let touched = -9;
    addEventListener('pointermove', ev => {
      if (ev.pointerType === 'touch') return;
      to.x = ev.clientX / innerWidth; to.y = ev.clientY / innerHeight - 0.5; touched = performance.now() / 1000;
    }, { passive: true });

    let full = false;
    function draw(time) {
      const f = api.progress > 0.985;
      if (f !== full) { full = f; stage.classList.toggle('is-full', f); }
      if (!live || !visible || !kind || f) return;
      if (time - touched > 3) { to.x = 0.42 + Math.sin(time * 0.35) * 0.36; to.y = Math.sin(time * 0.27) * 0.25; }
      s.px += (to.x - 0.5 - s.px) * 0.045; s.py += (to.y - s.py) * 0.045;
      const p = api.progress, lp = (s.px + 0.5) * 3, i = kinds[kind];
      const w = [0, 1, 2, 3].map(n => Math.max(0, 1 - Math.abs(Math.min(3, Math.max(0, lp)) - n)));
      const zoom = Math.exp(p * Math.log(24)), ease = p * p * (3 - 2 * p);
      gl.uniform1f(u.ar, canvas.width / canvas.height); gl.uniform1f(u.ia, i.aspect);
      gl.uniform2f(u.c, i.c[0], i.c[1]); gl.uniform2f(u.m, s.px * 2, s.py * 2);
      gl.uniform4f(u.w, ...w); gl.uniform1f(u.z, zoom); gl.uniform1f(u.e, ease);
      gl.uniform1f(u.key, s.key * (1 - Math.min(1, p * 1.6))); gl.uniform1f(u.glow, s.glow);
      gl.uniform1f(u.fill, Math.min(1, Math.max(0, (p - (kind === 'm' ? 0.58 : 0.72)) / 0.26))); gl.uniform1f(u.t, time % 10);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    // a bateria está em 1%: de vez em quando a tela falha
    function falter() {
      gsap.timeline({ delay: 6 + Math.random() * 6, onComplete: falter })
        .to(s, { glow: 0.45, duration: 0.16, ease: 'power2.out' }).to(s, { glow: 1, duration: 0.9, ease: 'power2.out' });
    }
    size();
    pick().then(() => {
      live = true; draw(0); canvas.classList.add('is-live');
      gsap.to(s, { key: 0.8, duration: 2.2, ease: 'power2.inOut', delay: 0.15 });
      falter(); onReady && onReady();
    }).catch(() => { live = false; });
    addEventListener('resize', () => { size(); pick().catch(() => {}); });
    new IntersectionObserver(([en]) => { visible = en.isIntersecting; }).observe(stage);
    gsap.ticker.add(draw);
    canvas.addEventListener('webglcontextlost', () => { live = false; canvas.classList.remove('is-live'); });
  };
  return api;
})();
