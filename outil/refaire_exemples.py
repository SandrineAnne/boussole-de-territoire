#!/usr/bin/env python3
"""Refait bases/ et demo/ à partir de exemples/ : à lancer après un changement de moteur ou de modele.json."""
import glob, os
import fabriquer_base as fb
M = fb.lire(fb.ICI + '/modele.json')
for p in sorted(glob.glob(fb.DEPOT + '/exemples/*.json')):
    n = os.path.basename(p)[:-5]; B, _ = fb.calculer(fb.lire(p), M); fb.grist(B, f'{fb.DEPOT}/bases/{n}.grist', n); d = f'{fb.DEPOT}/demo/{n}.html'; fb.apercu(B, d)
    liens = f'<a href="../index.html">Les deux territoires</a>, <a href="../bases/{n}.grist" download>télécharger cette base Grist</a>. <a href="https://sandrineanne.github.io/ecrire/?outil=boussole">Un mot pour l’atelier ?</a>'
    s = "<script>setTimeout(function(){document.getElementById('bandeau').insertAdjacentHTML('beforeend',' " + liens + "');},900);</script></body>"
    h = open(d, encoding='utf-8').read(); i = h.rindex('</body>'); open(d, 'w', encoding='utf-8').write(h[:i] + s + h[i + 7:]); print(n, ': base et démonstration refaites')
