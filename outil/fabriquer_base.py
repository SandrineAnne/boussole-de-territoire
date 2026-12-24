#!/usr/bin/env python3
"""Fabriquer la Boussole d'un territoire : un fichier .grist à importer, et un aperçu à ouvrir dans un navigateur.

  python3 fabriquer_base.py ../exemples/val-de-lirelle.json
  python3 fabriquer_base.py mon-territoire.json --sortie mon-dossier

Le fichier du territoire vient de preparer_territoire.py (vrai territoire) ou de territoire_fictif.py.
Tout ce qui se règle (indicateurs, seuils, phrases, fils) est dans modele.json. Aucune bibliothèque à installer.
"""
import argparse, json, os, re, shutil, sqlite3, sys
ICI = os.path.dirname(os.path.abspath(__file__)); DEPOT = os.path.dirname(ICI)
lire = lambda p: json.load(open(p, encoding='utf-8'))
COMPARE = {'>=': lambda a, b: a >= b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '<': lambda a, b: a < b}

def fr(v, d=0):
    s = f'{v:,.{d}f}'.replace(',', ' ').replace('.', ','); return s.replace('-', '−') if v < 0 else s
def enum(l): return l[0] if len(l) == 1 else ', '.join(l[:-1]) + ' et ' + l[-1]
def part(n, N):
    p = n / N if N else 0
    for s, t in ((.9, 'Presque partout'), (.6, 'Dans la plupart des communes'), (.53, 'Dans plus d’une commune sur deux'), (.46, 'Dans une commune sur deux'), (.37, 'Dans deux communes sur cinq'), (.29, 'Dans une commune sur trois'), (.225, 'Dans une commune sur quatre'), (.18, 'Dans une commune sur cinq')):
        if p >= s: return t
    return 'Dans une commune' if n == 1 else f'Dans {n} communes'

