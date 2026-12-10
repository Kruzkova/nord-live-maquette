# Tests Playwright de la refonte classifiée (Chrome headless)
import asyncio, sys, json
from playwright.async_api import async_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/'
OUT = '/workspace/nord-live-deploy/screenshots/classifie/'
LILLE = {'latitude': 50.63, 'longitude': 3.06}

def hook(pg, errs, tiles):
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None)
    def resp(r):
        u = r.url
        if 'arcgisonline' in u or 'geopf' in u:
            k = 'esri' if 'arcgisonline' in u else 'ign'
            d = tiles.setdefault(k, {'ok': 0, 'ko': 0})
            d['ok' if r.status == 200 else 'ko'] += 1
            if r.status != 200: tiles.setdefault('ko_urls', []).append(str(r.status) + ' ' + u)
    pg.on('response', resp)
    pg.on('requestfailed', lambda r: tiles.setdefault('failed', []).append(r.url[:90]) if ('arcgis' in r.url or 'geopf' in r.url) else None)

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/google/chrome/chrome', args=['--no-sandbox'])
        for name, vp, mobile in [('mobile', {'width':390,'height':844}, True), ('desktop', {'width':1440,'height':900}, False)]:
            ctx = await b.new_context(viewport=vp, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile,
                                      geolocation=LILLE, permissions=['geolocation'], locale='fr-FR')
            pg = await ctx.new_page(); errs = []; tiles = {}
            hook(pg, errs, tiles)
            r = {}
            await pg.goto(BASE, wait_until='networkidle')
            await pg.wait_for_timeout(900)
            r['splash_visible'] = await pg.is_visible('#splash')
            r['focus_on_first_button'] = await pg.evaluate("document.activeElement && document.activeElement.id")
            r['splash_text'] = await pg.inner_text('#spq')
            r['note'] = await pg.inner_text('#spnote')
            r['btn_sizes'] = await pg.evaluate("['#spok','#spno'].map(s=>{const b=document.querySelector(s).getBoundingClientRect();return [Math.round(b.width),Math.round(b.height)]})")
            await pg.keyboard.press('Tab')
            r['tab_moves_to'] = await pg.evaluate("document.activeElement.id")
            await pg.keyboard.press('Tab')
            await pg.screenshot(path=f'{OUT}{name}-00-splash.png')
            await pg.keyboard.press('Enter')   # ACCÉDER au clavier
            await pg.wait_for_timeout(1300)
            r['splash_after'] = await pg.is_visible('#splash')
            r['stored_choice'] = await pg.evaluate("sessionStorage.getItem('nl-acces')")
            r['storage_dump'] = await pg.evaluate("JSON.stringify(Object.assign({}, sessionStorage)) + ' | ls keys: ' + Object.keys(localStorage).join(',')")
            await pg.screenshot(path=f'{OUT}{name}-01-accueil.png')
            await pg.evaluate("go('carte')"); await pg.wait_for_timeout(5000)
            r['me_marker'] = await pg.eval_on_selector_all('.me', 'e => e.length')
            r['zoom_after_geo'] = await pg.evaluate("map && map.getZoom()")
            r['center'] = await pg.evaluate("map && [map.getCenter().lat.toFixed(3), map.getCenter().lng.toFixed(3)]")
            await pg.screenshot(path=f'{OUT}{name}-02-carte-position.png')
            await pg.evaluate("btnRecenter.click()"); await pg.wait_for_timeout(3500)
            r['fallback'] = await pg.eval_on_selector('#mapfallback', 'e => e.classList.contains("on")')
            r['pins'] = await pg.eval_on_selector_all('.tgt', 'e => e.length')
            r['towns_visible'] = await pg.evaluate("[...document.querySelectorAll('.town')].filter(t=>getComputedStyle(t).display!=='none').length")
            await pg.screenshot(path=f'{OUT}{name}-03-carte-tactique.png')
            # panneau calques
            await pg.click('#btnLayers'); await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'{OUT}{name}-04-calques.png')
            labels = await pg.eval_on_selector_all('#layerpanel .leaflet-control-layers-base label', 'e => e.map(x=>x.innerText.split("\\n")[0])')
            r['bases'] = labels
            for i, lab in enumerate(labels):
                await pg.click(f'#layerpanel .leaflet-control-layers-base label:nth-child({i+1})')
                await pg.wait_for_timeout(200)
                await pg.click('#lpclose')
                await pg.evaluate("map.setView([50.6365, 3.0635], 15, {animate:false})")
                await pg.wait_for_timeout(3500)
                key = await pg.evaluate("document.getElementById('map').dataset.base")
                await pg.screenshot(path=f'{OUT}{name}-05-fond-{key}.png')
                if i < len(labels) - 1:
                    await pg.click('#btnLayers'); await pg.wait_for_timeout(300)
            # retour tactique + relief
            await pg.click('#btnLayers'); await pg.wait_for_timeout(300)
            await pg.click('#layerpanel .leaflet-control-layers-base label:nth-child(1)')
            await pg.click('#lpclose')
            r['attribution'] = await pg.inner_text('.leaflet-control-attribution')
            r['scale'] = await pg.inner_text('.leaflet-control-scale')
            await pg.evaluate("map.setZoom(19, {animate:false})"); await pg.wait_for_timeout(2500)
            r['zoom_max'] = await pg.evaluate("map.getZoom()")
            await pg.screenshot(path=f'{OUT}{name}-06-zoom19-tactique.png')
            await pg.evaluate("btnRecenter.click()"); await pg.wait_for_timeout(1500)
            # alerte ouverte
            await pg.evaluate("selectPin((EVENTS.find(e=>e.threat>=3)||EVENTS[0]).id)"); await pg.wait_for_timeout(2200)
            await pg.screenshot(path=f'{OUT}{name}-07-carte-alerte.png')
            await pg.evaluate("openDetail((EVENTS.find(e=>e.threat>=3)||EVENTS[0]).id)"); await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'{OUT}{name}-08-dossier-declassification.png')
            await pg.wait_for_timeout(1200)
            r['detail_band'] = await pg.inner_text('#dband')
            r['detail_title_ok'] = await pg.evaluate("document.getElementById('dtitle').textContent === (EVENTS.find(e=>e.threat>=3)||EVENTS[0]).title")
            await pg.screenshot(path=f'{OUT}{name}-09-dossier.png')
            await pg.evaluate("go('alertes')"); await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'{OUT}{name}-10-alertes.png')
            await pg.evaluate("go('sources')"); await pg.wait_for_timeout(600)
            r['sources_rows'] = await pg.eval_on_selector_all('.srcrow', 'e => e.length')
            await pg.screenshot(path=f'{OUT}{name}-11-sources.png')
            await pg.evaluate("go('profil')"); await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'{OUT}{name}-12-profil.png')
            # rechargement : pas d'écran d'accueil, position redemandée
            await pg.reload(wait_until='networkidle'); await pg.wait_for_timeout(800)
            r['splash_on_reload'] = await pg.is_visible('#splash')
            await pg.evaluate("go('carte')"); await pg.wait_for_timeout(2500)
            r['me_marker_after_reload'] = await pg.eval_on_selector_all('.me', 'e => e.length')
            r['errors'] = errs; r['tiles'] = tiles
            res[name] = r
            await ctx.close()
        # REFUSER (mobile)
        for case in ['refuser', 'permission_refusee']:
            ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='fr-FR',
                                      geolocation=LILLE, permissions=[] )
            pg = await ctx.new_page(); errs = []; tiles = {}; hook(pg, errs, tiles)
            dialogs = []; pg.on('dialog', lambda d: (dialogs.append(d.message), asyncio.ensure_future(d.dismiss())))
            await pg.goto(BASE, wait_until='networkidle'); await pg.wait_for_timeout(700)
            await pg.click('#spno' if case == 'refuser' else '#spok'); await pg.wait_for_timeout(1500)
            toast = await pg.inner_text('#toast')
            await pg.evaluate("go('carte')"); await pg.wait_for_timeout(3000)
            await pg.screenshot(path=f'{OUT}mobile-13-{case}-carte.png')
            res[case] = {'splash_after': await pg.is_visible('#splash'), 'choice': await pg.evaluate("sessionStorage.getItem('nl-acces')"),
                         'me_marker': await pg.eval_on_selector_all('.me', 'e => e.length'), 'dialogs': dialogs, 'toast': toast, 'errors': errs}
            await ctx.close()
        # réduction des animations
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, reduced_motion='reduce', locale='fr-FR')
        pg = await ctx.new_page(); errs = []; hook(pg, errs, {})
        await pg.goto(BASE, wait_until='networkidle'); await pg.wait_for_timeout(500)
        await pg.screenshot(path=f'{OUT}mobile-14-splash-reduced-motion.png')
        await pg.click('#spno'); await pg.wait_for_timeout(100)
        await pg.evaluate("openDetail(EVENTS[0].id)"); await pg.wait_for_timeout(100)
        res['reduced'] = {'splash_after': await pg.is_visible('#splash'), 'band': await pg.inner_text('#dband'), 'errors': errs}
        # sans géolocalisation dans le navigateur
        await pg.add_init_script("Object.defineProperty(navigator,'geolocation',{value:undefined})")
        await pg.evaluate("sessionStorage.clear()")
        await pg.reload(wait_until='networkidle'); await pg.wait_for_timeout(400)
        await pg.click('#spok'); await pg.wait_for_timeout(500)
        res['no_geo_api'] = {'toast': await pg.inner_text('#toast'), 'errors': errs, 'splash_after': await pg.is_visible('#splash')}
        await ctx.close()
        await b.close()
    print(json.dumps(res, ensure_ascii=False, indent=1))
asyncio.run(main())
