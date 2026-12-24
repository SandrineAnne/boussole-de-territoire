#!/usr/bin/env python3
"""Préparer un vrai territoire à partir des données publiques.

1. Télécharger le fichier de son département dans l'outil « Analyse des besoins sociaux » :
   https://github.com/SandrineAnne/analyse-besoins-sociaux-autonome, dossier « departements »
2. Lancer, pour tout le département :
   python3 preparer_territoire.py abs-23-creuse.html --lieu "la Creuse" --du "de la Creuse"
   ou pour une ou plusieurs intercommunalités (nom ou numéro Siren) :
   python3 preparer_territoire.py abs-23-creuse.html --interco "Grand Guéret" --lieu "le Grand Guéret" --du "du Grand Guéret"
3. Puis : python3 fabriquer_base.py la-creuse.json

Sans --interco introuvable : le script affiche la liste. Aucune bibliothèque à installer.
Toutes les données viennent du fichier téléchargé ; rien n'est envoyé nulle part.
"""
import argparse, base64, io, json, math, os, re, sys, unicodedata, zipfile
ICI = os.path.dirname(os.path.abspath(__file__))
sans = lambda s: re.sub('[^a-z0-9]+', '-', unicodedata.normalize('NFD', s.lower().replace('œ', 'oe')).encode('ascii', 'ignore').decode()).strip('-')

def lire_abs(p):
    """Le fichier ABS contient ses données compressées : on les relit telles quelles."""
    h = open(p, encoding='utf-8').read()
    if p.endswith('.json'): return json.loads(h)
    m = re.search(r'<script id="paquet"[^>]*>(.*?)</script>', h, re.S)
    if not m: sys.exit('Ce fichier n’est pas un fichier de l’outil « Analyse des besoins sociaux ».')
    z = zipfile.ZipFile(io.BytesIO(base64.b64decode(m[1]))); return json.loads(z.read('donnees.json'))

def anneaux(d):
    """Contour d'une commune : un premier point, puis des écarts, en dix-millièmes de degré."""
    R = []
    for a in d:
        x = y = 0; o = []
        for i in range(0, len(a) - 1, 2): x += a[i]; y += a[i + 1]; o.append((x / 1e4, y / 1e4))
        R.append(o)
    return R
def centre(p):
    s = cx = cy = 0
    for (a, b), (c, d) in zip(p, p[1:] + p[:1]): k = a * d - c * b; s += k; cx += (a + c) * k; cy += (b + d) * k
    return (cx / (3 * s), cy / (3 * s), abs(s) / 2) if s else (p[0][0], p[0][1], 0)

