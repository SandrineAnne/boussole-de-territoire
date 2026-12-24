#!/usr/bin/env python3
"""Après une modification dans moteur/ : réassemble la page et la remet dans la base vide.

  python3 assembler.py

Écrit outil/boussole.html (la page à coller dans Grist) et met à jour outil/base_vide.grist.
"""
import json, os, sqlite3
I = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(os.path.dirname(I), 'moteur')
ORDRE = 'donnees outils relief accueil vues carnet portrait demarrage'.split()
def lire(f):
    with open(os.path.join(M, f), encoding='utf-8') as x: return x.read()
def main():
    p = lire('page.html').replace('/*STYLE*/', lire('style.css')).replace('/*APP*/', ''.join(lire(f + '.js') for f in ORDRE))
    with open(I + '/boussole.html', 'w', encoding='utf-8') as f: f.write(p)
    print('outil/boussole.html :', len(p.encode()), 'octets')
    if os.path.exists(I + '/base_vide.grist'):
        c = sqlite3.connect(I + '/base_vide.grist'); n = 0
        for i, o in c.execute("select id, options from _grist_Views_section where parentKey='creator'").fetchall():
            o = json.loads(o); o['html'] = p; c.execute('update _grist_Views_section set options=? where id=?', (json.dumps(o, ensure_ascii=False), i)); n += 1
        c.commit(); c.execute('vacuum'); c.close(); print('outil/base_vide.grist : page mise à jour' if n else 'outil/base_vide.grist : page introuvable')
if __name__ == '__main__': main()
