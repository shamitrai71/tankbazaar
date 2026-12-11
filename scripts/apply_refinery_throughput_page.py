"""Replace the hardcoded Market Share page in index.html with the Refinery Throughput page
that reads data/refinery-throughput.json. Anchored edits; stops if any anchor is missing.

Usage (from the repo root): python scripts/apply_refinery_throughput_page.py index.html
"""
import sys, re

HTML = r'''<!-- MARKET VIEW: refinery crude throughput by country (data/refinery-throughput.json) -->
    <div class="view-panel" id="market-panel">
      <div class="panel-header">
        <div class="panel-title">Refinery Throughput</div>
        <div class="panel-subtitle">Crude oil processed by refinery, from official monthly statistics. Countries appear here as their data is loaded.</div>
      </div>
      <div class="region-selector" id="rt-countries"></div>
      <div class="region-selector" id="rt-periods" style="margin-top:-10px;"></div>
      <div id="rt-body"><div style="padding:18px;color:var(--text-muted);">Loading refinery data…</div></div>
    </div>

    '''

JS = r'''// ─── REFINERY THROUGHPUT (Market view) ────────────────────────────────────────
// T3 (11 Dec 2026): replaces the hardcoded "market share" figures. Data comes from
// data/refinery-throughput.json, built by scripts/build_refinery_throughput.py from
// official refinery-wise monthly files (India: PPAC). Add a country = add its file to
// the build script; the page lists whatever countries the JSON holds.
const RT_BBL_PER_T = 7.33;
const RT_COLORS = ['#e8c170', '#4fd1c5', '#d9a441', '#6fd98f', '#e05c4f', '#7d9388', '#a78bfa', '#f59e0b', '#60a5fa', '#f472b6', '#94a3b8', '#34d399'];
const RT_MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
let rtData = null, rtCountry = null, rtPeriod = 'l12', rtShareChart = null, rtTrendChart = null;

function rtEsc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function rtMonLabel(ym) { const [y, m] = ym.split('-'); return RT_MON[+m - 1] + ' ' + y; }
function rtFy(ym, start) { const [y, m] = ym.split('-').map(Number); const fy = m >= start ? y : y - 1; return start === 1 ? String(fy) : 'FY' + fy + '-' + String(fy + 1).slice(2); }
function rtMt(kt) { return (kt / 1000).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
function rtKbd(kt, nMonths) { return Math.round(kt * 1000 * RT_BBL_PER_T / (nMonths * 365 / 12) / 1000).toLocaleString(); }

async function tbMarketInit() {
  const body = document.getElementById('rt-body');
  if (!rtData) {
    try {
      const res = await fetch('/data/refinery-throughput.json', { cache: 'no-cache' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      rtData = await res.json();
    } catch (e) {
      body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">Refinery data could not be loaded (' + rtEsc(e.message) + ').</div>';
      return;
    }
  }
  const codes = Object.keys(rtData.countries || {}).sort((a, b) => rtData.countries[a].name.localeCompare(rtData.countries[b].name));
  if (!codes.length) { body.innerHTML = '<div style="padding:18px;color:var(--text-muted);">No country data loaded yet.</div>'; return; }
  if (!rtCountry || !rtData.countries[rtCountry]) rtCountry = codes[0];
  document.getElementById('rt-countries').innerHTML = codes.map(c => '<button class="region-btn' + (c === rtCountry ? ' active' : '') + '" onclick="rtSetCountry(\'' + c + '\')">' + rtEsc(rtData.countries[c].name) + '</button>').join('');
  rtRender();
}
function rtSetCountry(c) { rtCountry = c; rtPeriod = 'l12'; tbMarketInit(); }
function rtSetPeriod(p) { rtPeriod = p; rtRender(); }

// Month indexes for a period: 'l12' = latest 12 months; otherwise a financial/calendar year label.
function rtPeriodIdx(C, p) {
  const n = C.months.length;
  if (p === 'l12') return C.months.map((_, i) => i).slice(Math.max(0, n - 12));
  return C.months.map((ym, i) => rtFy(ym, C.fyStartMonth || 1) === p ? i : -1).filter(i => i >= 0);
}
function rtSum(r, idx) { return idx.reduce((s, i) => s + (r.kt[i] || 0), 0); }

function rtRender() {
  const C = rtData.countries[rtCountry], body = document.getElementById('rt-body');
  const start = C.fyStartMonth || 1, n = C.months.length;
  const years = [...new Set(C.months.map(ym => rtFy(ym, start)))].reverse();
  document.getElementById('rt-periods').innerHTML = [['l12', 'Latest 12 months']].concat(years.map(y => [y, y + (C.months.filter(ym => rtFy(ym, start) === y).length < 12 ? ' (part)' : '')]))
    .map(([k, l]) => '<button class="region-btn' + (k === rtPeriod ? ' active' : '') + '" onclick="rtSetPeriod(\'' + k + '\')">' + rtEsc(l) + '</button>').join('');
  const idx = rtPeriodIdx(C, rtPeriod), nm = idx.length;
  const span = rtMonLabel(C.months[idx[0]]) + ' – ' + rtMonLabel(C.months[idx[nm - 1]]);
  const tot = C.refineries.reduce((s, r) => s + rtSum(r, idx), 0);
  // same-length window one year earlier, for the change figure
  const prevIdx = idx.map(i => i - 12).filter(i => i >= 0);
  const prevTot = prevIdx.length === nm ? C.refineries.reduce((s, r) => s + rtSum(r, prevIdx), 0) : null;
  const chg = prevTot ? (tot / prevTot - 1) * 100 : null;
  const lastI = n - 1, lastTot = C.refineries.reduce((s, r) => s + (r.kt[lastI] || 0), 0);
  const running = C.refineries.filter(r => (r.kt[lastI] || 0) > 0).length;
  // company shares
  const byCo = {};
  C.refineries.forEach(r => { byCo[r.company] = (byCo[r.company] || 0) + rtSum(r, idx); });
  const cos = Object.entries(byCo).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  const refs = C.refineries.map(r => ({ r, v: rtSum(r, idx) })).sort((a, b) => b.v - a.v);
  const coColor = {}; cos.forEach(([c], i) => coColor[c] = RT_COLORS[i % RT_COLORS.length]);

  const kpi = (cls, label, val, sub) => '<div class="kpi-card ' + cls + '"><div class="kpi-label">' + label + '</div><div class="kpi-value">' + val + '</div><div class="kpi-delta" style="color:var(--text-dim);">' + sub + '</div></div>';
  body.innerHTML =
    '<div class="kpi-grid">' +
      kpi('', 'Crude processed', rtMt(tot) + ' Mt', rtEsc(span)) +
      kpi('orange', 'Average rate', '≈ ' + rtKbd(tot, nm) + ' kb/d', 'thousand barrels a day, at ' + RT_BBL_PER_T + ' bbl/t') +
      kpi('green', 'Change', chg == null ? '—' : (chg >= 0 ? '+' : '') + chg.toFixed(1) + '%', chg == null ? 'no earlier period in the data' : 'vs the same months a year earlier') +
      kpi('gold', 'Latest month', rtMt(lastTot) + ' Mt', rtEsc(rtMonLabel(C.months[lastI])) + ' · ' + running + ' refineries running') +
    '</div>' +
    '<div class="charts-grid" style="margin-bottom:16px;">' +
      '<div class="chart-card"><div class="chart-title">Share of crude processed by company</div><div class="chart-wrap"><canvas id="msChart"></canvas></div></div>' +
      '<div class="chart-card"><div class="chart-title">Monthly crude processed (Mt)</div><div class="chart-wrap"><canvas id="projChart"></canvas></div></div>' +
    '</div>' +
    '<div class="market-grid">' + refs.map(({ r, v }, i) => {
      const pct = tot ? v / tot * 100 : 0, last = r.kt[lastI];
      return '<div class="market-card"><div class="operator-row"><div class="op-rank' + (i === 0 ? ' top' : '') + '">' + (i + 1) + '</div>' +
        '<div class="op-name"><a href="#/facility/' + r.tbId + '" onclick="tbOpenFacilityWhenReady(' + r.tbId + ');return false;" style="color:var(--text);">' + rtEsc(r.name) + '</a>' +
        '<div style="font-size:10px;color:var(--text-muted);font-weight:400;">' + rtEsc(r.company) + '</div></div>' +
        '<div class="op-pct" style="color:' + coColor[r.company] + '">' + pct.toFixed(1) + '%</div></div>' +
        '<div class="op-bar"><div class="op-bar-fill" style="width:' + Math.min(100, pct * 2).toFixed(1) + '%;background:' + coColor[r.company] + ';"></div></div>' +
        '<div style="font-size:10px;color:var(--text-muted);margin-top:6px;">' + (v > 0 ? rtMt(v) + ' Mt · ≈ ' + rtKbd(v, nm) + ' kb/d' : 'No crude processed in this period') +
        ' · ' + rtEsc(rtMonLabel(C.months[lastI])) + ': ' + (last == null ? 'not reported' : Math.round(last).toLocaleString() + ' kt') + '</div></div>';
    }).join('') + '</div>' +
    '<div style="font-size:10px;color:var(--text-dim);line-height:1.6;margin:-8px 0 24px;">Source: <a href="' + rtEsc(C.source.url) + '" target="_blank" rel="noopener" style="color:var(--accent2);">' + rtEsc(C.source.publisher) + ' — ' + rtEsc(C.source.title) + '</a>. Data ' + rtEsc(rtMonLabel(C.months[0])) + ' to ' + rtEsc(rtMonLabel(C.months[lastI])) + '.<br>' + (C.notes || []).map(rtEsc).join(' ') + '</div>';

  whenChartReady(function () {
    if (rtShareChart) rtShareChart.destroy();
    rtShareChart = new Chart(document.getElementById('msChart').getContext('2d'), {
      type: 'doughnut',
      data: { labels: cos.map(c => c[0]), datasets: [{ data: cos.map(c => +(c[1] / 1000).toFixed(2)), backgroundColor: cos.map(c => coColor[c[0]] + 'cc'), borderColor: cos.map(c => coColor[c[0]]), borderWidth: 1 }] },
      options: { responsive: true, maintainAspectRatio: false,
        plugins: { legend: { position: 'right', labels: { color: '#7d9388', font: { family: 'IBM Plex Mono', size: 9 }, boxWidth: 10 } },
                   tooltip: { callbacks: { label: c => c.label + ': ' + c.parsed.toLocaleString() + ' Mt (' + (c.parsed * 1000 / tot * 100).toFixed(1) + '%)' } } } }
    });
    if (rtTrendChart) rtTrendChart.destroy();
    const top = cos.slice(0, 3).map(c => c[0]);
    const series = [{ label: 'All refineries', data: C.months.map((_, i) => +(C.refineries.reduce((s, r) => s + (r.kt[i] || 0), 0) / 1000).toFixed(2)), borderColor: '#e6ede9', borderWidth: 2 }]
      .concat(top.map(co => ({ label: co, data: C.months.map((_, i) => +(C.refineries.filter(r => r.company === co).reduce((s, r) => s + (r.kt[i] || 0), 0) / 1000).toFixed(2)), borderColor: coColor[co], borderWidth: 1.5 })));
    rtTrendChart = new Chart(document.getElementById('projChart').getContext('2d'), {
      type: 'line',
      data: { labels: C.months.map(rtMonLabel), datasets: series.map(s => Object.assign({ backgroundColor: 'transparent', tension: 0.25, pointRadius: 0 }, s)) },
      options: { responsive: true, maintainAspectRatio: false, interaction: { mode: 'index', intersect: false },
        plugins: { legend: { labels: { color: '#7d9388', font: { family: 'IBM Plex Mono', size: 9 }, boxWidth: 10 } } },
        scales: { x: { ticks: { color: '#7d9388', font: { size: 9 }, maxTicksLimit: 10 }, grid: { color: '#24362c' } },
                  y: { beginAtZero: true, ticks: { color: '#7d9388', font: { size: 9 } }, grid: { color: '#24362c' } } } }
    });
  });
}

'''

