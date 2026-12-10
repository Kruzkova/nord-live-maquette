# Ajustements après revue des captures
import sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
s = P.read_text(encoding='utf-8')
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'ÉCHEC ({n}) : {old[:90]!r}')
    s = s.replace(old, new)
# 1. déclassification sans aucun texte masqué : balayage lumineux sur le titre (toujours lisible)
rep('''  const txt = e.title, G = '█▓▒░#%&@$/\\\\<>*+=?';
  let i = 0; const steps = 14;
  scrT = setInterval(() => {
    i++;
    const k = Math.floor(txt.length * i / steps);
    h.textContent = txt.slice(0, k) + txt.slice(k).replace(/\\S/g, () => G[Math.floor(Math.random() * G.length)]);
    if(i >= steps){ clearInterval(scrT); h.textContent = txt; }
  }, 32);
''', '''  h.classList.remove('decl-scan'); void h.offsetWidth; h.classList.add('decl-scan');
''')
rep('''<span class="ink">SECRET DÉFENSE</span>''', '''<span class="ink">SECRET DÉFENSE</span>''', 0)
rep('''.clsband.flick{animation:flick .45s steps(6) 1}''', '''.clsband.flick{animation:flick .45s steps(6) 1}
/* balayage de déclassification : le texte reste entièrement lisible */
.decl-scan{background:linear-gradient(100deg,transparent 0 35%,rgba(0,255,178,.28) 45%,rgba(0,255,178,.05) 55%,transparent 65%) no-repeat;background-size:300% 100%;animation:declscan .7s ease-out 1 both}
@keyframes declscan{from{background-position:100% 0}to{background-position:0 0}}''')
rep('''  .ink.slam,.clsband.flick,''', '''  .ink.slam,.clsband.flick,.decl-scan,''')
# 2. routes moins envahissantes sur les fonds sombres
rep('''#map[data-base="tactique"] .tiles-ov{filter:grayscale(1) brightness(.9) sepia(1) hue-rotate(95deg) saturate(3.2)}
#map[data-base="nuit"] .tiles-ov{filter:grayscale(1) brightness(.9) sepia(1) hue-rotate(95deg) saturate(3.2)}''',
'''#map[data-base="tactique"] .tiles-ov,#map[data-base="nuit"] .tiles-ov{filter:grayscale(1) brightness(.62) sepia(1) hue-rotate(95deg) saturate(2.4);opacity:.7!important}
#map[data-base="nuit"] .tiles-ov,#map[data-base="plan"] .tiles-ov{opacity:.35!important}''')
# 3. fond tactique : relais par le Plan IGN « vision nocturne » à partir du zoom 15 (détail rue)
rep('''    ['tactique', name('TACTIQUE', 'Fond sombre Esri · teinte HUD'), L.layerGroup([darkBase, darkRef])],''',
    '''    ['tactique', name('TACTIQUE', 'Fond sombre Esri · Plan IGN nocturne dès le zoom 15'), L.layerGroup([darkBase, darkRef,
      T(GEOPF('GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2', 'image/png'), {minZoom:15, className:'tiles-nuit', zIndex:2, attribution:A_IGN})])],''')
# 4. légende masquée au zoom détaillé (laisse voir la carte)
rep('''  el.classList.toggle('zr2', z >= 9 && z < 10.5);''', '''  el.classList.toggle('zr2', z >= 9 && z < 10.5);
  $('#view-carte').classList.toggle('zoomed', z >= 11);''')
rep('''#view-carte.sel .hud-left{opacity:0}''', '''#view-carte.sel .hud-left,#view-carte.zoomed .hud-left{opacity:0}''')
P.write_text(s, encoding='utf-8'); print('OK')
