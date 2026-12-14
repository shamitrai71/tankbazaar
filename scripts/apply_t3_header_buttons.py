"""T3 design: header to match TankWorldIndia and Tankonomics (72px top bar with the black logo mark,
name and eyebrow line, then a 44px section row), the Tankonomics button depth on solid buttons,
and the static hover glow on cards (16px radius). Run after apply_t3_step3.py."""
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
assert 'tbNavGroupToggle' in h and 'T3 HEADER AND COMPONENTS' not in h, 'run after apply_t3_step3.py, once'
rep("""    <div class="logo-icon"><img src="logo.png" alt="Tank Bazaar"></div>
    TANK <span>BAZAAR</span>""","""    <div class="logo-icon"><img src="logo.png" alt=""></div>
    <div class="logo-text"><div class="logo-name">Tank Bazaar</div><div class="logo-sub">Global tank storage intelligence</div></div>""")
rep('<button class="admin-trigger-btn" onclick="showLoginGate()" id="signInBtn">Sign In</button>','<button class="admin-trigger-btn" onclick="showLoginGate()" id="signInBtn">Sign in</button>')
CSS = r"""
<!-- T3 HEADER AND COMPONENTS (apply_t3_header_buttons.py) -->
<style>
:root { --header-h: 72px; --radius-sm: 8px; --radius: 12px; --radius-lg: 16px; --ease-out: cubic-bezier(0.165, 0.84, 0.44, 1); }
/* Header: 72px top bar + 44px section row, as in Tankonomics */
header { height: auto; flex-wrap: wrap; padding: 0 24px; column-gap: 20px; row-gap: 0; background: #FFFFFF; }
header > .logo, header > .header-right, header > .hamburger { height: var(--header-h); }
.logo { gap: 12px; color: #172B4D; }
.logo-icon { width: 48px; height: 48px; }
.logo-icon img { filter: brightness(0); }
.logo-text { display: flex; flex-direction: column; justify-content: center; line-height: 1.1; }
.logo-name { font-family: 'Inter', system-ui, sans-serif; font-size: 28px; font-weight: 600; letter-spacing: -0.01em; color: #172B4D; }
.logo-sub { font-family: 'Inter', system-ui, sans-serif; font-size: 11px; font-weight: 500; letter-spacing: .12em; text-transform: uppercase; color: #5F6B7A; margin-top: 4px; }
header > nav { order: 10; flex: 0 0 calc(100% + 48px); margin: 0 -24px; padding: 0 22px; height: 44px; border-top: 1px solid var(--border); gap: 6px; }
header > nav > .nav-btn, header > nav .nav-grp-btn { font-size: 15px; padding: 0 14px; }
header > nav .nav-menu { top: calc(100% + 1px); }
@media (max-width: 860px) {
  :root { --header-h: 60px; }
  header { padding: 0 12px; flex-wrap: nowrap; }
  .logo-sub { display: none; }
  .logo-name { font-size: 22px; }
  .logo-icon { width: 40px !important; height: 40px !important; }
}
/* Solid buttons: light top edge, darker bottom line, soft drop shadow and a faint glow in their own colour */
.region-btn.active, .product-tag.active, .price-period-btn.active, .globe-seg-btn.active, .btn-small.primary, .btn-admin.primary,
.login-submit, .claim-ev-tab.active, .amg-back-btn, .admin-trigger-btn, .popup-btn-claim, .popup-btn-owner {
  --c: #174A73;
  background-color: var(--c) !important; color: #FFFFFF !important; border-color: transparent !important;
  background-image: linear-gradient(to bottom, rgb(255 255 255 / .16), rgb(255 255 255 / 0) 55%, rgb(0 0 0 / .08));
  box-shadow: inset 0 1px 0 rgb(255 255 255 / .30), 0 1px 0 color-mix(in srgb, var(--c) 55%, black), 0 3px 5px -1px rgb(0 0 0 / .20), 0 6px 16px -4px color-mix(in srgb, var(--c) 55%, transparent);
  transition: box-shadow .2s var(--ease-out), transform .15s var(--ease-out), background-color .2s;
}
.popup-btn-claim, .claim-ev-tab.active, .popup-btn-owner { --c: #087F8C; }
.region-btn.active:hover, .product-tag.active:hover, .price-period-btn.active:hover, .globe-seg-btn.active:hover, .btn-small.primary:hover, .btn-admin.primary:hover,
.login-submit:hover, .claim-ev-tab.active:hover, .amg-back-btn:hover, .admin-trigger-btn:hover, .popup-btn-claim:hover, .popup-btn-owner:hover {
  transform: translateY(-1px);
  box-shadow: inset 0 1px 0 rgb(255 255 255 / .38), 0 1px 0 color-mix(in srgb, var(--c) 55%, black), 0 4px 7px -1px rgb(0 0 0 / .22), 0 8px 22px -4px color-mix(in srgb, var(--c) 70%, transparent);
}
.region-btn.active:active, .product-tag.active:active, .price-period-btn.active:active, .globe-seg-btn.active:active, .btn-small.primary:active, .btn-admin.primary:active,
.login-submit:active, .claim-ev-tab.active:active, .amg-back-btn:active, .admin-trigger-btn:active, .popup-btn-claim:active, .popup-btn-owner:active {
  transform: none;
  box-shadow: inset 0 2px 3px rgb(0 0 0 / .25), 0 1px 0 color-mix(in srgb, var(--c) 55%, black), 0 2px 6px -2px color-mix(in srgb, var(--c) 40%, transparent);
}
.admin-trigger-btn { font-family: 'Inter', system-ui, sans-serif; font-size: 14px; font-weight: 500; letter-spacing: 0; padding: 9px 18px; border-radius: var(--radius); }
.login-submit { border-radius: var(--radius); }
/* Cards: 16px radius, soft shadow, static hover glow (no looping effects on panels) */
.kpi-card, .chart-card, .price-card, .listing-card, .of-cov, .bench-table-wrap {
  border-radius: var(--radius-lg);
  box-shadow: 0 1px 2px rgba(23,43,77,.04), 0 2px 8px rgba(23,43,77,.04);
  transition: box-shadow .25s var(--ease-out), border-color .25s var(--ease-out);
}
.kpi-card:hover, .chart-card:hover, .price-card:hover, .listing-card:hover {
  border-color: #087F8C;
  box-shadow: 0 0 0 3px rgba(8,127,140,.18), 0 6px 20px rgba(23,74,115,.18);
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
}
</style>
</body>"""
rep('</body>',CSS)
open(p,'w',encoding='utf-8',newline='').write(h); print('T3 header, buttons and card glow applied')
