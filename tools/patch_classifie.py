# Refonte « classifié » + carte détaillée + écran d'accueil (déc. 2026)
import re, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
s = P.read_text(encoding='utf-8')
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'ÉCHEC ({n} occurrences) : {old[:90]!r}')
    s = s.replace(old, new)

NOISE = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E"
         "%3CfeTurbulence type='fractalNoise' baseFrequency='.75' numOctaves='3' seed='7'/%3E"
         "%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.6 2.15'/%3E%3C/filter%3E"
         "%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")

CSS = r"""
/* ===================== CLASSIFIÉ (refonte déc. 2026) ===================== */
:root{--lv0:#00ffb2;--lv1:#38f2c0;--lv2:#ffb547;--lv3:#ff3b5c}
.lv0{--lvc:var(--lv0)}.lv1{--lvc:var(--lv1)}.lv2{--lvc:var(--lv2)}.lv3{--lvc:var(--lv3)}
/* bandeaux de classification (en-tête / pied) */
.clsband{flex:none;display:flex;justify-content:space-between;align-items:center;gap:10px;height:18px;padding:0 12px;font-family:var(--mono);font-size:9px;letter-spacing:2px;
  color:#02100b;background:var(--lvc,var(--lv2));text-transform:uppercase;white-space:nowrap;overflow:hidden;position:relative;z-index:2;transition:background .25s,color .25s}
.clsband b{font-weight:400;overflow:hidden;text-overflow:ellipsis}
.clsband .no{flex:none;opacity:.8}
.clsband.lv0{background:rgba(0,255,178,.08);color:var(--green);box-shadow:inset 0 -1px 0 rgba(0,255,178,.45),inset 0 1px 0 rgba(0,255,178,.45)}
.clsband.flick{animation:flick .45s steps(6) 1}
@keyframes flick{0%,40%,80%{opacity:.2}20%,60%,100%{opacity:1}}
#view-carte > .clsband{position:absolute;top:0;left:0;right:0;z-index:440}
.clsfoot{margin:14px 14px 10px;padding-top:8px;border-top:1px dashed var(--line2);text-align:center;font-family:var(--mono);font-size:9.5px;letter-spacing:1.5px;color:var(--muted);line-height:1.6}
.clsfoot b{color:var(--green);font-weight:400}
/* tampon encreur */
.ink{display:inline-block;font-family:var(--mono);font-weight:700;font-size:13px;letter-spacing:3px;line-height:1.15;text-transform:uppercase;white-space:nowrap;text-align:center;
  color:var(--sc,var(--red));border:3px double currentColor;border-radius:5px;padding:3px 10px;transform:rotate(var(--rot,-8deg));opacity:.92;
  text-shadow:0 0 6px color-mix(in srgb,currentColor 45%,transparent);
  -webkit-mask-image:url("__NOISE__");mask-image:url("__NOISE__");-webkit-mask-size:160px 160px;mask-size:160px 160px;pointer-events:none}
.ink small{display:block;font-size:.55em;letter-spacing:2px;font-weight:400}
.ink.slam{animation:slam .38s cubic-bezier(.2,.9,.3,1.25) both}
@keyframes slam{0%{transform:rotate(var(--rot,-8deg)) scale(2.4);opacity:0}65%{transform:rotate(var(--rot,-8deg)) scale(.93);opacity:1}100%{transform:rotate(var(--rot,-8deg)) scale(1);opacity:.92}}
/* niveau de classification d'un signal */
.clv{display:inline-block;font-family:var(--mono);font-size:8.5px;letter-spacing:1.5px;line-height:1.5;padding:0 5px;border:1px solid var(--lvc);color:var(--lvc);background:#03070a;white-space:nowrap;text-transform:uppercase}
.clv::before{content:"◆ "}
.feed{padding-top:7px}
.drawer .list{padding-top:7px}
.card .clv{position:absolute;top:-7px;right:10px}
.card.new::after{right:auto;left:60px}
.dhero .ink{position:absolute;right:14px;top:14px;font-size:12px}
.dhero .ink.st-dec{top:52px;right:20px;--sc:var(--green);--rot:5deg;visibility:hidden}
.dhero .ink.st-dec.on{visibility:visible}
.alert-hero{padding-bottom:40px}
.alert-hero .ink{position:absolute;right:12px;bottom:9px;font-size:10px;--rot:-5deg}
.agent .ink{position:absolute;right:10px;top:8px;font-size:9px;letter-spacing:2px;--rot:7deg;--sc:var(--green);border-width:3px;padding:1px 6px}
.srcstamp{float:right;margin:2px 4px 6px 10px;font-size:10px;--sc:var(--green);--rot:6deg}
.hud-legend .lvs{margin-top:5px;padding-top:5px;border-top:1px dashed var(--line);display:flex;flex-direction:column;gap:3px;align-items:flex-start}
.hud-legend .lvs small{font-size:8.5px;color:var(--dim)}
.map-card .clv{margin-left:4px}
/* décalage des HUD carte sous le bandeau */
.hud-top{top:26px}
.hud-left{top:114px}
.nosignal{top:110px}
/* ===================== CALQUES CARTE ===================== */
#map[data-base="tactique"] .tiles-ov{filter:grayscale(1) brightness(.9) sepia(1) hue-rotate(95deg) saturate(3.2)}
#map[data-base="nuit"] .tiles-ov{filter:grayscale(1) brightness(.9) sepia(1) hue-rotate(95deg) saturate(3.2)}
.tiles-nuit{filter:invert(1) grayscale(1) brightness(.8) contrast(1.35) sepia(1) hue-rotate(105deg) saturate(2.6)}
#map[data-base="tactique"] .tiles-relief,#map[data-base="nuit"] .tiles-relief{filter:invert(1) sepia(1) hue-rotate(110deg) saturate(2);mix-blend-mode:screen}
.tiles-relief{mix-blend-mode:multiply}
#map[data-base="tactique"] .tiles-slopes,#map[data-base="nuit"] .tiles-slopes{mix-blend-mode:screen}
.leaflet-control-attribution{font-size:9px!important;line-height:1.35;white-space:normal;max-width:300px;text-align:right}
.leaflet-control-scale{margin-bottom:4px!important;margin-right:6px!important}
.leaflet-control-scale-line{background:rgba(2,10,9,.8);border-color:var(--green)!important;color:var(--green);font-family:var(--mono);font-size:9.5px;letter-spacing:1px;line-height:1.3;padding:1px 5px}
.layerpanel{position:absolute;left:12px;right:12px;bottom:96px;z-index:1200;max-height:min(70%,560px);overflow-y:auto;background:rgba(2,12,10,.96);border:1px solid var(--line2);
  font-family:var(--mono);color:var(--text);display:none;backdrop-filter:blur(8px);box-shadow:0 0 30px rgba(0,0,0,.6);scrollbar-width:none}
.layerpanel.on{display:block}
.layerpanel .lp-head{position:sticky;top:0;display:flex;justify-content:space-between;align-items:center;padding:0 0 0 12px;background:#03120e;border-bottom:1px solid var(--line2);font-size:10.5px;letter-spacing:2px;color:var(--green);z-index:1}
.layerpanel .lp-head button{width:44px;height:44px;font-size:16px;color:var(--muted)}
.layerpanel .leaflet-control-layers{background:none;border:none!important;border-radius:0;box-shadow:none;margin:0;padding:6px 10px 10px;color:var(--text);font:inherit}
.layerpanel .leaflet-control-layers-list::before{content:"▸ FOND DE CARTE";display:block;font-size:9.5px;letter-spacing:2px;color:var(--muted);margin:6px 0 4px}
.layerpanel .leaflet-control-layers-overlays::before{content:"▸ COUCHES SUPERPOSÉES";display:block;font-size:9.5px;letter-spacing:2px;color:var(--muted);margin:2px 0 4px}
.layerpanel .leaflet-control-layers-separator{border-top:1px dashed var(--line2);margin:8px 0}
.layerpanel label{display:block;margin:0 0 4px}
.layerpanel label > span{display:flex;align-items:center;gap:10px;min-height:44px;padding:4px 10px;border:1px solid var(--line);background:rgba(0,255,178,.03);cursor:pointer}
.layerpanel input{appearance:none;-webkit-appearance:none;flex:none;width:18px;height:18px;margin:0;border:1.5px solid var(--dim);background:#03100c;position:relative;top:0;cursor:pointer}
.layerpanel input[type=radio]{border-radius:50%}
.layerpanel input:checked{border-color:var(--green);box-shadow:0 0 8px rgba(0,255,178,.5)}
.layerpanel input:checked::after{content:"";position:absolute;inset:3px;background:var(--green);border-radius:inherit}
.layerpanel input:focus-visible{outline:2px solid var(--cyan);outline-offset:2px}
.layerpanel label:has(input:checked) > span{border-color:var(--line2);background:rgba(0,255,178,.08)}
.layerpanel .ln{display:block;font-size:12px;letter-spacing:1.5px;color:var(--text)}
.layerpanel .ln small{display:block;font-size:9px;letter-spacing:.5px;color:var(--muted);margin-top:1px}
.mapbtns{bottom:140px}
.mapbtns button#btnLayers{font-size:8px}
.mapbtns button#btnMe{display:none}
.mapbtns button#btnMe.on{display:grid;background:rgba(2,10,9,.82);color:var(--cyan);border-color:var(--cyan)}
/* libellés des communes, style HUD */
.leaflet-towns-pane{pointer-events:none}
.town{pointer-events:none}
.town span{position:absolute;left:5px;top:-6px;white-space:nowrap;font-family:var(--mono);font-size:9px;letter-spacing:1.2px;color:#bfeedd;text-shadow:0 0 3px #000,0 0 3px #000,0 0 6px #000;text-transform:uppercase}
.town i{position:absolute;left:-2px;top:-2px;width:4px;height:4px;border:1px solid #9fd8c4;transform:rotate(45deg)}
.town.r1 span{font-size:10.5px;color:#e6fff6;letter-spacing:2px}
.town.r3 span{font-size:8.5px;color:#9cc9b8}
#map.zr1 .town.r2,#map.zr1 .town.r3,#map.zr2 .town.r3{display:none}
#map.zr1 .town.pinned,#map.zr2 .town.pinned{display:none}
/* « VOUS ÊTES ICI » */
.me{position:relative;width:44px;height:44px;pointer-events:none}
.me .me-d{position:absolute;left:50%;top:50%;width:12px;height:12px;margin:-6px;background:#fff;border:2px solid var(--cyan);border-radius:50%;box-shadow:0 0 12px var(--cyan),0 0 0 4px rgba(0,229,255,.25)}
.me .me-r{position:absolute;inset:0;border:1.5px solid var(--cyan);border-radius:50%;animation:mepulse 1.8s ease-out infinite}
.me .me-x{position:absolute;inset:-8px}
.me .me-x::before,.me .me-x::after{content:"";position:absolute;background:var(--cyan);opacity:.8}
.me .me-x::before{left:0;right:0;top:50%;height:1px;-webkit-mask:linear-gradient(90deg,#000 0 30%,transparent 30% 70%,#000 70%);mask:linear-gradient(90deg,#000 0 30%,transparent 30% 70%,#000 70%)}
.me .me-x::after{top:0;bottom:0;left:50%;width:1px;-webkit-mask:linear-gradient(#000 0 30%,transparent 30% 70%,#000 70%);mask:linear-gradient(#000 0 30%,transparent 30% 70%,#000 70%)}
.me .me-l{position:absolute;left:50%;top:-22px;transform:translateX(-50%);white-space:nowrap;font-family:var(--mono);font-size:9.5px;letter-spacing:1.5px;color:#001318;background:var(--cyan);padding:1px 6px;box-shadow:0 0 10px rgba(0,229,255,.6)}
@keyframes mepulse{0%{transform:scale(.4);opacity:1}100%{transform:scale(1.4);opacity:0}}
/* ===================== ÉCRAN D'ACCUEIL CLASSIFIÉ ===================== */
.splash{position:absolute;inset:0;z-index:90;display:none;flex-direction:column;font-family:var(--mono);color:var(--text);
  background:radial-gradient(ellipse at 50% 32%,rgba(0,255,178,.10),transparent 60%),repeating-linear-gradient(0deg,rgba(0,255,178,.03) 0 1px,transparent 1px 28px),repeating-linear-gradient(90deg,rgba(0,255,178,.03) 0 1px,transparent 1px 28px),#010504;
  transition:opacity .45s ease}
.splash.on{display:flex}
.splash.out{opacity:0}
.splash .clsband{height:22px;font-size:10px}
.splash .clsband.top{margin-top:50px}
.sp-body{flex:1;display:flex;flex-direction:column;justify-content:center;gap:16px;padding:18px 26px;position:relative;overflow-y:auto}
.sp-emb{position:relative;width:110px;height:110px;margin:0 auto 4px;border:1.5px solid var(--green);border-radius:50%;display:grid;place-items:center;box-shadow:0 0 24px rgba(0,255,178,.3),inset 0 0 18px rgba(0,255,178,.15)}
.sp-emb::before{content:"";position:absolute;inset:-9px;border:1px dashed rgba(0,255,178,.45);border-radius:50%;animation:spin 14s linear infinite}
.sp-emb::after{content:"";position:absolute;left:-18px;right:-18px;top:50%;height:1px;background:linear-gradient(90deg,var(--green),transparent 30%,transparent 70%,var(--green))}
.sp-emb b{font-family:var(--sans);font-size:34px;letter-spacing:3px;color:var(--green);text-shadow:0 0 14px rgba(0,255,178,.7)}
.sp-stamp{position:absolute;left:50%;top:84px;margin-left:-6px;font-size:19px;letter-spacing:4px;--rot:-11deg;z-index:2}
.sp-stamp.ok{--sc:var(--green)}
.sp-meta{border:1px solid var(--line2);background:rgba(0,255,178,.03);padding:8px 12px;font-size:10.5px;letter-spacing:1px;line-height:1.75;color:var(--muted)}
.sp-meta b{color:var(--cyan);font-weight:400}
.sp-q{margin:2px 0 0;font-family:var(--sans);font-size:24px;line-height:1.2;font-weight:600;color:#ecfff7;letter-spacing:.3px}
.sp-btns{display:flex;gap:10px}
.sp-btns button{flex:1;min-height:52px;font-family:var(--mono);font-size:14px;letter-spacing:3px;border:1.5px solid var(--green);color:var(--green);background:rgba(0,255,178,.06);position:relative}
.sp-btns button.go{background:var(--green);color:#001a12;box-shadow:0 0 18px rgba(0,255,178,.45)}
.sp-btns button.no{border-color:#ff6b82;color:#ff8ea0;background:rgba(255,59,92,.06)}
.sp-btns button:focus-visible{outline:2px solid var(--cyan);outline-offset:3px}
.sp-btns button:disabled{opacity:.6}
.sp-note{font-size:11px;line-height:1.5;color:#a9d6c6;letter-spacing:.4px;text-align:center}
/* ===================== MOBILE PLEIN ÉCRAN ===================== */
@media (max-width:500px){
  body{display:block;min-height:0;background:#03070a}
  .device{width:100%;height:100vh;height:100dvh;padding:0;border-radius:0;box-shadow:none;background:none}
  .screen{width:100%;height:100%;border-radius:0;box-shadow:none}
  .fx{border-radius:0}
  .island,.statusbar,.home-ind{display:none}
  .exbanner{top:0}
  .views{top:20px}
  .splash .clsband.top{margin-top:0}
}
.drawer.full{height:min(650px,calc(100% - 124px))}
@media (prefers-reduced-motion:reduce){
  .ink.slam,.clsband.flick,.me .me-r,.sp-emb::before{animation:none!important}
  .splash{transition:none}
}
""".replace('__NOISE__', NOISE)
rep('.actions a.btn{text-decoration:none}\n</style>', '.actions a.btn{text-decoration:none}\n' + CSS + '</style>')

