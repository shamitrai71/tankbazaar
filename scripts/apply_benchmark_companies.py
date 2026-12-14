"""Benchmark page: exclude planned / under-construction sites, stack the company chart by evidence grade,
and say which companies are missing because their capacity is unsourced. Run from the repo root."""
import sys
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new):
    global h
    assert h.count(old)==1,('anchor',old[:60]); h=h.replace(old,new)
rep("return fc.includes('storage') && !/decommissioned|closed/i.test(t.siteStatus || '');",
    "return fc.includes('storage') && !/decommissioned|closed|under construction|planned|proposed/i.test(t.siteStatus || '');")
rep("""    const byCo = {}; sel.forEach(t => { const co = (typeof tbOwnerOf === 'function' ? tbOwnerOf(t) : t.op) || 'Not linked'; byCo[co] = (byCo[co] || 0) + (+t.cap || 0); });
    const cos = Object.entries(byCo).filter(([c]) => c && c !== '—' && c !== 'Not linked').sort((a, b) => b[1] - a[1]).slice(0, 12);
    mk('bmCompanyChart', hbar(cos.map(c => c[0].length > 34 ? c[0].slice(0, 33) + '…' : c[0]), [{ data: cos.map(c => +(c[1] / 1000).toFixed(1)), backgroundColor: '#e8c170aa', borderColor: '#e8c170', borderWidth: 1, borderRadius: 2 }], false));""",
"""    const coOf = t => (typeof tbOwnerOf === 'function' ? tbOwnerOf(t) : t.op) || 'Not linked';
    const byCo = {}, byCoG = {}; sel.forEach(t => { const co = coOf(t); byCo[co] = (byCo[co] || 0) + (+t.cap || 0); (byCoG[co] = byCoG[co] || {})[t._bmGrade] = ((byCoG[co] || {})[t._bmGrade] || 0) + (+t.cap || 0); });
    const cos = Object.entries(byCo).filter(([c]) => c && c !== '—' && c !== 'Not linked').sort((a, b) => b[1] - a[1]).slice(0, 12);
    mk('bmCompanyChart', hbar(cos.map(c => c[0].length > 34 ? c[0].slice(0, 33) + '…' : c[0]), ok.map(g => ({ label: g + ' ' + BM_GRADES[g].label, data: cos.map(c => +(((byCoG[c[0]] || {})[g] || 0) / 1000).toFixed(1)), backgroundColor: BM_GRADES[g].color + 'bb', borderColor: BM_GRADES[g].color, borderWidth: 1 })), true));
    // companies left out (or under-counted) because their capacity is not sourced at this evidence level
    const selIds = new Set(sel.map(t => t.id)), out = {};
    scope.forEach(t => { if (selIds.has(t.id)) return; const co = coOf(t); if (co === 'Not linked') return; out[co] = (out[co] || 0) + 1; });
    const outTop = Object.entries(out).filter(e => e[1] >= 3).sort((a, b) => b[1] - a[1]).slice(0, 4);
    const coNote = document.getElementById('bmCompanyNote');
    if (coNote) coNote.innerHTML = 'Counts ' + BM_EVIDENCE_SHORT[bmEvidence] + '. ' + (outTop.length ? 'Not counted for lack of ' + (bmEvidence === 'AB' ? 'sourced ' : '') + 'capacity: ' + outTop.map(e => bmEsc(e[0]) + ' (' + e[1] + ' facilities)').join(', ') + '.' : 'Every linked facility in scope is counted.');""")
rep("""<div class="chart-title">Largest companies by storage capacity (million bbl)</div><div class="chart-wrap" style="height:300px;"><canvas id="bmCompanyChart"></canvas></div></div>""",
    """<div class="chart-title">Largest companies by storage capacity (million bbl)</div><div class="chart-wrap" style="height:300px;"><canvas id="bmCompanyChart"></canvas></div><div id="bmCompanyNote" style="font-size:10.5px;color:var(--text-dim);margin-top:6px;line-height:1.45;"></div></div>""")
open(p,'w',encoding='utf-8',newline='').write(h); print('benchmark company chart updated')
