"""T3 design, step 1 (light theme): navy/teal accents, status colours, the shared chart palette and Inter.
Map-layer colours (facility types, heatmaps, the globe glow) are left as they are. Run after
apply_light_background.py, from the repo root. Stops without changes if already applied."""
import re
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
assert '--bg: #F5F7FA;' in h, 'run apply_light_background.py first'
# 1. fonts: Inter only
rep('<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;500;600;700&family=IBM+Plex+Mono:wght@300;400;500&family=Archivo:wght@400;600;800&display=swap" rel="stylesheet">',
    '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">')
rep("""  --font-display: 'Chakra Petch', sans-serif;
  --font-mono: 'IBM Plex Mono', monospace;
  --font-serif: 'Archivo', sans-serif;""","""  --font-display: 'Inter', system-ui, sans-serif;
  --font-mono: 'Inter', system-ui, sans-serif;
  --font-serif: 'Inter', system-ui, sans-serif;
  --font-code: ui-monospace, 'SF Mono', Consolas, monospace;""")
h=h.replace("font-family:'IBM Plex Mono',monospace;","font-family:var(--font-mono);")
h=h.replace("font: { family: 'IBM Plex Mono', size: 9 }","font: { family: 'Inter', size: 10 }")
rep('<div style="font-family:Georgia,serif;color:#172B4D;font-size:26px;letter-spacing:1.5px;">TANK <span style="color:#d9a441;">BAZAAR</span></div>',
    '<div style="font-family:Inter,sans-serif;font-weight:700;color:#172B4D;font-size:26px;letter-spacing:-0.01em;">TANK <span style="color:#174A73;">BAZAAR</span></div>')
rep('html, body { overflow-x: hidden; max-width: 100%; }','html, body { overflow-x: hidden; max-width: 100%; }\nbody { font-variant-numeric: tabular-nums; }')
# 2. accent and status tokens
rep("  --accent: #d9a441;\n  --accent2: #2fa37c;\n  --accent3: #6fd98f;","  --accent: #174A73;\n  --accent2: #087F8C;\n  --accent3: #17804A;")
rep("  --danger: #e05c4f;\n  --gold: #e8c170;","  --danger: #B42318;\n  --gold: #B45309;\n  --text-faint: #5F6B7A;\n  --primary-soft: #EAF0F6;\n  --accent-soft: #E6F2F4;\n  --ok-soft: #E3F5EB;\n  --warn-soft: #FDF1E4;\n  --danger-soft: #FDECEA;")
# dark text that sat on the gold buttons -> white on navy
h=h.replace("color: #06110d;","color: #FFFFFF;")
# 3. tints of the old accents (UI only; map paint lines skipped)
RG={'217,164,65':'23,74,115','232,193,112':'180,83,9','224,92,79':'180,35,24','111,217,143':'23,128,74','47,163,124':'8,127,140'}
out=[]
for line in h.split('\n'):
    if "'rgba(0,0,0,0)'" in line or 'createRadialGradient' in line: out.append(line); continue
    for a,b in RG.items(): line=re.sub(r'rgba\('+a.replace(',',r', *')+r',',f'rgba({b},',line)
    out.append(line)
h='\n'.join(out)
# 4. page charts: T3 chart palette (navy, teal, amber, green, light navy, slate)
rep("A: { label: 'Sourced capacity', color: '#6fd98f'","A: { label: 'Sourced capacity', color: '#17804A'")
rep("B: { label: 'Source on record', color: '#4fd1c5'","B: { label: 'Source on record', color: '#087F8C'")
rep("C: { label: 'Unsourced value', color: '#d9a441'","C: { label: 'Unsourced value', color: '#B45309'")
h=re.sub(r"D: \{ label: 'Default or missing', color: '#[0-9a-fA-F]{6}'","D: { label: 'Default or missing', color: '#7A8CA0'",h)
rep("backgroundColor: '#4fd1c5aa', borderC","backgroundColor: '#087F8Caa', borderC")
h=h.replace("borderColor: '#4fd1c5', borderWidth: 1","borderColor: '#087F8C', borderWidth: 1",1) if "backgroundColor: '#087F8Caa', borderColor: '#4fd1c5'" in h else h
rep("const RT_COLORS = ['#e8c170', '#4fd1c5', '#d9a441', '#6fd98f', '#e05c4f', '#526173', '#a78bfa', '#f59e0b', '#60a5fa', '#f472b6', '#94a3b8', '#34d399'];",
    "const RT_COLORS = ['#174A73', '#087F8C', '#B45309', '#17804A', '#4A82B0', '#7A8CA0', '#0F3350', '#5AA0D8', '#8C5A1F', '#3E8E6A', '#94A3B8', '#B42318'];")