# ---------- HTML : bandeaux de classification ----------
rep('<section class="view active" id="view-accueil" data-name="accueil">\n',
    '<section class="view active" id="view-accueil" data-name="accueil">\n      <div class="clsband lv2"><b>CONFIDENTIEL · DIFFUSION RESTREINTE</b><span class="no">DOSSIER NPC-2026-0059</span></div>\n')
rep('<section class="view" id="view-carte" data-name="carte">\n      <div id="map"></div>',
    '<section class="view" id="view-carte" data-name="carte">\n      <div id="map" data-base="tactique"></div>\n      <div class="clsband lv3"><b>SECRET · CARTE D\'OPÉRATIONS 59-62</b><span class="no">NPC-2026-0062</span></div>')
rep('<section class="view" id="view-alertes" data-name="alertes">\n',
    '<section class="view" id="view-alertes" data-name="alertes">\n      <div class="clsband lv3"><b>SECRET · CENTRE DE VIGILANCE</b><span class="no">NPC-2026-0112</span></div>\n')
rep('<section class="view" id="view-sources" data-name="sources">\n',
    '<section class="view" id="view-sources" data-name="sources">\n      <div class="clsband lv0"><b>DÉCLASSIFIÉ · SOURCES PUBLIQUES</b><span class="no">NPC-2026-0000</span></div>\n')
