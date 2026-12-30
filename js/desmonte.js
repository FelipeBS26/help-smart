/* Celular que se desmonta: 90 quadros ligados à rolagem. window.PECAS traz, para cada quadro,
   a posição de cada peça na imagem; é o que mantém o ponto laranja em cima dela. */
window.Desmonte = {
  start(gsap, ScrollTrigger, scrollTo) {
    const root = document.querySelector('.open'), cv = root.querySelector('.open-canvas'), cx = cv.getContext('2d');
    const dot = root.querySelector('.open-dot'), items = [...root.querySelectorAll('.parts li')];
    const track = window.PECAS.track, N = track.length;
    const order = ['tela', 'bateria', 'conector', 'audio', 'placa', 'camera'];
    const nudge = { tela: [0, 0.04], bateria: [0, 0], conector: [-0.04, 0], audio: [0.045, 0], placa: [0, 0], camera: [0.05, 0] };
    const small = matchMedia('(max-width: 900px)');
    const frames = new Array(N), state = { f: 0 };
    let W, H, on = -1;
    root.classList.add('is-live');

    const dir = () => (small.matches ? 'assets/seq-m/' : 'assets/seq/');
    const get = i => frames[i] || (frames[i] = (() => { const im = new Image(); im.src = `${dir()}${String(i).padStart(3, '0')}.webp`; im.onload = () => { im.ok = true; paint(); }; return im; })());
    let begun = false;
    const preload = () => { if (begun) return; begun = true; for (const step of [15, 5, 1]) for (let i = 0; i < N; i += step) get(i); get(N - 1); };
    ScrollTrigger.create({ trigger: root, start: 'top 350%', onEnter: preload, onRefresh: s => s.progress > 0 && preload() });

    function size() {
      const d = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; H = cv.clientHeight;
      cv.width = W * d; cv.height = H * d; cx.setTransform(d, 0, 0, d, 0, 0); cx.imageSmoothingQuality = 'high'; paint();
    }
    function nearest(i) { for (let k = 0; k < N; k++) { if (frames[i - k]?.ok) return frames[i - k]; if (frames[i + k]?.ok) return frames[i + k]; } }
    // no celular a imagem é maior que a tela: o enquadramento segue a peça da vez (média de quadros vizinhos)
    function panAt(f) {
      let sum = 0;
      for (let d = -4; d <= 4; d++) {
        const g = Math.min(N - 1, Math.max(0, f + d)), n = order[Math.min(5, Math.max(0, Math.floor((g - 13) / 10)))];
        sum += g < 14 || g >= 75 ? 0.5 : Math.min(0.72, Math.max(0.28, track[Math.round(g)][n][0]));
      }
      return sum / 9;
    }
    function paint() {
      const i = Math.round(state.f), im = nearest(i); cx.clearRect(0, 0, W, H);
      const k = Math.min(5, Math.max(0, Math.floor((state.f - 13) / 10))), inside = state.f >= 15 && state.f < 74;
      const a = track[Math.floor(state.f)], b = track[Math.min(N - 1, Math.ceil(state.f))], q = state.f % 1, name = order[k];
      const px = a[name][0] + (b[name][0] - a[name][0]) * q, py = a[name][1] + (b[name][1] - a[name][1]) * q;
      let w, h, x, y;
      if (small.matches) {
        w = Math.min(W * 1.7, (H - 330) * 1.4); h = w * 0.75;
        x = W / 2 - w * panAt(state.f); y = 130 + (H - 330 - h) / 2;
      } else {
        w = Math.min(W * 0.7, H * 1.3); h = w * 0.75; x = Math.max(W - w * 0.97 - Math.max(0, (W * 0.7 - w) / 2), W * 0.32); y = (H - h) / 2 + H * 0.02;
      }
      if (im) cx.drawImage(im, x, y, w, h);
      dot.style.opacity = inside && im ? 1 : 0;
      dot.style.transform = `translate(${x + (px + nudge[name][0]) * w}px,${y + (py + nudge[name][1]) * h}px)`;
      if (k !== on) { on = k; items.forEach((li, n) => { li.classList.toggle('is-on', n === k); li.firstElementChild.setAttribute('aria-current', n === k); }); }
    }
    const st = ScrollTrigger.create({ trigger: root, start: 'top top', end: 'bottom bottom', onUpdate: s => { state.f = s.progress * (N - 1); paint(); } });
    items.forEach((li, n) => {
      const go = () => scrollTo(st.start + (st.end - st.start) * ((14 + n * 10 + 6) / (N - 1)));
      li.firstElementChild.addEventListener('click', go);
    });
    addEventListener('resize', size); size();
  }
};