def preparer(D, M, interco=(), lieu=None, du=None, nom=None):
    noms = {k: (v.get('nom') or v.get('n')) for k, v in D['epci'].items()}
    choix = set()
    for i in interco:
        q = [k for k, v in noms.items() if i == k or sans(i) in sans(v)]
        if len(q) != 1: sys.exit(('Aucune intercommunalité' if not q else 'Plusieurs intercommunalités') + f' pour « {i} ». Au choix :\n' + '\n'.join(f'  {k}  {v}' for k, v in sorted(noms.items(), key=lambda z: z[1])))
        choix.add(q[0])
    C = D['com']; garde = [c for c in C if c in D['contours'] and (not choix or C[c]['e'] in choix)]; oubli = [C[c]['n'] for c in C if c not in D['contours'] and (not choix or C[c]['e'] in choix)]
    geo = {c: anneaux(D['contours'][c]) for c in C if c in D['contours']}; lat = sum(p[1] for c in garde for p in geo[c][0][:1]) / len(garde); kx = math.cos(math.radians(lat))
    pl = {c: [[(x * kx, -y) for x, y in a] for a in g] for c, g in geo.items()}
    X = [p[0] for c in garde for a in pl[c] for p in a]; Y = [p[1] for c in garde for a in pl[c] for p in a]; x0, y0 = min(X), min(Y); e = 1100 / max(max(X) - x0, (max(Y) - y0) * 1.1); km = 111.32 / e
    pl = {c: [[((x - x0) * e, (y - y0) * e) for x, y in a] for a in g] for c, g in pl.items()}; ce = {c: centre(max(g, key=lambda a: centre(a)[2])) for c, g in pl.items()}
    ix = {m['id']: i for i, m in enumerate(D['meta'])}; eq = {q[0]: i for i, q in enumerate(D['eqm'])}
    def valeur(c, o, dec):
        k, _, a = o.partition(':'); r = C[c]
        if k == 'abs': v = r['v'][ix[a]][0] if a in ix and r['v'][ix[a]] else None
        elif k == 'age': v = r['ag'][2] / r['ag'][3] if r.get('ag') and r['ag'][3] else None
        elif k == 'eq': v = sum(r['eq'][eq[q]] or 0 for q in a.split('+') if q in eq)
        elif k == 'dist': 
            L = [z for z in ce if C[z]['eq'][eq[a]]]; v = min(math.dist(ce[c][:2], ce[z][:2]) for z in L) * km if L else None
        else: v = None
        return None if v is None else round(v, dec) if dec else int(round(v))
    com = []
    for c in garde:
        a = C[c]['v'][ix['part_80plus']]
        com.append(dict(Code=c, Nom=C[c]['n'], Groupe=noms.get(C[c]['e'], ''), Population=int(C[c]['pg'] or 0), Aines=int(a[1] or 0) if a else 0, X=round(ce[c][0], 1), Y=round(ce[c][1], 1),
            Contour=';'.join(' '.join(f'{x:.0f} {y:.0f}' for x, y in g) for g in pl[c]), valeurs={i['Code']: valeur(c, i['Origine'], i['Decimales']) for i in M['Indicateurs']}))
    com.sort(key=lambda c: sans(c['Nom'])); n = nom or (noms[next(iter(choix))] if len(choix) == 1 else D['dep']['nom'])
    util = {}
    for i in M['Indicateurs']:
        k, _, a = i['Origine'].partition(':')
        for m in ([D['meta'][ix[a]]] if k == 'abs' and a in ix else [D['meta'][ix['part_80plus']]] if k == 'age' else [dict(source='BPE', millesime=D['mil'].get('bpe', ''))]): util[m['source']] = str(m['millesime'])
    S = [dict(Producteur=D['sources'][s][0].split(',')[0], Titre=(lambda q: q[:1].upper() + q[1:])(D['sources'][s][0].split(',', 1)[-1].strip()), Date=d, Adresse=D['sources'][s][1]) for s, d in util.items() if s in D['sources']]
    S.append(dict(Producteur='Calcul de la Boussole', Titre='Distances à vol d’oiseau entre centres de communes. Les équipements des départements voisins ne sont pas comptés : en lisière, la distance réelle peut être plus courte.', Date=str(D['date']), Adresse=''))
    return dict(Lieu=lieu or n, Lieu_du=du or 'de ' + n, Nom=n, Km_par_unite=round(km, 5), Riviere_nom='', Riviere='', fictif=False, communes=com, sources=S), oubli

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('fichier'); a.add_argument('--interco', action='append', default=[]); a.add_argument('--lieu'); a.add_argument('--du'); a.add_argument('--nom'); a.add_argument('--sortie', default='.'); o = a.parse_args()
    T, oubli = preparer(lire_abs(o.fichier), json.load(open(ICI + '/modele.json', encoding='utf-8')), o.interco, o.lieu, o.du, o.nom)
    p = os.path.join(o.sortie, sans(o.lieu or T['Nom']) + '.json'); json.dump(T, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{len(T["communes"])} communes, {sum(c["Population"] for c in T["communes"])} habitants : {p}')
    if oubli: print('Sans contour, laissées de côté :', ', '.join(oubli))
    for k in T['communes'][0]['valeurs']:
        v = sum(c['valeurs'][k] is None for c in T['communes'])
        if v > len(T['communes']) * .3: print(f'  À savoir : « {k} » manque pour {v} communes (chiffre non publié pour les petites communes).')
if __name__ == '__main__': main()