rep('<section class="view" id="view-profil" data-name="profil">\n',
    '<section class="view" id="view-profil" data-name="profil">\n      <div class="clsband lv1"><b>DIFFUSION RESTREINTE · HABILITATION</b><span class="no">NPC-2026-0007</span></div>\n')
rep('<div class="stamp">HABILITÉ</div>', '<div class="ink">HABILITÉ<small>NIVEAU SECRET</small></div>')
rep('<div class="section-title" style="justify-content:center;padding-top:14px"><span>NORD LIVE v0.2 · DONNÉES OUVERTES RÉELLES</span></div>',
    '<div class="section-title" style="justify-content:center;padding-top:14px"><span>NORD LIVE v0.3 · DONNÉES OUVERTES RÉELLES</span></div>\n        <div class="clsfoot">— FIN DU DOSSIER NPC-2026-0007 —<br>CLASSIFICATION DE STYLE · TOUTES LES DONNÉES SONT <b>PUBLIQUES</b></div>')
rep('''        <div class="section-title"><span>▸ NOTIFICATIONS PAR VILLE</span></div>
        <div class="toggle-list" data-group="city"></div>
''', '''        <div class="section-title"><span>▸ NOTIFICATIONS PAR VILLE</span></div>
        <div class="toggle-list" data-group="city"></div>
        <div class="clsfoot">— FIN DU DOSSIER NPC-2026-0112 —<br>NIVEAU = GRAVITÉ DU SIGNAL · DONNÉES <b>PUBLIQUES OUVERTES</b></div>
''')
# boutons carte : calques + ma position
rep('''      <div class="mapbtns">
        <button id="btnRecenter"''', '''      <div class="mapbtns">
        <button id="btnLayers" aria-label="Choisir les calques de la carte" aria-expanded="false" aria-controls="layerpanel" title="Calques"><svg viewBox="0 0 24 24"><path d="M12 3 2 8l10 5 10-5z"/><path d="m2 13 10 5 10-5"/></svg></button>
        <button id="btnMe" aria-label="Centrer sur ma position" title="Ma position"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8"/><path d="M12 1v3M12 20v3M1 12h3M20 12h3"/></svg></button>
        <button id="btnRecenter"''')
