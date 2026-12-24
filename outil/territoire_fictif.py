#!/usr/bin/env python3
"""Inventer un territoire : communes, limites, rivière et chiffres. Rien n'y est réel.

  python3 territoire_fictif.py interco        -> exemples/val-de-lirelle.json
  python3 territoire_fictif.py departement    -> exemples/haute-morvine.json

Il faut numpy, scipy et shapely (pip install numpy scipy shapely). Sert seulement à refaire les exemples :
pour un vrai territoire, voir preparer_territoire.py, qui n'a besoin d'aucune bibliothèque.
Aucun de ces noms n'est celui d'une commune française (vérifié le 24 décembre 2026).
"""
import json, math, os, random, sys
import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union
ICI = os.path.dirname(os.path.abspath(__file__))
NOMS = """Clairefontenelle Nousezon Noubois Boisguevau Plavebois Saint-Valric Ponville Farbavert Saint-Tugal Verlaville Grandfourche Pruand Moncevert Chasibois Coursenay Rivliers
Rivnanay Boisgny Aubrelle Belnonay Genestrel Prucouville Tilloyes Saint-Vernou Vouvau Sorenne Mongny Belosse Noircombe Monoire Linilles Montezon Sorravau Courlemont
Sennonay Linanges Taligny Relivert Garmonelle Ponlamont Frênoy Vercegny Mimont Saint-Réginal Montjardet Saint-Ludric Talnay Mignecourt Vauvagny Perrelongue Boissavert
Champnay Croisart Boisjoly Sorray Fleugny Charmoisel Larnay Bruyelle Vieuxpertuis Boisrogny Lentigneul Champelle Malaunoy Marcevault Vouville Houssigny Saint-Marcien
Rochefauve Garliray Valjoyeux Orvaillan Soroire Garoux Bétulay Marrecourt Saint-Gildard Belmianges Saint-Sévrin Vauclairbois Joulogny Combelongue Fleucouvert Clairsimont
Prégaillard Aubrizon Croicheville Belorme Morvincourt Vouray Valivau Jouchegny Boiscourt Rivigny Clairville Luilles Ouroire Moroux Redenay Haubanay Mornaville
Champrailles Saint-Théobin Melmont Hautelande Marenne Saint-Orvain Tournevigne Vanacourt Corcouray Garleilles Brigneray Saint-Lubias Vidigny Melville Ponosse Thilomont
Chênevert Saint-Privel Meldicourt Vamont Sornavau Thibrenay Fontbrune Monnoray Picourt Tréchemont Haubreilles Talnagny Genilles Farveigny Linnevau Verchemin Rivoux Saulzy
Haudicourt Roncevalle Fontigny Ouranges Hautegarenne Grivert Saint-Norvert Erfoville Saint-Bérin Thinaray Sauvelande Épinouse Trétivau Vernenay Rivbois Viosse Viville
Pierrefolle Érablay Farsart Sorbière Moulinfort Saint-Aubrin Farenne Rivdevert Briosse Grilevert Saint-Ulmer Courigny Saint-Hervin Saint-Flavin Ourchemont Bellerivault
Coudrelle Mézangy Saint-Gonvert Corgny Aulnoire Belrimont Saint-Ouvran Mareuillette Fougerette Saint-Cyrien Plagnebois Fontville Chantemelle Vernemont Pruteigny Burville
Courtevigne Prulavau Vertelaude Lormeau Verlivert Montrivel Ervazon Erguenay Brulevent Longpertuis Erchebois""".split()
SORTES = {
 'interco': dict(fichier='val-de-lirelle', nom='Val de Lirelle', du='du Val de Lirelle', titre='la communauté de communes du Val de Lirelle', riviere='la Lirelle', communes=26, hab=21500, km=34, graine=21, forme=.66,
   groupes=['Plateau des Chênes', 'Vallée de la Lirelle', 'Bois du Levant'], debut=0),
 'departement': dict(fichier='haute-morvine', nom='Haute-Morvine', du='de Haute-Morvine', titre='la Haute-Morvine', riviere='la Morvine', communes=148, hab=131000, km=82, graine=5, forme=.74,
   groupes=['Les Sources', 'Pays de Talnay', 'Les Deux Rives', 'Mornaville', 'Hautes Landes', 'Bocage Fleuri', 'Morvine et Forêt'], debut=27)}

