"""T3 design: panels. Filter sidebar 280px; the facility fact sheet opens as a 480px panel from the
right (a bottom sheet on phones) instead of a centred box; map detail cards 400px, white, 16px
corners; Esc closes the open panel and focus returns to where it was; lighter modal backdrops.
Run after apply_t3_header_buttons.py."""
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
assert 'T3 HEADER AND COMPONENTS' in h and 'T3 PANELS' not in h, 'run after apply_t3_header_buttons.py, once'
rep("  --sidebar-w: 260px;","  --sidebar-w: 280px;")
rep('<button class="modal-close-x" onclick="closeFactSheet()">×</button>','<button class="modal-close-x" onclick="closeFactSheet()" aria-label="Close">×</button>')
rep('<button class="popup-close" onclick="closePopup()">×</button>','<button class="popup-close" onclick="closePopup()" aria-label="Close">×</button>')
rep('<div class="modal-overlay hidden" id="factSheetModal">','<div class="modal-overlay hidden" id="factSheetModal" role="dialog" aria-modal="true" aria-labelledby="fs-name" onclick="if (event.target === this) closeFactSheet()">')
# focus into the fact sheet on open, back to the trigger on close
rep("  document.getElementById('factSheetModal').classList.remove('hidden');\n}",
    "  const fsm = document.getElementById('factSheetModal');\n  if (fsm.classList.contains('hidden')) window._tbFsReturn = document.activeElement;\n  fsm.classList.remove('hidden');\n  setTimeout(function () { const x = fsm.querySelector('.modal-close-x'); if (x) x.focus({ preventScroll: true }); }, 30);\n}")
rep("function hideFactSheetOnly() {\n  document.getElementById('factSheetModal').classList.add('hidden');\n}",
    "function hideFactSheetOnly() {\n  document.getElementById('factSheetModal').classList.add('hidden');\n  const r = window._tbFsReturn; window._tbFsReturn = null;\n  if (r && document.contains(r) && typeof r.focus === 'function') { try { r.focus({ preventScroll: true }); } catch (e) {} }\n}")
# Back from the fact sheet to the facility card: close the fact sheet (it used to stay open)
rep("    const t = findTerminalById(ev.state.tbTerminalId);\n    if (t) renderPopup(t);\n    return;",
    "    const t = findTerminalById(ev.state.tbTerminalId);\n    const fsOpen = document.getElementById('factSheetModal');\n    if (fsOpen && !fsOpen.classList.contains('hidden')) hideFactSheetOnly();\n    if (t) renderPopup(t);\n    return;")