rep('''      <div class="map-card" id="mapcard"></div>''', '''      <div class="map-card" id="mapcard"></div>
      <div class="layerpanel" id="layerpanel" role="dialog" aria-label="Calques de la carte"><div class="lp-head"><span>▤ CALQUES // ACCÈS AUX FONDS</span><button id="lpclose" aria-label="Fermer les calques">✕</button></div></div>''')

# ---------- HTML : écran d'accueil ----------
rep('''  <div class="fx" id="fx">''', '''  <div class="splash" id="splash" role="dialog" aria-modal="true" aria-labelledby="spq" aria-describedby="spnote">
    <div class="clsband lv3 top"><b>TRÈS SECRET · ACCÈS RESTREINT</b><span class="no">NPC-2026-0001</span></div>
    <div class="sp-body">
      <div style="position:relative">
        <div class="sp-emb" aria-hidden="true"><b>NL</b></div>
        <div class="ink sp-stamp" id="spstamp" aria-hidden="true">TOP SECRET</div>
      </div>
      <div class="sp-meta">DOSSIER : <b>NPC-2026-0001</b><br>OBJET : <b>VEILLE TEMPS RÉEL · NORD (59) · PAS-DE-CALAIS (62)</b><br>HABILITATION : <b>REQUISE</b></div>
      <p class="sp-q" id="spq">Voulez-vous accéder aux données détenues par l'État ? Votre position sera marquée.</p>
      <div class="sp-btns"><button class="go" id="spok">ACCÉDER</button><button class="no" id="spno">REFUSER</button></div>
      <div class="sp-note" id="spnote">Données publiques ouvertes (open data) · position affichée uniquement sur votre appareil</div>
    </div>
    <div class="clsband lv2"><b>CONFIDENTIEL · NORD LIVE</b><span class="no">COPIE 01/01</span></div>
  </div>
  <div class="fx" id="fx">''')

# ---------- JS : niveaux, dossiers, communes ----------
rep('''let EVENTS = [];''', '''let EVENTS = [];
/* classification (purement visuelle) : le niveau suit la gravité du signal */
const LV = {1:{k:'lv1', n:'DIFFUSION RESTREINTE', s:'RESTREINT'}, 2:{k:'lv2', n:'CONFIDENTIEL', s:'CONFIDENTIEL'}, 3:{k:'lv3', n:'TOP SECRET', s:'TOP SECRET'}};
const lvOf = e => LV[e.threat] || LV[1];
function dossierNo(e){ let h = 5381; for(const ch of String(e.uid || e.id)) h = ((h << 5) + h + ch.charCodeAt(0)) >>> 0; return 'NPC-2026-' + String(h % 10000).padStart(4,'0'); }
// principales communes du 59/62 (centres : geo.api.gouv.fr) — [nom, lat, lon, rang]
const TOWNS = [['Lille',50.6311,3.0468,1],['Tourcoing',50.721,3.1577,1],['Roubaix',50.6887,3.1843,1],['Dunkerque',51.0183,2.3431,1],['Calais',50.9523,1.869,1],['Villeneuve-d\\'Ascq',50.6362,3.1619,2],['Valenciennes',50.362,3.5142,1],['Arras',50.2893,2.7679,1],['Wattrelos',50.7125,3.2159,2],['Boulogne-sur-Mer',50.7303,1.6062,1],['Douai',50.3785,3.1004,1],['Marcq-en-Barœul',50.6793,3.1006,2],['Lens',50.4395,2.8191,1],['Cambrai',50.1722,3.2413,1],['Liévin',50.4231,2.7702,2],['Maubeuge',50.2834,3.9611,1],['Lambersart',50.6538,3.0248,2],['Armentières',50.6925,2.8787,2],['Hénin-Beaumont',50.4189,2.9584,2],['Béthune',50.5299,2.6438,1],['Hazebrouck',50.7254,2.5357,2],['Bruay-la-Buissière',50.4891,2.5505,2],['Halluin',50.7759,3.1257,2],['Denain',50.329,3.3922,2],['Grande-Synthe',51.0157,2.2938,2],['Carvin',50.4903,2.9516,2],['Avion',50.404,2.8243,2],['Saint-Amand-les-Eaux',50.4382,3.4447,2],['Bailleul',50.7325,2.7423,3],['Saint-Omer',50.7673,2.2648,1],['Hautmont',50.248,3.9204,3],['Caudry',50.1191,3.4175,3],['Seclin',50.5453,3.0268,3],['Outreau',50.6975,1.5911,3],['Berck',50.4147,1.5809,3],['Comines',50.7496,3.0136,3],['Fourmies',50.0064,4.0594,3],['Gravelines',51.0029,2.1385,3],['Étaples',50.5247,1.6462,3],['Lillers',50.5622,2.4824,3],['Aire-sur-la-Lys',50.6457,2.3962,3],['Condé-sur-l\\'Escaut',50.4662,3.6113,3],['Le Portel',50.7159,1.5758,3],['Orchies',50.4684,3.2398,3],['Bourbourg',50.9422,2.2034,3],['Le Cateau-Cambrésis',50.0873,3.5354,3],['Wimereux',50.7736,1.6146,3],['Marquise',50.8119,1.6892,3],['Le Quesnoy',50.2493,3.6234,3],['Desvres',50.6765,1.8323,3],['Saint-Pol-sur-Ternoise',50.3876,2.3517,3],['Ardres',50.8772,1.9827,3],['Le Touquet-Paris-Plage',50.512,1.6055,3],['Solesmes',50.173,3.5144,3],['Avesnes-sur-Helpe',50.1224,3.9269,1],['Bapaume',50.1018,2.8559,3],['Bergues',50.969,2.4342,3],['Auxi-le-Château',50.2366,2.1174,3],['Fruges',50.5143,2.1184,3],['Cassel',50.7913,2.4962,3],['Montreuil-sur-Mer',50.4654,1.777,1]];''')

