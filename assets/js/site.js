/* ==========================================================
   POI & Asociados — interacciones (JS puro, sin dependencias)
   ========================================================== */

/* ---- FORMULARIO DE CONTACTO ----
   Para que las consultas lleguen por mail a info@estudiopoi.com.ar:
   1) Entrar a https://web3forms.com, poner info@estudiopoi.com.ar y copiar la "Access Key".
   2) Pegarla acá abajo entre las comillas.
   Mientras esté vacía, el formulario abre WhatsApp con la consulta ya escrita. */
const WEB3FORMS_KEY = '';

document.documentElement.classList.add('js');

document.addEventListener('DOMContentLoaded', () => {
  const lang = document.body.dataset.lang || 'es';

  /* ---------- Nav: sombra al scrollear ---------- */
  const nav = document.getElementById('nav');
  const onScroll = () => nav && nav.classList.toggle('is-scrolled', window.scrollY > 8);
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  /* ---------- Nav: menú mobile ---------- */
  const burger = document.getElementById('navBurger');
  const menu = document.getElementById('navMenu');
  const setMenu = (open) => {
    menu.classList.toggle('is-open', open);
    burger.classList.toggle('is-open', open);
    burger.setAttribute('aria-expanded', open);
    burger.setAttribute('aria-label', open ? burger.dataset.close : burger.dataset.open);
    document.body.classList.toggle('nav-open', open);
  };
  if (burger && menu) {
    burger.addEventListener('click', () => setMenu(!menu.classList.contains('is-open')));
    document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') setMenu(false); });
    window.addEventListener('resize', () => { if (window.innerWidth > 1100) setMenu(false); });
  }

  /* ---------- Nav: desplegable de áreas ---------- */
  document.querySelectorAll('[data-dd]').forEach(dd => {
    const btn = dd.querySelector('[data-dd-btn]');
    btn.addEventListener('click', (ev) => {
      ev.stopPropagation();
      const open = !dd.classList.contains('is-open');
      dd.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', open);
    });
    document.addEventListener('click', (ev) => {
      if (!dd.contains(ev.target) && window.innerWidth > 1100) {
        dd.classList.remove('is-open'); btn.setAttribute('aria-expanded', false);
      }
    });
  });

  /* ---------- Aparición al scrollear ---------- */
  const els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach(en => { if (en.isIntersecting) { en.target.classList.add('is-visible'); io.unobserve(en.target); } });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    els.forEach(el => io.observe(el));
  } else {
    els.forEach(el => el.classList.add('is-visible'));
  }

  /* ---------- Reseñas: flechas ---------- */
  const track = document.querySelector('[data-rev-track]');
  if (track) {
    const step = () => (track.querySelector('.review')?.offsetWidth || 300) + 19;
    document.querySelectorAll('[data-rev-prev]').forEach(b => b.addEventListener('click', () => track.scrollBy({ left: -step(), behavior: 'smooth' })));
    document.querySelectorAll('[data-rev-next]').forEach(b => b.addEventListener('click', () => {
      const end = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
      track.scrollTo({ left: end ? 0 : track.scrollLeft + step(), behavior: 'smooth' });
    }));
  }

  /* ---------- "Leer más / Leer menos" ---------- */
  document.querySelectorAll('.member__more').forEach(d => {
    const s = d.querySelector('summary'); const more = s.textContent; const less = s.dataset.less;
    d.addEventListener('toggle', () => { s.textContent = d.open ? less : more; });
  });

  /* ---------- Modal WeChat ---------- */
  const modal = document.getElementById('wechatModal');
  if (modal) {
    const img = document.getElementById('wechatModalImg');
    const name = document.getElementById('wechatModalName');
    const idEl = document.getElementById('wechatModalId');
    const copy = document.getElementById('wechatModalCopy');
    let lastFocus = null;
    const close = () => { modal.hidden = true; document.body.classList.remove('nav-open'); if (lastFocus) lastFocus.focus(); };
    document.querySelectorAll('[data-wechat-qr]').forEach(b => b.addEventListener('click', () => {
      lastFocus = b;
      img.src = b.dataset.wechatQr; name.textContent = b.dataset.wechatName; idEl.textContent = b.dataset.wechatId;
      const hasId = !!b.dataset.wechatId;
      const lk = document.getElementById('wechatModalLink');
      if (lk) { lk.hidden = !b.dataset.wechatLink; lk.href = b.dataset.wechatLink || '#'; }
      copy.hidden = !hasId; modal.querySelector('.wechat-modal__hint').hidden = !hasId;
      modal.hidden = false; document.body.classList.add('nav-open');
      modal.querySelector('.wechat-modal__close').focus();
    }));
    modal.querySelectorAll('[data-wechat-close]').forEach(b => b.addEventListener('click', close));
    document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape' && !modal.hidden) close(); });
    copy.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(idEl.textContent);
        const prev = idEl.textContent; idEl.textContent = copy.dataset.copied;
        setTimeout(() => { idEl.textContent = prev; }, 1400);
      } catch (_) { /* sin portapapeles: el ID igual queda visible */ }
    });
  }

  /* ---------- Formulario de contacto ---------- */
  const form = document.getElementById('form');
  if (form) {
    const msgs = JSON.parse(form.dataset.msgs);
    const note = form.querySelector('.form__note');
    const select = form.querySelector('select[name="area"]');
    const area = new URLSearchParams(location.search).get('area');
    if (area && select.querySelector(`option[value="${CSS.escape(area)}"]`)) select.value = area;

    const setNote = (txt, cls) => { note.textContent = txt; note.className = 'form__note' + (cls ? ' ' + cls : ''); };

    form.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      if (form.botcheck.checked) return;
      let ok = true;
      form.querySelectorAll('[required]').forEach(f => {
        const bad = !f.value.trim() || (f.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value));
        f.closest('.field').classList.toggle('is-invalid', bad);
        if (bad && ok) { f.focus(); ok = false; }
      });
      if (!ok) return;

      const d = Object.fromEntries(new FormData(form));
      const areaTxt = select.value ? select.options[select.selectedIndex].text : '';
      const labels = JSON.parse(document.body.dataset.labels);
      const lines = [
        [labels[0], d.nombre], [labels[1], d.empresa], [labels[2], d.pais],
        [labels[3], d.email], [labels[4], areaTxt], [labels[5], d.mensaje]
      ].filter(([, v]) => v && v.trim()).map(([k, v]) => `${k}: ${v.trim()}`);

      if (!WEB3FORMS_KEY) {
        const wa = document.body.dataset.whatsapp;
        window.open(`https://wa.me/${wa}?text=${encodeURIComponent(lines.join('\n'))}`, '_blank', 'noopener');
        setNote(msgs.wa, 'is-ok');
        return;
      }

      const btn = form.querySelector('button[type="submit"]');
      btn.disabled = true; setNote(msgs.sending);
      try {
        const res = await fetch('https://api.web3forms.com/submit', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({
            access_key: WEB3FORMS_KEY,
            subject: `Consulta web — ${areaTxt || 'General'} — ${d.nombre}`,
            from_name: 'Web POI & Asociados',
            replyto: d.email,
            nombre: d.nombre, empresa: d.empresa, pais: d.pais, email: d.email,
            area: areaTxt, mensaje: d.mensaje, idioma: lang
          })
        });
        const json = await res.json();
        if (!json.success) throw new Error(json.message);
        form.reset(); setNote(msgs.ok, 'is-ok');
      } catch (_) {
        setNote(msgs.err, 'is-err');
      } finally {
        btn.disabled = false;
      }
    });
    form.querySelectorAll('[required]').forEach(f => f.addEventListener('input', () => f.closest('.field').classList.remove('is-invalid')));
  }
});