# Storage capacity is held in thousand barrels: label it as storage, not as a daily rate
rep("document.getElementById('p-cap').textContent = `${(t.cap/1000).toFixed(1)}M kbd`;","document.getElementById('p-cap').textContent = `${(t.cap/1000).toFixed(1)} million bbl`;")
rep("set('fs-cap', `${(t.cap/1000).toFixed(1)}M kbd`);","set('fs-cap', `${(t.cap/1000).toFixed(1)} million bbl`);")
rep('<div class="ti-cap">${(t.cap/1000).toFixed(1)}M kbd ·','<div class="ti-cap">${(t.cap/1000).toFixed(1)} million bbl ·')
rep('Min Capacity: <span id="filter-cap-val" style="color:var(--accent);">0 kbd</span>','Min capacity: <span id="filter-cap-val" style="color:var(--accent);">0 thousand bbl</span>')
rep('<div class="range-labels"><span>0 kbd</span><span>15,000 kbd</span></div>','<div class="range-labels"><span>0</span><span>15,000 thousand bbl</span></div>')
rep("if (lbl) lbl.textContent = v.toLocaleString() + ' kbd';","if (lbl) lbl.textContent = v.toLocaleString() + ' thousand bbl';")
JS = r"""
<!-- T3 PANELS (apply_t3_panels.py) -->
<script>
// Esc closes the top-most detail panel: fact sheet first, then the map detail cards.
document.addEventListener('keydown', function (e) {
  if (e.key !== 'Escape' || e.defaultPrevented) return;
  if (document.querySelector('header > nav .nav-group.open')) return; // the menu handler closes menus
  const fs = document.getElementById('factSheetModal');
  if (fs && !fs.classList.contains('hidden')) { e.preventDefault(); closeFactSheet(); return; }
  const shown = function (id) { const el = document.getElementById(id); return el && el.style.display === 'block' && el.offsetParent !== null; };
  if (shown('terminal-popup')) { e.preventDefault(); closePopup(); return; }
  if (shown('pipe-popup') && typeof closePipePopup === 'function') { e.preventDefault(); closePipePopup(); return; }
  if (shown('rig-popup') && typeof closeRigPopup === 'function') { e.preventDefault(); closeRigPopup(); return; }
});
</script>
<style>
/* Filter chips stay flat: depth is for buttons, not for chips */
.product-tag.active { box-shadow: none !important; background-image: none !important; transform: none !important; }
/* Modal backdrops: navy tint instead of near-black, no blur */
.modal-overlay { background: rgba(23,43,77,.38); backdrop-filter: none; }
.modal-close-x { width: 36px; height: 36px; top: 12px; right: 12px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 22px; line-height: 1; }
.modal-close-x:hover, .popup-close:hover { background: var(--primary-soft); color: var(--text); }
/* Facility fact sheet: 480px panel from the right */
#factSheetModal { justify-content: flex-end; align-items: stretch; }
#factSheetModal > .login-box {
  width: 480px; max-width: 100% !important; height: 100%; max-height: 100%; overflow-y: auto; margin: 0;
  border-radius: 16px 0 0 16px; border-right: 0; padding: 28px 28px 32px;
  box-shadow: -12px 0 40px rgba(23,43,77,.18); animation: tbPanelIn .3s cubic-bezier(0.165, 0.84, 0.44, 1);
}
#factSheetModal #fs-name { font-size: 20px; font-weight: 600; padding-right: 44px; }
@keyframes tbPanelIn { from { transform: translateX(24px); opacity: 0; } to { transform: none; opacity: 1; } }
/* Map detail cards (facility, pipeline, rig) */
.terminal-popup { width: 400px !important; max-width: calc(100vw - 28px) !important; border: 1px solid var(--border); border-radius: 16px; padding: 18px 20px;
  box-shadow: 0 12px 32px rgba(23,43,77,.16); max-height: calc(100vh - 160px); overflow-y: auto; }
.popup-close { width: 32px; height: 32px; border-radius: 8px; display: flex; align-items: center; justify-content: center; }
.popup-name { font-size: 18px; font-weight: 600; padding-right: 36px; }
@media (min-width: 861px) { .terminal-popup { left: calc(var(--sidebar-w) + 16px) !important; bottom: 40px !important; } }
/* Phones: fact sheet and detail cards become bottom sheets */
@media (max-width: 860px) {
  #factSheetModal { align-items: flex-end; }
  #factSheetModal > .login-box { width: 100%; height: auto; max-height: 88vh; border-radius: 16px 16px 0 0; border-right: 1px solid var(--border); padding: 26px 18px 28px;
    animation: tbSheetUp .3s cubic-bezier(0.165, 0.84, 0.44, 1); }
  #factSheetModal > .login-box::before, .terminal-popup::before { content: ''; position: absolute; top: 8px; left: 50%; width: 40px; height: 4px; margin-left: -20px; border-radius: 2px; background: #C9D6E2; }
  .terminal-popup { left: 0 !important; right: 0 !important; bottom: 0 !important; width: 100% !important; max-width: 100% !important; border-radius: 16px 16px 0 0; max-height: 70vh; padding-top: 24px; }
}
@keyframes tbSheetUp { from { transform: translateY(32px); opacity: 0; } to { transform: none; opacity: 1; } }
</style>
</body>"""
rep('</body>',JS)
open(p,'w',encoding='utf-8',newline='').write(h); print('T3 panels applied')