# cartes du flux / tiroir : badge de niveau
rep('''    return `<button class="card ${e.id===newId?'new':''}" style="--c:${c.c}" data-id="${e.id}">
      <span class="bar"></span>''', '''    const lv = lvOf(e);
    return `<button class="card ${e.id===newId?'new':''}" style="--c:${c.c}" data-id="${e.id}">
      <span class="bar"></span><span class="clv ${lv.k}">${lv.s}</span>''')
rep('''}).join('') + `<button class="srcfoot" onclick="go('sources')">ⓘ SOURCES OFFICIELLES & LICENCES ▸</button>`;''',
    '''}).join('') + `<button class="srcfoot" onclick="go('sources')">ⓘ SOURCES OFFICIELLES & LICENCES ▸</button><div class="clsfoot">— FIN DU DOSSIER NPC-2026-0059 —<br>CLASSIFICATION DE STYLE · TOUTES LES DONNÉES SONT <b>PUBLIQUES</b></div>`;''')
rep('''    return `<button class="card" style="--c:${c.c}" data-id="${e.id}"><span class="bar"></span><span class="ico">${c.ico}</span>''',
    '''    const lv = lvOf(e);
    return `<button class="card" style="--c:${c.c}" data-id="${e.id}"><span class="bar"></span><span class="clv ${lv.k}">${lv.s}</span><span class="ico">${c.ico}</span>''')

# ---------- JS : fiche détail + déclassification ----------
rep('''  $('#detailid').textContent = 'DOSSIER #NL-' + String(1000 + e.id);
  $('#detailbody').innerHTML = `
    <div class="dhero brackets" style="--c:${c.c}">
      <div class="r"></div><div class="r2"></div><div class="beam"></div>
      <div class="reticle"></div>
      <div class="stamp" style="${e.media?'':'color:var(--green);border-color:var(--green)'}">${e.media ? 'MÉDIA' : 'OPEN DATA'}</div>
      <div class="cap">CIBLE : ${esc(e.city.toUpperCase())} (${ci.d})<br>${fmtCoord(e.lat, e.lon)}<br>HORODATAGE : ${ago(e.min).toUpperCase()} · ${hhmm(e.heure)}</div>
    </div>
    <div class="dbody">
      <span class="dcat" style="--c:${c.c}">${c.ico} ${c.label}</span>
      <h1>${esc(e.title)}</h1>
      <div class="dinfo"><span>◉ <b>${esc(e.where)}</b></span><span>◷ <b>${ago(e.min)}</b></span></div>''',
'''  const lv = lvOf(e), no = dossierNo(e);
  $('#detailid').textContent = 'DOSSIER ' + no;
  $('#detailbody').innerHTML = `
    <div class="clsband ${lv.k}" id="dband"><b>${lv.n}</b><span class="no">${no}</span></div>
    <div class="dhero brackets" style="--c:${c.c};margin-top:10px">
      <div class="r"></div><div class="r2"></div><div class="beam"></div>
      <div class="reticle"></div>
      <div class="ink st-lv" style="--sc:var(--${lv.k})">${lv.n}</div>
      <div class="ink st-dec" id="stdec">DÉCLASSIFIÉ</div>
      <div class="cap">CIBLE : ${esc(e.city.toUpperCase())} (${ci.d})<br>${fmtCoord(e.lat, e.lon)}<br>HORODATAGE : ${ago(e.min).toUpperCase()} · ${hhmm(e.heure)}<br>NATURE : ${e.media ? 'MÉDIA (TITRE SEUL)' : 'OPEN DATA'}</div>
    </div>
    <div class="dbody">
      <span class="dcat" style="--c:${c.c}">${c.ico} ${c.label}</span> <span class="clv ${lv.k}" style="vertical-align:2px">${lv.n}</span>
      <h1 id="dtitle" aria-label="${esc(e.title)}">${esc(e.title)}</h1>
      <div class="dinfo"><span>▣ <b>${no}</b></span><span>◉ <b>${esc(e.where)}</b></span><span>◷ <b>${ago(e.min)}</b></span></div>''')
rep('''        <button class="btn" id="seemapon">⌖ Carte</button>
      </div>
    </div>`;''', '''        <button class="btn" id="seemapon">⌖ Carte</button>
      </div>
      <div class="clsfoot">— FIN DU DOSSIER ${no} —<br>DÉCLASSIFIÉ · SOURCE <b>PUBLIQUE</b> : ${esc(e.src)}</div>
    </div>`;''')
