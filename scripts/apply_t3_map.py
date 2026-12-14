"""T3 design, map step: one map-layer palette that reads on light and dark basemaps (each colour at
least 3:1 against Clean Light land and water and against the dark style), white rims on facility
markers, and Clean Light as the default basemap for the terminal, pipeline, rig and master maps
(a style a user already picked is still remembered). The globe keeps its dark space backdrop.
Run after apply_t3_tables_states.py."""
import re
p='index.html'; h=open(p,encoding='utf-8',newline='').read()
def rep(old,new,count=1):
    global h
    assert h.count(old)==count,('anchor',old[:70],h.count(old)); h=h.replace(old,new)
assert 'T3 TABLES AND STATES' in h and "tbSavedStyleKey('main', 'dark')" in h, 'run after apply_t3_tables_states.py, once'
MAP = {  # old -> T3 map-layer colour
 '2fa37c':'1F8A5B',  # storage / ports / midstream
 '5b8ac0':'3D6FA8',  # inland / downstream
 'd4922f':'A86B00',  # floating facilities
 'e2574c':'C0392B',  # refineries
 'c77dff':'954BB5',  # petrochemicals
 'f4a259':'C8571B',  # chemicals
 '7fd858':'4E7F1E',  # fertilizer plants
 'ffd166':'8F7400',  # gas processing, LNG, LPG
 '3ab7c4':'0B7A85',  # offshore production
 'e07b39':'C2571A',  # upstream
 'e0b84f':'C0392B',  # master map: process plants
 'ffd34d':'A86B00',  # master map: approximate-position ring
 'ffc145':'A86B00',  # gas pipelines, fixed platforms
 'ff4136':'CC3A2C',  # crude pipelines
 'ff8c1a':'C8571B',  # product pipelines, land rigs
 '00d9e9':'0B7A85',  # LPG/NGL pipelines, floating rigs
 'b57bff':'7B4FBF',  # other pipelines, other rigs
 'ff2fb4':'C2257A',  # pipelines proposed / under construction
 '4fa8d8':'2E78B7',  # oil fields
 'e0b87e':'A86B00',  # derived basin footprints
}
out=[]
for line in h.split('\n'):
    if "'rgba(0,0,0,0)', 0.15, 'rgba(47,163,124" in line or 'console.' in line: out.append(line); continue   # heatmap ramp, console styling
    for a,b in MAP.items():
        line=re.sub('#'+a+r'\b', '#'+b, line, flags=re.I)
        line=re.sub('0x'+a+r'\b', '0x'+b, line, flags=re.I)
    out.append(line)
h='\n'.join(out)
# capacity colour ramp used for some markers
rep("  if (cap > 4000) return '#d9a441';","  if (cap > 4000) return '#A86B00';")
rep("  return '#46594f';\n}\nfunction getTypeColor","  return '#7A8CA0';\n}\nfunction getTypeColor")
h=h.replace("  if (cap > 8000) return '#e05c4f';","  if (cap > 8000) return '#B42318';")
# white rim on facility markers so every fill reads on any basemap
rep("        'circle-stroke-color': 'rgba(255,255,255,0.3)',","        'circle-stroke-color': '#FFFFFF',")
# default basemap: Clean Light (saved user choices still win)
for m in ('main','pipe','rig','master'):
    rep(f"tbSavedStyleKey('{m}', 'dark')", f"tbSavedStyleKey('{m}', 'cleanLight')")
for m in ('main','pipe','rig'):
    rep(f'<span class="product-tag active" data-{m}style="dark"', f'<span class="product-tag" data-{m}style="dark"')
    rep(f'<span class="product-tag" data-{m}style="cleanLight"', f'<span class="product-tag active" data-{m}style="cleanLight"')
rep('<span class="product-tag" data-masterstyle="cleanLight"', '<span class="product-tag active" data-masterstyle="cleanLight"')
rep(".leaflet-container { background: #08111a !important; }",".leaflet-container { background: #f3f1ea !important; }")
open(p,'w',encoding='utf-8',newline='').write(h); print('T3 map palette and light basemap default applied')
