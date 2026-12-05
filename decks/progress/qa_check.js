const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await pg.emulateMedia({ media: 'print' });
  await pg.goto('file://' + require('path').resolve(__dirname,
    'output/progress-deck.html'));
  const res = await pg.evaluate(() => {
    const out = [];
    document.querySelectorAll('.slide').forEach((s, i) => {
      const sr = s.getBoundingClientRect();
      const ft = s.querySelector('.ft');
      const bd = s.querySelector('.bd');
      const limitY = ft ? ft.getBoundingClientRect().top : sr.bottom;
      const title = (s.querySelector('h2')||{}).textContent || 'cover';
      const issues = [];
      const scope = bd || s;
      scope.querySelectorAll('*').forEach(el => {
        const r = el.getBoundingClientRect();
        if (!r.width || !r.height) return;
        if (el.closest('svg') && el.tagName.toLowerCase() !== 'svg') return;
        if (r.bottom > limitY + 1 && bd) issues.push(['below-footer', el.tagName, el.className, Math.round(r.bottom - limitY), (el.textContent||'').trim().slice(0,60)]);
        if (r.right > sr.right - 20 || r.left < sr.left + 20) issues.push(['side', el.tagName, el.className, Math.round(r.right - sr.right), (el.textContent||'').trim().slice(0,60)]);
        const cs = getComputedStyle(el);
        if (el.scrollWidth > el.clientWidth + 2 && cs.overflowX !== 'visible' && el.clientWidth>0) issues.push(['clipX', el.tagName, el.className, el.scrollWidth-el.clientWidth, (el.textContent||'').trim().slice(0,60)]);
        if (el.scrollHeight > el.clientHeight + 2 && cs.overflowY !== 'visible' && el.clientHeight>0) issues.push(['clipY', el.tagName, el.className, el.scrollHeight-el.clientHeight, (el.textContent||'').trim().slice(0,60)]);
      });
      // header title vs logos overlap
      const h2 = s.querySelector('h2'), lg = s.querySelector('.logos');
      if (h2 && lg) { const a=h2.getBoundingClientRect(), c=lg.getBoundingClientRect(); if (a.right > c.left - 8 && a.top < c.bottom) issues.push(['title-logo', Math.round(a.right-c.left)]); }
      if (issues.length) out.push({ slide: i+1, title, issues: issues.slice(0,8), n: issues.length });
    });
    return out;
  });
  console.log(JSON.stringify(res, null, 1));
  await b.close();
})();