rep('''  go('detail');
  $('#view-detail .scroll').scrollTop = 0;
}''', '''  go('detail');
  $('#view-detail .scroll').scrollTop = 0;
  declassify(e);
}
/* séquence de déclassification (~0,8 s) : tampon de niveau, titre qui se décrypte, tampon DÉCLASSIFIÉ.
   Le texte réel est présent dès le départ (aria-label) et s'affiche en entier à la fin ; rien n'est masqué. */
let declT = [], scrT;
function declassify(e){
  declT.forEach(clearTimeout); declT = []; clearInterval(scrT);
  const band = $('#dband'), dec = $('#stdec'), lvst = $('#detailbody .st-lv'), h = $('#dtitle');
  const done = () => { dec.classList.add('on'); band.className = 'clsband lv0'; band.querySelector('b').textContent = 'DÉCLASSIFIÉ · DONNÉE PUBLIQUE OUVERTE'; };
  if(REDUCE){ done(); return; }
  lvst.classList.add('slam');
  const txt = e.title, G = '█▓▒░#%&@$/\\\\<>*+=?';
  let i = 0; const steps = 14;
  scrT = setInterval(() => {
    i++;
    const k = Math.floor(txt.length * i / steps);
    h.textContent = txt.slice(0, k) + txt.slice(k).replace(/\\S/g, () => G[Math.floor(Math.random() * G.length)]);
    if(i >= steps){ clearInterval(scrT); h.textContent = txt; }
  }, 32);
  declT.push(setTimeout(() => { done(); dec.classList.add('slam'); band.classList.add('flick'); }, 620));
}''')

# ---------- JS : fiche carte ----------
rep('''<span>CIBLE #${String(1000+e.id)}</span></div>''', '''<span>${dossierNo(e)}</span></div>''')
rep('''NIVEAU <span class="threat ${e.threat>=3?'hi':''}">${thr}</span></div>''', '''NIVEAU <span class="threat ${e.threat>=3?'hi':''}">${thr}</span><span class="clv ${lvOf(e).k}">${lvOf(e).s}</span></div>''')

# ---------- JS : légende ----------
rep('''  $('#legend').innerHTML = Object.values(CATS).map(c => `<div class="row" style="--c:${c.c}"><i></i>${c.label.toUpperCase()}</div>`).join('');''',
    '''  $('#legend').innerHTML = Object.values(CATS).map(c => `<div class="row" style="--c:${c.c}"><i></i>${c.label.toUpperCase()}</div>`).join('') +
    `<div class="lvs"><small>NIVEAU = GRAVITÉ</small>${[1,2,3].map(i => `<span class="clv ${LV[i].k}">${LV[i].s}</span>`).join('')}</div>`;''')

# ---------- JS : carte multi-calques ----------
rep('''    map = L.map('map', {zoomControl:false, attributionControl:true, minZoom:6, maxZoom:13, zoomSnap:0.25}).fitBounds(REGION_BOUNDS, {paddingTopLeft:[10,90], paddingBottomRight:[10,170]});
    let errors = 0, loaded = 0;
    // CARTO Dark Matter renvoie désormais des tuiles « API KEY REQUIRED » : on utilise le fond sombre Esri,
    // teinté vert par CSS, et on conserve l'attribution © OpenStreetMap © CARTO demandée.
    const ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/';
    const tiles = L.tileLayer(ESRI + 'World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      maxZoom:16, className:'tiles-base',
      attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a> · fond : Esri'
    }).addTo(map);
    L.tileLayer(ESRI + 'World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', {maxZoom:16, className:'tiles-ref'}).addTo(map);
    tiles.on('tileerror', () => { errors++; if(loaded === 0 && errors >= 3) fallbackMap(); });''',
'''    map = L.map('map', {zoomControl:false, attributionControl:true, minZoom:6, maxZoom:19, zoomSnap:0.25}).fitBounds(REGION_BOUNDS, {paddingTopLeft:[10,110], paddingBottomRight:[10,170]});
    let errors = 0, loaded = 0;
    const tiles = buildLayers();
    tiles.on('tileerror', () => { errors++; if(loaded === 0 && errors >= 3) fallbackMap(); });''')
