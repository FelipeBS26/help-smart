(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement, bar = $('.bar');
  const lib = window.gsap && window.ScrollTrigger;
  let lenis = null;
  const scrollTo = t => lenis ? lenis.scrollTo(t, { duration: 1.5 }) : (typeof t === 'number' ? window.scrollTo(0, t) : t.scrollIntoView());

  /* ---------- barra e menu ---------- */
  const grounds = $$('[data-ground]');
  let last = scrollY;
  function onScroll() {
    const y = scrollY, solid = y > innerHeight * 0.35;
    if (Math.abs(y - last) > 6) { bar.classList.toggle('is-hidden', y > last && solid); last = y; }
    bar.classList.toggle('is-solid', solid);
    const g = grounds.find(s => { const r = s.getBoundingClientRect(); return r.top <= 40 && r.bottom > 40; });
    if (g) bar.dataset.theme = g.classList.contains('hero') && window.Hero.progress > 0.6 ? 'orange' : g.dataset.ground;
  }
  addEventListener('scroll', onScroll, { passive: true });

  const menu = $('#menu'), mbtn = $('.menu-btn');
  function toggle(open) {
    menu.hidden = !open; mbtn.setAttribute('aria-expanded', open); mbtn.textContent = open ? 'Fechar' : 'Menu';
    bar.classList.toggle('menu-open', open); $('main').inert = $('.foot').inert = open;
    document.body.style.overflow = open ? 'hidden' : '';
    lenis && (open ? lenis.stop() : lenis.start());
    if (open && lib && !calm) gsap.fromTo('.menu nav a', { yPercent: 60, opacity: 0 }, { yPercent: 0, opacity: 1, duration: 0.7, stagger: 0.05, ease: 'expo.out' });
  }
  mbtn.addEventListener('click', () => toggle(menu.hidden));
  addEventListener('keydown', e => { if (e.key === 'Escape' && !menu.hidden) { toggle(false); mbtn.focus(); } });
  matchMedia('(min-width: 901px)').addEventListener('change', e => e.matches && !menu.hidden && toggle(false));

  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]'); if (!a) return;
    const t = $(a.getAttribute('href')); if (!t) return;
    e.preventDefault(); if (!menu.hidden) toggle(false);
    if (a.dataset.device) pickDevice(a.dataset.device);
    scrollTo(t.id === 'inicio' ? 0 : t); history.replaceState(null, '', a.getAttribute('href'));
    t.setAttribute('tabindex', '-1'); t.focus({ preventScroll: true }); t.style.outline = 'none';
  });

  /* ---------- aparelhos ---------- */
  const panels = $$('.panel');
  panels.forEach(p => ['pointerenter', 'focus'].forEach(ev => p.addEventListener(ev, e => {
    if (e.pointerType === 'touch') return; panels.forEach(q => q.classList.toggle('is-on', q === p));
  })));

  /* ---------- orçamento ---------- */
  const form = $('.quote-form'), out = n => $(`[data-out=${n}]`);
  const issues = {
    tela: ['está com a tela quebrada', 'Troca de tela costuma ficar pronta em até 2 horas.'],
    bateria: ['não segura mais a bateria', 'Troca de bateria costuma ficar pronta em até 2 horas.'],
    carga: ['não carrega', 'O prazo sai junto com o orçamento, na hora.'],
    audio: ['está sem áudio', 'O prazo sai junto com o orçamento, na hora.'],
    agua: ['caiu na água', 'Reparo na placa pode levar de 24 a 48 horas. Deixe o aparelho desligado.'],
    camera: ['está com a câmera falhando', 'O prazo sai junto com o orçamento, na hora.'],
    outro: ['parou e eu não sei o motivo', 'A avaliação é grátis e o valor sai na hora.']
  };
  function swap(el, txt) {
    if (el.textContent === txt) return; el.textContent = txt;
    if (lib && !calm) gsap.fromTo(el, { clipPath: 'inset(0 0 100% 0)', y: '0.5em' }, { clipPath: 'inset(-10% -5% -25% -5%)', y: 0, duration: 0.7, ease: 'expo.out', clearProps: 'all' });
  }
  function quote() {
    const d = form.elements.device.value, [say, eta] = issues[form.elements.issue.value];
    swap(out('device'), d); swap(out('issue'), say + '.'); out('eta').textContent = eta;
    $('[data-send]').href = 'https://wa.me/5555999982427?text=' + encodeURIComponent(`Olá! Meu ${d} ${say}. Podem me passar um orçamento?`);
  }
  function pickDevice(d) { form.elements.device.value = d; quote(); }
  form.addEventListener('change', quote); form.addEventListener('submit', e => e.preventDefault()); quote();

  /* ---------- movimento ---------- */
  onScroll();
  if (!lib || calm) return;
  gsap.registerPlugin(ScrollTrigger, SplitText);
  root.classList.add('can-move');

  lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 1, autoRaf: false });
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
  window.lenis = lenis;

  // hero: a câmera entra na tela do celular
  ScrollTrigger.create({ trigger: '.hero', start: 'top top', end: () => '+=' + innerHeight * 1.3, onUpdate: s => { window.Hero.progress = s.progress; } });
  gsap.timeline({ scrollTrigger: { trigger: '.hero', start: 'top top', end: () => '+=' + innerHeight * 0.4, scrub: true } })
    .to('.hero-copy', { yPercent: -18, autoAlpha: 0, ease: 'none' });
  window.Hero.start(gsap);
  window.Desmonte.start(gsap, ScrollTrigger, scrollTo);

  // textos revelados por máscara, linha a linha
  const lines = (el, vars) => SplitText.create(el, {
    type: 'lines', mask: 'lines', linesClass: 'ln', autoSplit: true,
    onSplit: s => gsap.from(s.lines, { yPercent: 118, duration: 1.15, stagger: 0.095, ease: 'expo.out', ...vars() })
  });
  lines('[data-lines-load]', () => ({ delay: 0.1 }));
  gsap.to('[data-load]', { opacity: 1, duration: 0.9, delay: 0.45, ease: 'power2.out' });
  $$('[data-lines]').forEach(el => lines(el, () => ({ scrollTrigger: { trigger: el, start: 'top 88%', once: true } })));

  // blocos
  ScrollTrigger.batch('[data-rise]', { start: 'top 90%', once: true, onEnter: b => b.forEach((el, i) => { el.style.setProperty('--d', i * 80 + 'ms'); el.classList.add('is-in'); }) });

  // painéis abrem como persianas
  gsap.from('.panel', { clipPath: 'inset(100% 0 0 0)', duration: 1.3, stagger: 0.12, ease: 'expo.out', clearProps: 'clipPath', scrollTrigger: { trigger: '.panels', start: 'top 78%', once: true } });

  // bancada: a foto abre de uma janela até a tela inteira e deriva devagar
  gsap.fromTo('.bench-pic', { clipPath: 'inset(22% 26% 22% 26%)' }, { clipPath: 'inset(0% 0% 0% 0%)', ease: 'none', scrollTrigger: { trigger: '.bench', start: 'top 85%', end: 'top 5%', scrub: true } });
  gsap.fromTo('.bench-pic img', { yPercent: -9 }, { yPercent: 0, ease: 'none', scrollTrigger: { trigger: '.bench', start: 'top bottom', end: 'bottom top', scrub: true } });

  // rodapé: o "!" recarrega
  gsap.from('.sign-bang i:first-child', { scaleY: 0.02, duration: 1.5, ease: 'expo.out', scrollTrigger: { trigger: '.sign', start: 'top 80%', once: true } });
  gsap.from('.sign-word', { yPercent: 30, opacity: 0, duration: 1.3, ease: 'expo.out', scrollTrigger: { trigger: '.sign', start: 'top 88%', once: true } });

  document.fonts.ready.then(() => ScrollTrigger.refresh());
  addEventListener('load', () => ScrollTrigger.refresh());
})();