def calculer(T, M):
    """Applique les seuils, compte, et remplit les phrases. Renvoie les tables de la base et la liste des remarques."""
    C = T['communes']; N = len(C); I = {i['Code']: i for i in M['Indicateurs']}; Rq = []
    vide = [k for k in I if all(c['valeurs'].get(k) is None for c in C)]
    if vide: Rq.append('Indicateurs absents, retirés : ' + ', '.join(vide))
    ind = [i for i in M['Indicateurs'] if i['Code'] not in vide]; rep = [dict(r) for r in M['Reperes'] if r['Indicateur'] not in vide]
    def ok(r, c):
        v = c['valeurs'].get(r['Indicateur']); return v is not None and COMPARE[r['Compare']](v, r['Seuil'])
    Q = {r['Code']: [c for c in C if ok(r, c)] for r in rep}
    for r in rep:
        n = len(Q[r['Code']])
        if n == 0: Rq.append(f'« {r["Nom"]} » : aucune commune. Seuil à revoir, ou bonne nouvelle.')
        elif n > .8 * N and r['Versant'] == 'Besoin': Rq.append(f'« {r["Nom"]} » : {n} communes sur {N}. Ce seuil ne distingue presque rien ici.')
    HB, HA = [[r['Code'] for r in rep if r['Principal'] and r['Versant'] == s] for s in ('Besoin', 'Appui')]
    cumul = lambda c, l: sum(c in Q[k] for k in l)
    seuil = lambda l: next((s for s in range(5, 1, -1) if sum(cumul(c, l) >= s for c in C) >= max(2, N * .06)), 2)
    G = {}
    for c in C: G.setdefault(c['Groupe'], []).append(c)
    def valeurs(k):
        r = next((r for r in rep if r['Code'] == k['Repere']), None); f = {'N': N}
        if k['Indicateur'].startswith('cumul_'):
            l = HB if k['Indicateur'] == 'cumul_besoins' else HA; s = seuil(l); L = [c for c in C if cumul(c, l) >= s]; tri = lambda c: (-cumul(c, l), -c['Population']); f['s'] = s
        elif r: 
            L = Q[r['Code']]; sens = -1 if r['Compare'][0] == '>' else 1; tri = (lambda c: (-c['Population'],)) if r['Versant'] == 'Appui' else (lambda c: (sens * c['valeurs'][r['Indicateur']], -c['Population']))
        else: return None
        if not L: return None
        g = [c for c in L if c['Population'] >= 200] or L; g = sorted(g, key=tri); f.update(n=len(L), hab=fr(sum(c['Population'] for c in L)), part=part(len(L), N), un=g[0]['Nom'], trois=enum([c['Nom'] for c in g[:3]]))
        if r: v = g[0]['valeurs'][r['Indicateur']]; f['v1'] = fr(v, I[r['Indicateur']]['Decimales'])
        if len(G) > 1: f['groupe'] = max(G, key=lambda x: sum(cumul(c, HB) for c in G[x]) / len(G[x]))
        return f
    con = []; ordre = {}
    for a, b in [(M['Constats'][i], M['Constats'][i + 1]) for i in range(0, len(M['Constats']), 2)]:
        for k in (a, b):
            f = valeurs(k)
            if not f: Rq.append(f'Constat « {k["Titre"].replace("{part}, ", "")} » : sans objet ici, laissé de côté.'); continue
            t = k['Titre']
            if '{groupe}' in t and 'groupe' not in f: t = 'Les difficultés se concentrent dans quelques communes.'
            tx = k['Constat'].replace('au moins cinq', 'au moins ' + {5: 'cinq', 4: 'quatre', 3: 'trois', 2: 'deux'}[f['s']]) if 's' in f else k['Constat']
            t, tx = t.format(**f), tx.format(**f)
            if f['n'] == 1: tx = tx.replace('1 communes ', 'Une commune ').replace(' ont ', ' a ').replace(' en réunissent ', ' en réunit ').replace(' sont ', ' est ')
            t = t[0].upper() + t[1:]
            r = next((r for r in rep if r['Code'] == k['Repere']), None); s = I[k['Indicateur']]['Source'] if k['Indicateur'] in I else 'Calcul de la Boussole'
            con.append(dict(Ordre=k['Ordre'], Theme=k['Theme'], Versant=k['Versant'], Titre=t, Constat=tx, Indicateur=k['Indicateur'], Politiques=k['Politiques'], Proposition=k['Proposition'],
                Fiabilite='Inventé' if T.get('fictif') else 'Mesuré', Precision=('Seuil : ' + r['Regle'] + '. ' if r else 'Chaque difficulté et chaque point d’appui compte pour un, avec un seuil simple. ') + 'Un seuil sert à repérer, pas à classer.' + ('' if T.get('fictif') else ' Phrase écrite automatiquement : à relire avant de la montrer.'), Source=s, Visible=True))
    fils = []
    for x in M['Fils']:
        l = [k for k in x['Conditions'].split(',') if k in Q]
        if len(l) < 2: continue
        m = min(x['Minimum'], len(l))
        while m > 2 and sum(cumul(c, l) >= m for c in C) < max(2, N * .04): m -= 1
        fils.append(dict(x, Conditions=','.join(l), Minimum=m))
    reg = [('Titre', 'Boussole', 'Le nom affiché en haut à gauche'), ('Nom', T['Nom'], 'Le nom court, affiché à côté'), ('Lieu', T['Lieu'], 'Le territoire, avec son article'), ('Lieu_du', T['Lieu_du'], 'Le même, après « de »'),
        ('Bandeau', 'Territoire inventé, pour la démonstration : les communes et les chiffres ne correspondent à aucun lieu réel.' if T.get('fictif') else '', 'Phrase affichée sous le menu ; vide pour la masquer'),
        ('Methode', 'La Boussole compte des besoins et des points d’appui dans chaque commune, avec des seuils simples, les mêmes partout.\nElle aide à poser des questions. Elle ne note pas les communes et ne remplace pas ceux qui les connaissent.\nLes distances sont à vol d’oiseau, d’un centre de commune à l’autre. Sous 500 habitants, un déménagement suffit à changer un pourcentage.', 'Texte de la fenêtre « Méthode et sources », un paragraphe par ligne'),
        ('Km_par_unite', str(T['Km_par_unite']), 'Échelle des coordonnées : ne pas changer'), ('Proche_km', '10', 'En dessous, un appui est dit « tout près »'), ('Croiser_population', '200' , 'La vue Croiser ignore les communes plus petites'),
        ('Riviere_nom', T.get('Riviere_nom', ''), 'Nom de la rivière, avec son article ; vide s’il n’y en a pas'), ('Riviere', T.get('Riviere', ''), 'Tracé de la rivière')]
    src = list(T.get('sources') or [])
    B = dict(Reglages=[dict(Cle=a, Valeur=b, Aide=c) for a, b, c in reg],
        Communes=[dict({k: c[k] for k in ('Code', 'Nom', 'Groupe', 'Population', 'Aines', 'X', 'Y', 'Contour')}, **{k: c['valeurs'].get(k) for k in I}) for c in C],
        Indicateurs=[{k: v for k, v in i.items() if k != 'Origine'} for i in ind], Reperes=rep, Reponses=[r for r in M['Reponses'] if r['Besoin'] in Q and r['Appui'] in Q], Croisements=M['Croisements'], Constats=con, Fils=fils, Carnet=[], Sources=src)
    return B, Rq