rep('''    refreshPins();
    addZones();
  }catch(err){ fallbackMap(); }
}''', '''    map.on('zoomend', townZoomClass); townZoomClass();
    refreshPins();
    addZones();
    if(USER_POS) placeMe(true);
  }catch(err){ fallbackMap(); }
}
/* Fonds et couches. Toutes les URL ont été vérifiées (tuile d'essai = image) le 10/12/2026.
   CARTO (dark_all…) renvoie « API KEY REQUIRED » et tile.openstreetmap.org refuse l'usage applicatif : non utilisés. */
const pinLayer = typeof L !== 'undefined' ? L.layerGroup() : null;
const zoneLayer = typeof L !== 'undefined' ? L.layerGroup() : null;
const townLayer = typeof L !== 'undefined' ? L.layerGroup() : null;
let layerCtl = null;
function buildLayers(){
  const ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/';
  const GEOPF = (layer, fmt) => 'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=' + layer + '&STYLE=normal&TILEMATRIXSET=PM&FORMAT=' + fmt + '&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}';
  const OSM = '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors';
  const A_CANVAS = 'Fond : <a href="https://www.esri.com/" target="_blank" rel="noopener">Esri</a>, HERE, Garmin, ' + OSM;
  const A_REF = 'Libellés et routes : Esri, HERE, Garmin, ' + OSM;
  const A_IMG = 'Imagerie : Esri, Maxar, Earthstar Geographics, GIS User Community';
  const A_HILL = 'Ombrage : Esri, USGS, NASA, NGA, CGIAR';
  const A_IGN = '&copy; <a href="https://geoservices.ign.fr/" target="_blank" rel="noopener">IGN Géoplateforme</a>';
  const T = (url, o) => L.tileLayer(url, Object.assign({maxZoom:19}, o));
  const darkBase = T(ESRI + 'Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {maxNativeZoom:16, className:'tiles-base', attribution:A_CANVAS});
  const darkRef = T(ESRI + 'Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', {maxNativeZoom:16, className:'tiles-ref', zIndex:6, attribution:A_CANVAS});
  const places = () => T(ESRI + 'Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}', {className:'tiles-ov', zIndex:6, attribution:A_REF});
  const name = (t, s) => `<span class="ln">${t}<small>${s}</small></span>`;
  const bases = [
    ['tactique', name('TACTIQUE', 'Fond sombre Esri · teinte HUD'), L.layerGroup([darkBase, darkRef])],
    ['nuit', name('VISION NOCTURNE IGN', 'Plan IGN détaillé, inversé · zoom rue'), L.layerGroup([T(GEOPF('GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2', 'image/png'), {className:'tiles-nuit', attribution:A_IGN})])],
    ['satellite', name('SATELLITE', 'Esri World Imagery + libellés'), L.layerGroup([T(ESRI + 'World_Imagery/MapServer/tile/{z}/{y}/{x}', {attribution:A_IMG}), places()])],
    ['plan', name('PLAN IGN', 'Plan IGN v2 · Géoplateforme'), L.layerGroup([T(GEOPF('GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2', 'image/png'), {attribution:A_IGN})])],
    ['ortho', name('ORTHO IGN', 'Photographies aériennes IGN'), L.layerGroup([T(GEOPF('ORTHOIMAGERY.ORTHOPHOTOS', 'image/jpeg'), {attribution:A_IGN})])],
  ];
  const overlays = [
    [name('ROUTES & RUES', 'Esri World Transportation'), T(ESRI + 'Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}', {className:'tiles-ov', zIndex:4, opacity:.9, attribution:A_REF}), true],
    [name('NOMS DE LIEUX', 'Esri Boundaries & Places'), places(), false],
    [name('RELIEF (OMBRAGE)', 'Esri World Hillshade'), T(ESRI + 'Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}', {maxNativeZoom:16, className:'tiles-relief', zIndex:2, opacity:.5, attribution:A_HILL}), false],
    [name('PENTES', 'IGN · carte des pentes'), T(GEOPF('ELEVATION.SLOPES', 'image/jpeg'), {minNativeZoom:6, maxNativeZoom:14, className:'tiles-slopes', zIndex:3, opacity:.4, attribution:A_IGN}), false],
    [name('VILLES & COMMUNES', 'Libellés HUD · 61 communes'), townLayer, true],
    [name('ZONES DE SURVEILLANCE', 'Secteurs pointillés'), zoneLayer, true],
    [name('SIGNAUX', 'Cibles des événements en direct'), pinLayer, true],
  ];
  map.createPane('towns').style.zIndex = 590;
  const bObj = {}, oObj = {}, keyOf = new Map();
  bases.forEach(([k, n, g], i) => { bObj[n] = g; keyOf.set(g, k); if(i === 0) g.addTo(map); });
  overlays.forEach(([n, l, on]) => { oObj[n] = l; if(on) l.addTo(map); });
  layerCtl = L.control.layers(bObj, oObj, {collapsed:false}).addTo(map);
  $('#layerpanel').appendChild(layerCtl.getContainer());
  L.control.scale({imperial:false, position:'bottomright', maxWidth:110}).addTo(map);
  map.on('baselayerchange', ev => {
    const k = keyOf.get(ev.layer) || 'tactique';
    map.getContainer().dataset.base = k;
    toast('▤ FOND : ' + ({tactique:'TACTIQUE', nuit:'VISION NOCTURNE IGN', satellite:'SATELLITE', plan:'PLAN IGN', ortho:'ORTHO IGN'})[k]);
  });
  buildTowns();
  return darkBase;
}
function buildTowns(){
  if(!townLayer) return;
  townLayer.clearLayers();
  const pinned = new Set(EVENTS.map(e => e.city));
  TOWNS.forEach(([n, la, lo, r]) => {
    L.marker([la, lo], {pane:'towns', interactive:false, keyboard:false, icon: L.divIcon({className:`town r${r}${pinned.has(n) ? ' pinned' : ''}`, iconSize:[0,0], html:`<i></i><span>${esc(n)}</span>`})}).addTo(townLayer);
  });
}
function townZoomClass(){
  if(!map) return;
  const z = map.getZoom(), el = map.getContainer();
  el.classList.toggle('zr1', z < 9);
  el.classList.toggle('zr2', z >= 9 && z < 10.5);
}
function openLayers(on){
  $('#layerpanel').classList.toggle('on', on);
  $('#btnLayers').classList.toggle('on', on);
  $('#btnLayers').setAttribute('aria-expanded', on);
  if(on){ setDrawer(0); $('#mapcard').classList.remove('on'); const f = $('#layerpanel input:checked'); if(f) f.focus(); }
}''')
# marqueurs et zones dans leurs couches
rep('''    Object.values(markers).forEach(m => map.removeLayer(m));
    markers = {};
    EVENTS.forEach(e => {
      const m = L.marker(jitter(e), {icon: targetIcon(e, e.id===selectedId)}).addTo(map);''',
'''    pinLayer.clearLayers();
    markers = {};
    buildTowns();
    EVENTS.forEach(e => {
      const m = L.marker(jitter(e), {icon: targetIcon(e, e.id===selectedId)}).addTo(pinLayer);''')
rep('''fillColor: active ? '#ffb547' : '#00ffb2'}).addTo(map);''', '''fillColor: active ? '#ffb547' : '#00ffb2'}).addTo(zoneLayer);''')

