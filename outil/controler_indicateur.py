#!/usr/bin/env python3
"""Contrôler un indicateur communal avant de l'afficher.

  python3 controler_indicateur.py donnees.csv --code CODE --valeur VALEUR
      [--annee ANNEE]            une colonne d'année : compare les deux dernières années
      [--denominateur COLONNE]   nombre d'habitants, de ménages… : repère les petits effectifs
      [--total 35732]            total officiel du territoire : compare à la somme des communes
      [--communes liste.csv]     liste attendue (première colonne = code Insee)
      [--garder 45]              ne garder que les codes qui commencent ainsi
      [--taux]                   la valeur est déjà un taux : pas de somme

Aucune bibliothèque à installer. Le script ne décide pas : il dit quoi regarder.
"""
import argparse, csv, statistics as st, sys

def lire(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        t = f.read(8192); f.seek(0); sep = max(';,\t|', key=lambda s: t.split('\n')[0].count(s))
        return list(csv.DictReader(f, delimiter=sep))
def nombre(v):
    try: return float(str(v).replace('\u202f', '').replace('\xa0', '').replace(' ', '').replace(',', '.'))
    except ValueError: return None
def milliers(v): return f'{v:,.0f}'.replace(',', ' ')
def rangs(l):
    o = sorted(range(len(l)), key=l.__getitem__); r = [0.0] * len(l); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and l[o[j + 1]] == l[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r
def correlation(a, b):
    a, b = rangs(a), rangs(b); ma, mb = st.fmean(a), st.fmean(b)
    n = sum((x - ma) * (y - mb) for x, y in zip(a, b)); d = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return n / d if d else None

def controler(L, code, valeur, annee=None, denominateur=None, total=None, communes=None, garder='', taux=False):
    """Renvoie une liste de (niveau, message). Niveau : ok, regarder, écarter."""
    R = []; dire = lambda n, m: R.append((n, m)); L = [r for r in L if str(r[code]).strip().startswith(garder)]
    if not L: return [('écarter', 'Aucune ligne pour ce territoire. Vérifier la colonne du code et le filtre.')]
    ans = sorted({r[annee] for r in L}) if annee else [None]
    an = ans[-1]; X = [r for r in L if not annee or r[annee] == an]
    codes = [str(r[code]).strip() for r in X]
    mauvais = [c for c in codes if len(c) != 5]
    if mauvais: dire('regarder', f'{len(mauvais)} code(s) qui ne font pas cinq caractères, dont {mauvais[0]} : zéro initial perdu, ou autre code.')
    if len(set(codes)) < len(codes): dire('regarder', f'{len(codes) - len(set(codes))} commune(s) en double : deux lignes par commune faussent les sommes.')
    V = {c: nombre(r[valeur]) for c, r in zip(codes, X)}; D = {c: nombre(r[denominateur]) for c, r in zip(codes, X)} if denominateur else {}
    vides = [c for c, v in V.items() if v is None]
    if vides: dire('regarder', f'{len(vides)} commune(s) sans valeur : secret statistique ou vraie absence ? À écrire à côté du chiffre, jamais remplacer par zéro.')
    if communes:
        manque = [c for c in communes if c not in V]; trop = [c for c in V if c not in communes]
        if trop: dire('écarter' if len(trop) > len(V) / 10 else 'regarder', f'{len(trop)} code(s) inconnus, dont {trop[0]} : code postal à la place du code Insee, ou commune fusionnée ?')
        dire('regarder' if manque else 'ok', f'{len(manque)} commune(s) absentes du fichier, dont {", ".join(manque[:5])}.' if manque else 'Toutes les communes attendues sont là.')
    P = {c: v for c, v in V.items() if v is not None}
    if P and len(set(P.values())) == 1: dire('écarter', 'La même valeur partout : sans doute une moyenne recopiée dans chaque commune.')
    if total is not None and not taux:
        s = sum(P.values()); e = 100 * (s - total) / total
        dire('ok' if abs(e) <= 3 else 'regarder' if abs(e) <= 10 else 'écarter', f'Somme des communes : {milliers(s)}. Total officiel : {milliers(total)}. Écart de {e:+.1f} %.')
    if annee and len(ans) > 1:
        A = {str(r[code]).strip(): nombre(r[valeur]) for r in L if r[annee] == ans[-2]}
        tx = lambda v, c: v if taux or not denominateur else (100 * v / D[c] if D.get(c) else None)
        C = [(tx(A[c], c), tx(P[c], c)) for c in P if A.get(c) is not None]; C = [q for q in C if None not in q]
        if len(C) >= 10:
            r = correlation([a for a, _ in C], [b for _, b in C])
            if not taux and not denominateur: dire('regarder', 'Comparaison de nombres bruts : les grandes communes restent grandes. Donner --denominateur pour comparer des taux.')
            if r is None: dire('regarder', 'Comparaison impossible entre les deux années : valeurs toutes égales.')
            else: dire('ok' if r >= .8 else 'regarder' if r >= .6 else 'écarter', f'D’une année à l’autre ({ans[-2]} puis {ans[-1]}), le classement des communes se ressemble à {100 * r:.0f} % (corrélation des rangs). ' + ('Stable.' if r >= .8 else 'Fragile : une commune peut changer de rang sans que rien n’ait changé.' if r >= .6 else 'Trop instable pour parler d’une commune.'))
        else: dire('regarder', f'Seulement {len(C)} commune(s) comparables d’une année à l’autre.')
    if denominateur:
        pet = [c for c, d in D.items() if d is not None and d < 100]
        if pet: dire('regarder', f'{len(pet)} commune(s) avec moins de 100 pour base : afficher le nombre, pas le pourcentage.')
        imp = [c for c in P if D.get(c) and P[c] > D[c]]
        if imp and not taux: dire('écarter' if len(imp) > 3 else 'regarder', f'{len(imp)} commune(s) avec plus de cas que d’habitants ou de ménages, dont {imp[0]}.')
    T = [(c, P[c] if taux or not denominateur else 100 * P[c] / D[c]) for c in P if taux or not denominateur or D.get(c)]
    if (taux or denominateur) and len(T) >= 20:
        q = st.quantiles([v for _, v in T], n=4); b = 3 * (q[2] - q[0]); ex = [c for c, v in T if v > q[2] + b or v < q[0] - b]
        if ex: dire('regarder', f'{len(ex)} valeur(s) très à part, dont {", ".join(ex[:5])} : vérifier à la main avant de les citer.')
    return R or [('ok', 'Rien à signaler, avec les informations données.')]

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('fichier'); a.add_argument('--code', required=True); a.add_argument('--valeur', required=True)
    for n in ('annee', 'denominateur', 'communes'): a.add_argument('--' + n)
    a.add_argument('--total', type=float); a.add_argument('--garder', default=''); a.add_argument('--taux', action='store_true'); o = a.parse_args()
    L = lire(o.fichier); manque = [c for c in (o.code, o.valeur, o.annee, o.denominateur) if c and c not in (L[0] if L else {})]
    if manque: sys.exit(f'Colonne introuvable : {", ".join(manque)}. Colonnes du fichier : {", ".join(L[0]) if L else "aucune"}')
    com = [next(iter(r.values())) for r in lire(o.communes)] if o.communes else None
    R = controler(L, o.code, o.valeur, o.annee, o.denominateur, o.total, com, o.garder, o.taux)
    for n, m in R: print({'ok': 'OK        ', 'regarder': 'À REGARDER', 'écarter': 'À ÉCARTER '}[n], m)
    g = {n for n, _ in R}; print('\nEn résumé :', 'à écarter en l’état.' if 'écarter' in g else 'à relire avant d’afficher.' if 'regarder' in g else 'rien ne s’oppose à l’affichage.')
if __name__ == '__main__': main()