IMITATION = """window.grist=(function(){var K='boussole-'+location.pathname.split('/').pop(),S={};
try{S=JSON.parse(localStorage.getItem(K))||{};}catch(e){}
Object.keys(S).forEach(function(t){DB[t]=S[t];});
function garder(){try{localStorage.setItem(K,JSON.stringify(S));}catch(e){}}
function ajouter(t,o){var c=DB[t],n=c.id.length,id=Math.max.apply(null,[0].concat(c.id))+1;Object.keys(o).concat('id').forEach(function(k){if(!c[k]){c[k]=[];for(var i=0;i<n;i++)c[k].push(null);}});Object.keys(c).forEach(function(k){c[k].push(k==='id'?id:o[k]===undefined?null:o[k]);});S[t]=c;return id;}
function changer(t,id,o){var c=DB[t],i=c.id.indexOf(id);if(i<0)return;Object.keys(o).forEach(function(k){if(!c[k])c[k]=c.id.map(function(){return null;});c[k][i]=o[k];});S[t]=c;}
return{ready:function(){},docApi:{fetchTable:function(t){return DB[t]?Promise.resolve(JSON.parse(JSON.stringify(DB[t]))):Promise.reject(new Error(t));},
applyUserActions:function(l){var r=l.map(function(a){return a[0]==='AddRecord'?ajouter(a[1],a[3]):changer(a[1],a[2],a[3]);});garder();return Promise.resolve({retValues:r});}}};})();"""

# La page autonome n'appelle aucun site : le navigateur bloque toute adresse extérieure.
PROTECTION = '''<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data: blob:; base-uri 'none'; form-action 'none'">'''

def apercu(B, chemin):
    """Une page autonome qui imite Grist : elle s'ouvre d'un double-clic ou depuis un site. Le carnet y reste dans le navigateur."""
    col = lambda L: {k: [r.get(k) for r in L] for k in (['id'] + [k for k in L[0] if k != 'id'] if L else ['id'])}
    D = {t: col([dict(r, id=i + 1) for i, r in enumerate(L)]) for t, L in B.items()}
    h = open(ICI + '/boussole.html', encoding='utf-8').read().replace('<script src="grist-plugin-api.js"></script>', '<script>var DB=' + json.dumps(D, ensure_ascii=False).replace('</', '<\\/') + ';' + IMITATION + '</script>')
    h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + PROTECTION, 1)   # pas dans boussole.html : dans Grist, la page a besoin de Grist
    open(chemin, 'w', encoding='utf-8').write(h)

def grist(B, chemin, nom):
    """Recopie la base vide, puis remplit ses tables."""
    shutil.copy(ICI + '/base_vide.grist', chemin); c = sqlite3.connect(chemin)
    for t, L in B.items():
        cols = {r[1]: r[2] for r in c.execute(f'pragma table_info("{t}")')}
        if not cols: sys.exit(f'Table « {t} » absente de base_vide.grist.')
        c.execute(f'delete from "{t}"')
        for i, r in enumerate(L, 1):
            r = {k: v for k, v in r.items() if k in cols}; r = {k: (int(v) if isinstance(v, bool) else v) for k, v in r.items()}
            k = ['id', 'manualSort'] + list(r); c.execute(f'insert into "{t}" ({",".join(chr(34) + x + chr(34) for x in k)}) values ({",".join("?" * len(k))})', [i, i] + list(r.values()))
    c.commit(); c.execute('vacuum'); c.close()

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('territoire'); a.add_argument('--modele', default=ICI + '/modele.json'); a.add_argument('--sortie', default='.'); o = a.parse_args()
    T = lire(o.territoire); B, Rq = calculer(T, lire(o.modele)); nom = re.sub(r'\.json$', '', os.path.basename(o.territoire)); os.makedirs(o.sortie, exist_ok=True)
    apercu(B, f'{o.sortie}/{nom}.html'); print(f'Aperçu : {o.sortie}/{nom}.html')
    if os.path.exists(ICI + '/base_vide.grist'): grist(B, f'{o.sortie}/{nom}.grist', nom); print(f'Base à importer dans Grist : {o.sortie}/{nom}.grist')
    print(f'{len(B["Communes"])} communes, {len(B["Constats"])} constats, {len(B["Fils"])} fils rouges.')
    for r in Rq: print('  À regarder :', r)
if __name__ == '__main__': main()