# ---------- JS : écran d'accueil + géolocalisation locale ----------
rep('''const REDUCE = matchMedia('(prefers-reduced-motion: reduce)').matches;''', '''const REDUCE = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ===== Écran d'accueil « accès aux données » + position locale =====
   Seul le CHOIX (accepte / refuse) est gardé, en sessionStorage. Les coordonnées restent en mémoire :
   jamais envoyées (aucun fetch, aucune statistique, aucun paramètre d'URL) ni stockées. */
let USER_POS = null, meMarker = null, meCircle = null;
const inSector = p => p.lat >= 49.6 && p.lat <= 51.5 && p.lon >= 1.1 && p.lon <= 4.8;
function placeMe(center){
  if(!USER_POS || !map) return;
  const ll = [USER_POS.lat, USER_POS.lon];
  if(!meMarker){
    meMarker = L.marker(ll, {interactive:false, keyboard:false, zIndexOffset:2000, icon: L.divIcon({className:'', iconSize:[44,44], iconAnchor:[22,22],
      html:'<div class="me" role="img" aria-label="Vous êtes ici"><div class="me-x"></div><div class="me-r"></div><div class="me-d"></div><div class="me-l">VOUS ÊTES ICI</div></div>'})}).addTo(map);
  } else meMarker.setLatLng(ll);
  if(USER_POS.acc && USER_POS.acc < 5000){
    if(!meCircle) meCircle = L.circle(ll, {radius:USER_POS.acc, interactive:false, color:'#00e5ff', weight:1, opacity:.6, dashArray:'2 4', fillOpacity:.06}).addTo(map);
    else meCircle.setLatLng(ll).setRadius(USER_POS.acc);
  }
  $('#btnMe').classList.add('on');
  if(center && inSector(USER_POS)) map.setView(ll, Math.max(map.getZoom(), 12), {animate:!REDUCE});
}
function requestPosition(){
  if(!('geolocation' in navigator) || !navigator.geolocation){ toast('◌ GÉOLOCALISATION INDISPONIBLE'); return; }
  try{
    navigator.geolocation.getCurrentPosition(pos => {
      USER_POS = {lat:pos.coords.latitude, lon:pos.coords.longitude, acc:pos.coords.accuracy || 0};
      placeMe(true);
      toast(inSector(USER_POS) ? '◉ POSITION MARQUÉE · LOCALE UNIQUEMENT' : '◌ POSITION HORS SECTEUR 59 · 62');
    }, () => { toast('◌ POSITION NON DISPONIBLE · ACCÈS STANDARD'); }, {enableHighAccuracy:false, timeout:10000, maximumAge:300000});
  }catch(err){ /* accès standard, sans marqueur */ }
}
const ACCESS = (() => { try{ return sessionStorage.getItem('nl-acces'); }catch(e){ return null; } })();
const SPLASH_PARAM = new URLSearchParams(location.search).get('splash');
const SPLASH_NEEDED = SPLASH_PARAM === '1' || (!ACCESS && SPLASH_PARAM !== '0');
(function splash(){
  const sp = $('#splash');
  if(!SPLASH_NEEDED){ if(ACCESS === 'accepte') requestPosition(); return; }
  sp.classList.add('on');
  const ok = $('#spok'), no = $('#spno'), stamp = $('#spstamp');
  if(!REDUCE) stamp.classList.add('slam');
  setTimeout(() => ok.focus(), 30);
  sp.addEventListener('keydown', ev => {  // focus gardé dans la boîte de dialogue
    if(ev.key !== 'Tab') return;
    ev.preventDefault();
    (document.activeElement === ok ? no : ok).focus();
  });
  const close = (choice) => {
    try{ sessionStorage.setItem('nl-acces', choice); }catch(e){}
    ok.disabled = no.disabled = true;
    stamp.classList.remove('slam'); void stamp.offsetWidth;
    stamp.textContent = choice === 'accepte' ? 'ACCÈS AUTORISÉ' : 'ACCÈS STANDARD';
    stamp.classList.add('ok'); if(!REDUCE) stamp.classList.add('slam');
    if(choice === 'accepte') requestPosition();
    const end = () => { sp.classList.remove('on', 'out'); const t = $('.tab.on'); if(t) t.focus({preventScroll:true}); };
    if(REDUCE) end(); else { setTimeout(() => sp.classList.add('out'), 420); setTimeout(end, 900); }
  };
  ok.addEventListener('click', () => close('accepte'));
  no.addEventListener('click', () => close('refuse'));
})();''')
# boot : pas de séquence de démarrage par-dessus l'écran d'accueil
rep('''  if((seen && !force) || REDUCE) return;''', '''  if((seen && !force) || REDUCE || SPLASH_NEEDED) return;''')
# boutons calques / ma position
rep('''function setDiscret(on){''', '''$('#btnLayers').addEventListener('click', () => openLayers(!$('#layerpanel').classList.contains('on')));
$('#lpclose').addEventListener('click', () => { openLayers(false); $('#btnLayers').focus(); });
$('#layerpanel').addEventListener('keydown', ev => { if(ev.key === 'Escape'){ openLayers(false); $('#btnLayers').focus(); } });
$('#btnMe').addEventListener('click', () => {
  if(!USER_POS || !map) return;
  map.setView([USER_POS.lat, USER_POS.lon], Math.max(map.getZoom(), 14), {animate:!REDUCE});
  toast('◉ CENTRÉ SUR VOTRE POSITION');
});
function setDiscret(on){''')

# ---------- alertes, sources ----------
rep('''      <p>${actifs.length ? 'Phénomènes : \'''', '''      <div class="ink">SECRET DÉFENSE</div>
      <p>${actifs.length ? 'Phénomènes : \'''')
rep('''  el.innerHTML = `<div class="srcintro">Synchro automatique''', '''  el.innerHTML = `<div class="srcintro"><span class="ink srcstamp">DÉCLASSIFIÉ</span>Synchro automatique''')
rep('''Aucune donnée personnelle n'est collectée. Fond de carte © OpenStreetMap contributors © CARTO · Esri.</div>`;''',
    '''Aucune donnée personnelle n'est collectée ; si vous l'autorisez, votre position n'est affichée que sur votre appareil (jamais envoyée ni enregistrée).<br>Fonds de carte : © OpenStreetMap contributors · Esri, HERE, Garmin (Dark Gray Canvas, World Transportation, Boundaries &amp; Places) · Imagerie Esri, Maxar, Earthstar Geographics · Ombrage Esri, USGS, NASA · © IGN Géoplateforme (Plan IGN v2, orthophotos, pentes) · centres des communes : geo.api.gouv.fr. Les mentions « confidentiel », « secret »… sont un habillage graphique : toutes les informations sont publiques.</div><div class="clsfoot">— FIN DU DOSSIER NPC-2026-0000 —<br>SOURCES <b>PUBLIQUES</b> · LICENCES CI-DESSUS</div>`;''')

P.write_text(s, encoding='utf-8')
print('OK', len(s))
