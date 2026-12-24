#!/usr/bin/env python3
"""À relancer après toute modification : python3 tests/test_boussole.py

Les calculs sont essayés sans rien installer. Les écrans le sont en plus si Playwright est présent
(pip install playwright ; playwright install chromium).
"""
import json, os, re, sqlite3, sys, tempfile
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, D + '/outil')
import controler_indicateur as ci, fabriquer_base as fb
M = fb.lire(D + '/outil/modele.json'); EX = ['val-de-lirelle', 'haute-morvine']; echecs = []
def verifier(nom, vrai):
    print(('ok     ' if vrai else 'ÉCHEC  ') + nom)
    if not vrai: echecs.append(nom)

I = {i['Code'] for i in M['Indicateurs']}; R = {r['Code']: r for r in M['Reperes']}
verifier('chaque seuil porte sur un indicateur qui existe', all(r['Indicateur'] in I for r in R.values()))
verifier('chaque besoin a au moins un point d’appui', all(any(q['Besoin'] == k and q['Appui'] in R for q in M['Reponses']) for k, r in R.items() if r['Versant'] == 'Besoin'))
verifier('chaque constat a ses deux versants', all(sorted(c['Versant'] for c in M['Constats'] if c['Ordre'] == o) == ['Appui', 'Besoin'] for o in {c['Ordre'] for c in M['Constats']}))
verifier('chaque fil croise des conditions qui existent', all(k in R for f in M['Fils'] for k in f['Conditions'].split(',')))
F = sorted({r['Famille'] for r in R.values() if r['Versant'] == 'Besoin'}); P = {frozenset((c['Famille_1'], c['Famille_2'])) for c in M['Croisements']}
verifier('chaque paire de politiques a son idée', all(frozenset((a, b)) in P for a in F for b in F if a < b))
bases = {}
for n in EX:
    T = fb.lire(f'{D}/exemples/{n}.json'); B, _ = fb.calculer(T, M); bases[n] = B
    verifier(f'{n} : aucune phrase à trous', not any('{' in c[k] or 'None' in c[k] for c in B['Constats'] for k in ('Titre', 'Constat')))
    noms = [c['Nom'] for c in T['communes']]; verifier(f'{n} : noms tous différents', len(set(noms)) == len(noms))
    for c in B['Constats']:
        if c['Versant'] == 'Besoin' and not c['Indicateur'].startswith('cumul'):
            r = next(r for r in M['Reperes'] if r['Indicateur'] == c['Indicateur'] and r['Versant'] == 'Besoin'); v = sum(fb.COMPARE[r['Compare']](x['valeurs'][r['Indicateur']], r['Seuil']) for x in T['communes'] if x['valeurs'][r['Indicateur']] is not None)
            if not re.search(rf'\b{v} communes?|Une commune', c['Constat']): verifier(f'{n} : nombre faux dans « {c["Titre"]} »', False)
    with tempfile.TemporaryDirectory() as d:
        fb.grist(B, d + '/x.grist', n); q = sqlite3.connect(d + '/x.grist')
        verifier(f'{n} : la base contient toutes les lignes', all(q.execute(f'select count(*) from "{t}"').fetchone()[0] == len(L) for t, L in B.items())); q.close()
L = lambda v: [dict(code=f'{10000 + i}', an=a, v=x) for a, l in v.items() for i, x in enumerate(l)]
g = lambda *a, **k: {n for n, _ in ci.controler(*a, **k)}
verifier('contrôle : indicateur stable accepté', g(L({'2022': range(5, 45), '2023': range(6, 46)}), 'code', 'v', 'an', taux=True) == {'ok'})
verifier('contrôle : indicateur instable écarté', 'écarter' in g(L({'2022': range(40), '2023': [(i * 17) % 40 for i in range(40)]}), 'code', 'v', 'an', taux=True))
verifier('contrôle : total faux écarté', 'écarter' in g(L({'2023': range(40)}), 'code', 'v', total=2000))
verifier('contrôle : même valeur partout écartée', 'écarter' in g(L({'2023': [7] * 30}), 'code', 'v', taux=True))
try: from playwright.sync_api import sync_playwright
except ImportError: sync_playwright = None; print('non testé : les écrans (Playwright absent)')
if sync_playwright:
    with sync_playwright() as p, tempfile.TemporaryDirectory() as d:
        nav = p.chromium.launch()
        for n in EX:
            fb.apercu(bases[n], f'{d}/{n}.html')
            for l in (1440, 390):
                err = []; x = nav.new_context(viewport={'width': l, 'height': 850}).new_page(); x.on('pageerror', lambda e: err.append(str(e))); x.on('request', lambda r: err.append('appel extérieur ' + r.url) if r.url.startswith('http') else None)
                x.goto(f'file://{d}/{n}.html'); x.wait_for_timeout(2600)
                for _ in range(len(bases[n]['Constats'])):
                    if re.search('undefined|NaN', x.inner_text('.couv')): err.append('accueil : valeur manquante')
                    x.click('#r-suiv'); x.wait_for_timeout(60)
                for v in ('appui', 'fil', 'croiser', 'carnet', 'relief'):
                    x.click(f'#nav [data-v={v}]'); x.wait_for_timeout(250)
                    if re.search('undefined|NaN', x.inner_text('#v-' + v)): err.append(v + ' : valeur manquante')
                    if x.evaluate('document.documentElement.scrollWidth') > l + 1: err.append(v + ' : déborde')
                x.click('#nav [data-v=appui]')
                for i in range(x.evaluate("document.querySelectorAll('#a-b option').length")): x.select_option('#a-b', index=i)
                x.click('#a-garde'); x.wait_for_timeout(300); x.reload()
                try: x.wait_for_function("(document.querySelector('#nav [data-v=carnet]')||{}).textContent==='Carnet (1)'", timeout=9000)
                except Exception: err.append('le carnet ne se garde pas')
                x.wait_for_timeout(700)
                x.click('#nav [data-v=relief]')
                for c in bases[n]['Communes']:
                    x.fill('#cherche', c['Nom']); x.keyboard.press('Enter')
                    if c['Nom'] not in x.inner_text('#portrait h2') or re.search('undefined|NaN', x.inner_text('#portrait')): err.append('portrait ' + c['Nom'])
                    x.keyboard.press('Escape')
                verifier(f'{n} : écrans à {l} points, {len(bases[n]["Communes"])} portraits' + (f' ({err[0]})' if err else ''), not err); x.close()
        nav.close()
print('\nTout est bon.' if not echecs else f'\n{len(echecs)} échec(s).'); sys.exit(1 if echecs else 0)
