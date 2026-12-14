"""T3 design: tables and states. Quiet table headers (12px, 500, faint), light row lines, numbers
right-aligned with tabular figures; one empty / loading / error / no-access block used across the
pages (with Sign in and Try again actions). Run after apply_t3_panels.py."""
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
assert 'T3 PANELS' in h and 'T3 TABLES AND STATES' not in h, 'run after apply_t3_panels.py, once'
L=lambda txt: f'<div class="tb-state loading"><span class="tb-spin" aria-hidden="true"></span><span>{txt}</span></div>'
# static loading placeholders
rep('<div id="bm-body"><div style="padding:18px;color:var(--text-muted);">Loading facilities…</div></div>','<div id="bm-body">'+L('Loading facilities…')+'</div>')
rep('<div id="rt-body"><div style="padding:18px;color:var(--text-muted);">Loading refinery data…</div></div>','<div id="rt-body">'+L('Loading refinery data…')+'</div>')
rep('<div id="of-body"><div style="padding:18px;color:var(--text-muted);">Loading oil flow data…</div></div>','<div id="of-body">'+L('Loading oil flow data…')+'</div>')
# runtime states via tbState()
rep("""(currentUser ? 'Loading companies…' : 'Sign in with an approved account to see the company register.') + '</td></tr>';""",
    """(currentUser ? tbState('loading', 'Loading companies…') : tbState('locked', 'Sign in to see the company register', 'The register is open to approved accounts.')) + '</td></tr>';""")
rep("""  box.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Loading…</div>';""","""  box.innerHTML = tbState('loading', 'Loading company…');""")
rep("""box.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Sign in with an approved account to see this company.</div>';""",
    """box.innerHTML = tbState('locked', 'Sign in to see this company', 'Company pages are open to approved accounts.');""")
rep("""grid.innerHTML = '<div style="color:var(--text-dim);padding:30px;">Marketplace requires a connection.</div>';""",
    """grid.innerHTML = tbState('error', 'Couldn\\u2019t connect to the marketplace', 'Check your connection and try again.', 'retry');""")
rep("""grid.innerHTML = '<div style="color:var(--text-dim);padding:30px;">Loading listings…</div>';""","""grid.innerHTML = tbState('loading', 'Loading listings…');""")
rep('<div style="color:var(--text-dim);padding:30px;">Loading listings…</div>', L('Loading listings…'))

rep("""body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Facility data is not loaded. Sign in with an approved account to see the benchmarks.</div>';""",
    """body.innerHTML = tbState('locked', 'Sign in to see the benchmarks', 'Facility data is open to approved accounts.');""")
rep("""body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Refinery data could not be loaded (' + rtEsc(e.message) + ').</div>';""",
    """body.innerHTML = tbState('error', 'Couldn\\u2019t load refinery data', rtEsc(e.message), 'retry');""")
rep("""body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Oil flow data could not be loaded (' + ofEsc(e.message) + ').</div>';""",
    """body.innerHTML = tbState('error', 'Couldn\\u2019t load oil flow data', ofEsc(e.message), 'retry');""")
JS = r"""
<!-- T3 TABLES AND STATES (apply_t3_tables_states.py) -->
<script>
// One block for empty, loading, error and no-access states. kind: 'loading' | 'empty' | 'error' | 'locked'.
// action: 'retry' (reload the page), 'signin' (default for locked), or omitted.
function tbState(kind, title, text, action) {
  const esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  if (kind === 'loading') return '<div class="tb-state loading" role="status"><span class="tb-spin" aria-hidden="true"></span><span>' + esc(title) + '</span></div>';
  const icon = { empty: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>', error: '<path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
    locked: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>' }[kind] || '';
  const act = action === 'retry' ? '<button class="btn-small primary" onclick="location.reload()">Try again</button>'
    : (kind === 'locked' && action !== 'none') ? '<button class="btn-small primary" onclick="showLoginGate()">Sign in</button>' : '';
  return '<div class="tb-state ' + kind + '"' + (kind === 'error' ? ' role="alert"' : '') + '><span class="tb-state-icon" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">' + icon + '</svg></span>' +
    '<div class="tb-state-title">' + esc(title) + '</div>' + (text ? '<div class="tb-state-text">' + text + '</div>' : '') + act + '</div>';
}
</script>
<style>
/* States */
.tb-state { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 6px; padding: 40px 20px; color: var(--text-muted); font-size: 14px; }
.tb-state.loading { flex-direction: row; justify-content: center; gap: 10px; padding: 28px 20px; color: var(--text-faint); }
.tb-state-icon { width: 44px; height: 44px; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: var(--primary-soft); color: var(--accent); margin-bottom: 4px; }
.tb-state.error .tb-state-icon { background: var(--danger-soft); color: var(--danger); }
.tb-state-title { font-size: 15px; font-weight: 600; color: var(--text); }
.tb-state-text { font-size: 13px; color: var(--text-faint); max-width: 420px; }
.tb-state .btn-small { margin-top: 10px; padding: 8px 16px; font-size: 13px; border-radius: 12px; }
.tb-spin { width: 16px; height: 16px; border-radius: 50%; border: 2px solid var(--border); border-top-color: var(--accent); animation: tbSpin .8s linear infinite; }
@keyframes tbSpin { to { transform: rotate(360deg); } }
/* Tables: quiet header, light row lines, tabular figures */
.bench-table, .co-table, .admin-table, .ship-table { font-size: 13px; font-variant-numeric: tabular-nums; }
.bench-table th, .co-table th, .admin-table th, .ship-table th {
  background: var(--surface) !important; color: var(--text-faint) !important; font-size: 12px !important; font-weight: 500 !important;
  letter-spacing: 0 !important; text-transform: none !important; border-bottom: 1px solid var(--border-strong, #C9D6E2) !important; white-space: nowrap; }
.bench-table td, .co-table td, .admin-table td, .ship-table td { border-bottom: 1px solid var(--border) !important; color: var(--text-muted); }
.bench-table tr:hover td, .co-table tbody tr:hover td, .admin-table tr:hover td, .ship-table tr:hover td { background: #F8FAFC !important; }
.bench-table th:nth-child(1), .bench-table td:nth-child(1), .bench-table th:nth-child(6), .bench-table td:nth-child(6) { text-align: right; }
.bench-table .t-val { font-family: inherit; color: var(--text); font-weight: 600; }
.co-table td:nth-child(4) { text-align: right; }
:root { --border-strong: #C9D6E2; }
/* Companies page gets the same page padding as the other pages */
#companies-panel { padding: 24px; }
#companies-panel .co-table { background: var(--surface); }
</style>
</body>"""
rep('</body>',JS)
open(p,'w',encoding='utf-8',newline='').write(h); print('T3 tables and states applied')