rep("const OF_Q_COLOR = { '1': '#6fd98f', '2': '#d9a441', '3': '#526173', '4': '#e05c4f' };","const OF_Q_COLOR = { '1': '#17804A', '2': '#B45309', '3': '#526173', '4': '#B42318' };")
rep("backgroundColor: 'rgba(23,128,74,0.55)', borderColor: '#6fd98f'","backgroundColor: 'rgba(23,74,115,0.75)', borderColor: '#174A73'")
rep("backgroundColor: 'rgba(23,74,115,0.55)', borderColor: '#d9a441'","backgroundColor: 'rgba(180,83,9,0.7)', borderColor: '#B45309'")
rep("data: pick(sup), borderColor: '#4fd1c5'","data: pick(sup), borderColor: '#087F8C'")
rep("data: pick(use), borderColor: '#e8c170'","data: pick(use), borderColor: '#174A73'")
rep("draw('ofImpRank', R.imp, 'i', '#6fd98f'); draw('ofExpRank', R.exp, 'e', '#d9a441');","draw('ofImpRank', R.imp, 'i', '#174A73'); draw('ofExpRank', R.exp, 'e', '#B45309');")
rep("borderColor:'#d9a441', backgroundColor:'rgba(23,74,115,0.08)'","borderColor:'#174A73', backgroundColor:'rgba(23,74,115,0.08)'")
rep("borderColor:'#d9a441', backgroundColor:'rgba(23,74,115,0.06)'","borderColor:'#174A73', backgroundColor:'rgba(23,74,115,0.06)'")
rep("backgroundColor:['#e8c170cc','#2fa37ccc','#d9a441cc','#7d9388cc']","backgroundColor:['#174A73cc','#087F8Ccc','#B45309cc','#7A8CA0cc']")
rep("concat(['#6fd98fbb', '#e05c4fbb', '#5c6b63bb'])","concat(['#087F8Cbb', '#174A73bb', '#7A8CA0bb'])")
rep("borderColor:['#e8c170','#2fa37c','#d9a441','#526173']","borderColor:['#174A73','#087F8C','#B45309','#7A8CA0']")
# 5. text in popups that used the map green
rep(".tb-sta-popup a{color:#2fa37c;}",".tb-sta-popup a{color:#087F8C;}")
rep('<div style="font-size:11px;color:#2fa37c;margin-bottom:6px;">Basin','<div style="font-size:11px;color:#087F8C;margin-bottom:6px;">Basin')
rep("color: var(--accent3, #6fd98f)","color: var(--accent3, #17804A)")
rep("color: var(--danger, #e05c4f)","color: var(--danger, #B42318)")
rep("color: var(--accent2, #2fa37c) !important","color: var(--accent2, #087F8C) !important")
# 6. Chart.js defaults once the library is in
rep("function() { window.chartReady = (typeof Chart !== 'undefined'); },",
    "function() { window.chartReady = (typeof Chart !== 'undefined'); if (window.chartReady) { Chart.defaults.font.family = \"Inter, system-ui, sans-serif\"; Chart.defaults.color = '#526173'; Chart.defaults.borderColor = '#DFE5EC'; } },")
open(p,'w',encoding='utf-8',newline='').write(h); print('T3 step 1 applied')