def inventer(sorte):
    S = SORTES[sorte]; rnd = random.Random(S['graine']); g = np.random.default_rng(S['graine']); n = S['communes']; L, H = 1100., 1100 * S['forme']
    # contour du territoire : une ellipse chahutée
    ph = g.uniform(0, 6.28, 9); am = [0, .10, .085, .06, .045, .03, .022, .016, .012]
    ray = lambda t: 1 + sum(am[k] * math.cos(k * t + ph[k]) for k in range(1, 9))
    P = [(math.cos(t) * ray(t), math.sin(t) * ray(t)) for t in np.linspace(0, 2 * math.pi, 220, endpoint=False)]
    x0, x1 = min(p[0] for p in P), max(p[0] for p in P); y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
    T = Polygon([((x - x0) / (x1 - x0) * L, (y - y0) / (y1 - y0) * H) for x, y in P])
    # centres des communes : tirés au sort, puis écartés les uns des autres
    pts = []
    while len(pts) < n:
        q = (g.uniform(0, L), g.uniform(0, H))
        if T.contains(LineString([q, (q[0] + .01, q[1])])): pts.append(q)
    pts = np.array(pts)
    loin = np.array([[-3e3, -3e3], [4e3, -3e3], [-3e3, 4e3], [4e3, 4e3], [L / 2, -4e3], [L / 2, 5e3], [-4e3, H / 2], [5e3, H / 2]])
    def cellules(p):
        v = Voronoi(np.vstack([p, loin])); return v, [Polygon(v.vertices[v.regions[v.point_region[i]]]).intersection(T) for i in range(n)]
    for _ in range(3):
        _, C = cellules(pts); pts = pts * .45 + .55 * np.array([[c.centroid.x, c.centroid.y] for c in C])
    # limites : chaque segment commun est brisé une seule fois, pour que les voisines s'emboîtent
    v, _ = cellules(pts); traits = [T.exterior]
    def briser(a, b, k):
        if k == 0 or math.dist(a, b) < 9: return [a, b]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = math.dist(a, b) * .13; r = random.Random(f'{a[0]:.3f},{a[1]:.3f},{b[0]:.3f},{b[1]:.3f}')
        m = (m[0] + r.uniform(-d, d), m[1] + r.uniform(-d, d)); return briser(a, m, k - 1)[:-1] + briser(m, b, k - 1)
    for i, j in v.ridge_vertices:
        if i < 0 or j < 0: continue
        a, b = sorted([tuple(v.vertices[i]), tuple(v.vertices[j])]); s = LineString([a, b])
        if s.intersects(T): s = s.intersection(T.buffer(30)); traits += [LineString(briser(*sorted([s.coords[0], s.coords[-1]]), 4))] if s.geom_type == 'LineString' and s.length > 0 else []
    M = [m for m in polygonize(unary_union(traits)) if T.contains(m.representative_point())]; cont = [[] for _ in range(n)]
    for m in M:
        c = m.representative_point() if m.area < 300 else m.centroid; i = int(np.argmin(np.hypot(pts[:, 0] - c.x, pts[:, 1] - c.y))); cont[i].append(m)
    F = []
    for i in range(n):
        u = unary_union(cont[i]); u = max(u.geoms, key=lambda z: z.area) if u.geom_type != 'Polygon' else u; F.append(u.simplify(.6))
    pts = np.array([[f.representative_point().x, f.representative_point().y] if not f.contains(f.centroid) else [f.centroid.x, f.centroid.y] for f in F])
    # rivière
    yr = H * g.uniform(.42, .6); X = np.linspace(-20, L + 20, 160); a = g.uniform(0, 6.28, 3)
    R = LineString([(x, yr + H * .13 * math.sin(x / L * 5.2 + a[0]) + 16 * math.sin(x / 42 + a[1]) + 9 * math.sin(x / 19 + a[2])) for x in X]).intersection(T)
    if R.geom_type != 'LineString': R = max(R.geoms, key=lambda z: z.length)
    dr = np.array([R.distance(f.centroid) for f in F])
    # champs : des tendances qui varient doucement d'un bout à l'autre
    def champ(k=5, e=.24):
        c = np.column_stack([g.uniform(0, L, k), g.uniform(0, H, k)]); w = g.normal(0, 1, k); z = sum(w[i] * np.exp(-((pts - c[i]) ** 2).sum(1) / (2 * (e * L) ** 2)) for i in range(k)); return (z - z.mean()) / z.std()
    # une ville au bord de la rivière, des bourgs, des villages
    ville = int(np.argmin(np.hypot(pts[:, 0] - L * .42, pts[:, 1] - H * .5) + dr * 2)); bourgs = [ville]
    for i in np.argsort(dr * .5 + g.uniform(0, 260, n)):
        if len(bourgs) > n / 13 + 1: break
        if min(np.hypot(*(pts[i] - pts[b])) for b in bourgs) > L * (.17 if n > 60 else .22): bourgs.append(int(i))
    dv = np.hypot(*(pts - pts[ville]).T) / L; urb = np.exp(-(dv / .16) ** 2)
    pop = np.exp(g.normal(math.log(430), .62, n)) * (1 + 2.2 * urb); 
    for k, b in enumerate(bourgs): pop[b] = max(pop[b], [0, 5200, 3900, 3300, 2700, 2400, 2100, 1900, 1800, 1700, 1600, 1500, 1500][min(k, 12)] * (.55 if n < 60 else 1))
    pop[ville] = 0; pop *= S['hab'] * .8 / pop.sum(); pop[ville] = S['hab'] - pop.sum(); pop = np.maximum(58, pop).round().astype(int)
    km = S['km'] / L; dkm = lambda i, l: 0. if i in l else round(min(float(np.hypot(*(pts[i] - pts[j]))) for j in l) * km, 1)
    age, pauv, froid, soin = champ(), champ(), champ(), champ(4, .3); gros = np.log(pop / 400); e = lambda s: g.normal(0, 1, n) * s * np.clip(20 / np.sqrt(pop), .25, 1.5)
    tir = lambda p: g.poisson(np.clip(p, 0, None)); num = lambda v, d: [None if x is None else round(float(x), d) for x in v]
    est = np.isin(np.arange(n), bourgs); val = {}
    aines = np.clip(7.4 + 1.9 * age - 2.2 * urb + 1.1 * est + e(1.1), 2.2, 17); val['grandage'] = num(aines, 1)
    val['seuls'] = num(np.clip(46 + 4.2 * age + 5 * est + 1.2 * gros + e(6), 15, 78), 0); val['releve'] = num(np.clip(24 / aines - .1 + .5 * champ() + e(.35), 1.2, 7), 1)
    val['medecin'] = num(np.clip(2.75 + .9 * urb - .75 * soin + .35 * est + e(.2), .7, 5), 1); val['dentiste'] = num(np.clip(46 + 32 * urb - 15 * soin + e(4), 4, 130), 0)
    val['passoires'] = num(np.clip(17 + 6.5 * froid - 7 * urb + 2 * age + e(4), 2, 52), 0); val['vides'] = num(np.clip(3.4 + 1.3 * pauv + 1.2 * age + 1.1 * est - 1.5 * urb + e(1), 0, 12), 1)
    niv = 24600 - 1500 * pauv + 1900 * urb - 900 * est - 350 * age + 420 * e(1); val['niveau'] = [None if p < 110 else int(round(v, -1)) for v, p in zip(niv, pop)]
    val['rsa'] = num(np.clip(3.3 + 1.4 * pauv + 2.3 * est + .5 * gros - 1.2 * urb + e(.7), .2, 15), 1); val['chomage'] = num(np.clip(9.7 + 2.1 * pauv + 1.9 * est - 1.4 * urb + e(1.4), 2.5, 22), 1)
    val['diplome'] = num(np.clip(20.5 + 4.2 * pauv + 1.4 * age - 3.4 * urb + e(2.6), 6, 42), 0); val['voiture'] = num(np.clip(5.2 + 5.5 * est + 1.2 * gros + 1.2 * pauv + 1.1 * age + e(1.6), 0, 24), 0)
    val['mono'] = num(np.clip(22 + 3.4 * pauv + 5 * est + 1.2 * gros + e(5), 3, 48), 0); evo = np.clip(-.12 + .75 * urb - .42 * age - .22 * pauv + e(.28), -2.2, 2.4); val['evolution'] = val['arrivees'] = num(evo, 1)
    val['surplace'] = num(np.clip(15 + 13 * est + 2.6 * gros + e(4), 4, 62), 0)
    pro = tir(pop / 1500 + .5 * est) * (pop > 350); phar = np.where((est | (pop > 1700)), np.maximum(1, tir(pop / 3300)), 0); inf = tir(pop / 1700 + .5 * est) * (pop > 260); val['soignants'] = [int(x) for x in pro + phar + inf]
    post = np.where(pop > 620, 1, (g.uniform(0, 1, n) < .12).astype(int)); fs = np.zeros(n, int)
    for b in bourgs[::2]: fs[b] = 1
    val['proximite'] = [int(x) for x in post + fs]; val['domicile'] = [int(x) for x in np.where(est, 1 + tir(pop / 6000), tir(pop / 5200))]
    val['crechelieu'] = [int(x) for x in tir(pop / 1900) * (pop > 500) + est]; val['loisirs'] = [int(x) for x in tir(pop / 720) * (pop > 330) + est]; val['social'] = [int(x) for x in tir(pop / 9000) + est * (g.uniform(0, 1, n) < .5)]
    LP, LF = [i for i in range(n) if phar[i]], [i for i in range(n) if fs[i]]; val['pharmacie'] = [dkm(i, LP) for i in range(n)]; val['guichet'] = [dkm(i, LF) for i in range(n)]
    # intercommunalités ou secteurs : rattachement au bourg le plus proche
    k = len(S['groupes']); B = [ville]
    while len(B) < k: B.append(max(range(n), key=lambda i: min(np.hypot(*(pts[i] - pts[b])) for b in B) - abs(pts[i][0] - L / 2) * .15))
    A = [min(range(k), key=lambda j: np.hypot(*(pts[i] - pts[B[j]]))) for i in range(n)]; o = sorted(range(k), key=lambda j: np.mean([pts[i][0] for i in range(n) if A[i] == j])); G = [S['groupes'][o.index(a)] for a in A]
    if sorte == 'departement':
        gv = G[ville]; G = ['Mornaville' if x == gv else gv if x == 'Mornaville' else x for x in G]
    N = NOMS[S['debut']:S['debut'] + n]; rnd.shuffle(N)
    if sorte == 'departement': N[N.index('Mornaville')], N[ville] = N[ville], 'Mornaville'; autre = [i for i in bourgs[1:] if G[i] == 'Pays de Talnay'][:1]; 
    if sorte == 'departement' and autre: N[N.index('Talnay')], N[autre[0]] = N[autre[0]], 'Talnay'
    ent = lambda c: ' '.join(f'{x:.0f} {y:.0f}' for x, y in c)
    com = [dict(Code=f'X{i + 1:03d}', Nom=N[i], Groupe=G[i], Population=int(pop[i]), Aines=int(round(pop[i] * aines[i] / 100)), X=round(float(pts[i][0]), 1), Y=round(float(pts[i][1]), 1), Contour=ent(F[i].exterior.coords), valeurs={c: val[c][i] for c in val}) for i in range(n)]
    com.sort(key=lambda c: c['Nom'])
    return dict(Lieu=S['titre'], Lieu_du=S['du'], Nom=S['nom'], Km_par_unite=round(km, 5), Riviere_nom=S['riviere'], Riviere=ent(R.simplify(1).coords), fictif=True, communes=com,
      sources=[dict(Titre='Chiffres inventés, avec des ordres de grandeur vraisemblables', Producteur='Territoire fictif', Date='')])
if __name__ == '__main__':
    if sys.argv[1:2] and sys.argv[1] in SORTES:
        T = inventer(sys.argv[1]); p = os.path.join(ICI, '..', 'exemples', SORTES[sys.argv[1]]['fichier'] + '.json'); json.dump(T, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        P = [c['Population'] for c in T['communes']]; print(len(P), 'communes,', sum(P), 'habitants, la plus grande', max(P), 'et la plus petite', min(P))
    else: print(__doc__)
