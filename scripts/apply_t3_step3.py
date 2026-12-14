"""T3 design, step 3: grouped navigation. Header shows five items: Maps, Assets and Market open small
menus; Listings and Companies are direct. The phone drawer lists the same groups with headings.
Routes and switchView() names are unchanged. Run after apply_t3_step2.py."""
import re
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
assert 'header > nav .nav-btn.active' in h, 'run apply_t3_step2.py first'
GROUPS=[('Maps',[('globe','Globe'),('map','Map'),('master','Master map')]),
        ('Assets',[('pipelines','Pipelines'),('rigs','Rigs'),('tracking','Ship tracking')]),
        ('Market',[('market','Refining'),('flow','Oil flows'),('prices','Prices'),('benchmark','Benchmark')]),
        (None,[('listings','Listings')]),(None,[('companies','Companies')])]
CHEV='<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
def btn(v,l,act=False): return f'<button class="nav-btn{" active" if act else ""}" data-view="{v}" onclick="switchView(\'{v}\')">{l}</button>'
top=['  <nav aria-label="Sections">']
for g,items in GROUPS:
    if g:
        top.append(f'    <div class="nav-group" data-group="{g.lower()}"><button class="nav-grp-btn" aria-haspopup="true" aria-expanded="false" onclick="tbNavGroupToggle(this,event)">{g} {CHEV}</button>')
        top.append('      <div class="nav-menu" role="menu">'+''.join(btn(v,l,v=='globe') for v,l in items)+'</div></div>')
    else: top.append('    '+btn(*items[0]))
top.append('  </nav>')
drw=['    <div class="drawer-nav">']
for g,items in GROUPS:
    if g: drw.append(f'      <div class="drawer-group">{g}</div>')
    elif items[0][0]=='listings': drw.append('      <div class="drawer-sep"></div>')
    drw += ['      '+btn(v,l,v=='globe') for v,l in items]
drw.append('    </div>')
old_top=re.search(r'  <nav>\n(    <button class="nav-btn[^\n]*\n){12}  </nav>',h); assert old_top
h=h[:old_top.start()]+'\n'.join(top)+h[old_top.end():]
old_drw=re.search(r'    <div class="drawer-nav">\n(      <button class="nav-btn[^\n]*\n){12}    </div>',h); assert old_drw
h=h[:old_drw.start()]+'\n'.join(drw)+h[old_drw.end():]
rep("""  document.querySelectorAll('header > nav .nav-btn').forEach((b,i)=>b.classList.toggle('active', i===idx));
  document.querySelectorAll('.drawer-nav .nav-btn').forEach((b,i)=>b.classList.toggle('active', i===idx));""",
"""  document.querySelectorAll('header > nav .nav-btn, .drawer-nav .nav-btn').forEach(b=>b.classList.toggle('active', b.dataset.view===view));
  document.querySelectorAll('header > nav .nav-group').forEach(g=>{ g.classList.toggle('has-active', !!g.querySelector('.nav-btn.active')); tbNavGroupClose(g); });""")
rep("// ─── MOBILE DRAWER ───────────────────────────────────────────────","""// ─── GROUPED HEADER NAVIGATION ───────────────────────────────────
function tbNavGroupClose(g) { g.classList.remove('open'); const b = g.querySelector('.nav-grp-btn'); if (b) b.setAttribute('aria-expanded', 'false'); }
function tbNavGroupToggle(btn, evt) {
  if (evt) evt.stopPropagation();
  const g = btn.parentElement, open = !g.classList.contains('open');
  document.querySelectorAll('header > nav .nav-group').forEach(tbNavGroupClose);
  if (open) { g.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); const first = g.querySelector('.nav-menu .nav-btn'); if (first && evt && evt.detail === 0) first.focus(); }
}
document.addEventListener('click', function (e) { if (!e.target.closest || !e.target.closest('header > nav .nav-group')) document.querySelectorAll('header > nav .nav-group.open').forEach(tbNavGroupClose); });
document.addEventListener('keydown', function (e) { if (e.key === 'Escape') document.querySelectorAll('header > nav .nav-group.open').forEach(function (g) { tbNavGroupClose(g); const b = g.querySelector('.nav-grp-btn'); if (b) b.focus(); }); });

// ─── MOBILE DRAWER ───────────────────────────────────────────────""")
rep("""@media (max-width: 1560px) { .header-right .stat-pill { display: none; } }
@media (max-width: 1360px) { header > nav .nav-btn { font-size: 13px; padding: 8px 6px; } .live-badge { display: none !important; } }""",
"""header > nav { align-items: stretch; height: 100%; gap: 2px; }
header > nav > .nav-btn, .nav-grp-btn { height: 100%; }
.nav-group { position: relative; display: flex; }
.nav-grp-btn { display: inline-flex; align-items: center; gap: 4px; background: none; border: 0; color: var(--text-muted); font-family: var(--font-display);
  font-size: 14px; font-weight: 500; padding: 0 10px; cursor: pointer; white-space: nowrap; box-shadow: inset 0 -2px 0 transparent;
  transition: color .2s cubic-bezier(0.165, 0.84, 0.44, 1), box-shadow .2s cubic-bezier(0.165, 0.84, 0.44, 1); }
.nav-grp-btn svg { transition: transform .2s cubic-bezier(0.165, 0.84, 0.44, 1); }
.nav-grp-btn:hover, .nav-group.open .nav-grp-btn { color: var(--text); }
.nav-group.open .nav-grp-btn svg { transform: rotate(180deg); }
.nav-group.has-active .nav-grp-btn { color: var(--accent); font-weight: 600; box-shadow: inset 0 -2px 0 var(--accent); }
header > nav > .nav-btn { padding: 0 10px; }
.nav-menu { display: none; position: absolute; top: 100%; left: 0; min-width: 200px; padding: 6px; background: var(--surface); border: 1px solid var(--border);
  border-radius: 12px; box-shadow: 0 12px 32px rgba(23,43,77,.14); z-index: 1100; }
.nav-menu::before { content: ''; position: absolute; left: 0; right: 0; top: -8px; height: 8px; } /* hover bridge */
.nav-group.open .nav-menu { display: block; }
@media (hover: hover) and (pointer: fine) { .nav-group:hover .nav-menu { display: block; } }
header > nav .nav-menu .nav-btn { display: block; width: 100%; text-align: left; padding: 9px 12px; border-radius: 8px; box-shadow: none; }
header > nav .nav-menu .nav-btn.active { background: var(--primary-soft); color: var(--accent); font-weight: 600; box-shadow: none; }
.drawer-group { font-size: 12px; font-weight: 500; color: var(--text-faint); padding: 12px 12px 4px; }
.drawer-group:first-child { padding-top: 2px; }
.drawer-sep { height: 1px; background: var(--border); margin: 8px 12px; }
@media (max-width: 1100px) { .header-right .stat-pill { display: none; } .live-badge { display: none !important; } }""")
rep('<div class="live-badge"><div class="live-dot"></div>LIVE AIS</div>','<div class="live-badge"><div class="live-dot"></div>Live AIS</div>')
open(p,'w',encoding='utf-8',newline='').write(h); print('T3 step 3 applied')