def main(path):
    s = open(path, encoding='utf-8').read(); orig = s
    def swap(start, end, new, label):
        nonlocal s
        a = s.find(start); b = s.find(end, a + 1) if a >= 0 else -1
        if a < 0 or b < 0 or s.count(start) != 1: sys.exit(f'Anchor not found or not unique: {label}. Nothing written.')
        s = s[:a] + new + s[b:]
    swap('<!-- MARKET SHARE VIEW -->', '<!-- SHIP TRACKING VIEW -->', HTML, 'market panel HTML')
    swap('// ─── MARKET SHARE ──', '// ─── SHIP TRACKING ──', JS, 'market JS')
    old = "if (view === 'market' && !chartsInit.market) { whenChartReady(function(){renderMarket('global');}); chartsInit.market=true; }"
    if s.count(old) != 1: sys.exit('Anchor not found: switchView market line. Nothing written.')
    s = s.replace(old, "if (view === 'market') { tbMarketInit(); chartsInit.market=true; }")
    for o, n in (("switchView('market')\">🏭 Market Share<", "switchView('market')\">🏭 Refinery Throughput<"), ("switchView('market')\">🏭 Market<", "switchView('market')\">🏭 Refining<")):
        if s.count(o) == 1: s = s.replace(o, n)
        else: print('note: nav label not found (left as is):', o)
    for leftover in ('marketData', 'renderMarket(', 'setRegion('):
        if leftover in s: sys.exit(f'Leftover reference to {leftover} - check before saving. Nothing written.')
    open(path, 'w', encoding='utf-8').write(s)
    print('index.html updated:', len(orig), '->', len(s), 'bytes')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
