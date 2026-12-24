var VUES=[['relief','Accueil'],['appui','Points d’appui'],['fil','Fils rouges'],['croiser','Croiser'],['carnet','Carnet']],VUE='relief',FN={appui:vueAppui,fil:vueFil,croiser:vueCroiser,carnet:vueCarnet};
function aller(k){VUE=k;VUES.forEach(function(v){$('v-'+v[0]).classList.toggle('on',v[0]===k);});Array.prototype.forEach.call($('nav').children,function(b){if(b.dataset.v===k){b.setAttribute('aria-current','page');if(b.scrollIntoView&&innerWidth<900)b.scrollIntoView({inline:'center',block:'nearest'});}else b.removeAttribute('aria-current');});tip();if(FN[k])FN[k]();else if(REL.h&&aller.n)dessiner(true);aller.n=1;scrollTo(0,0);}
function theme(){var h=document.documentElement,c=getComputedStyle(h).getPropertyValue('--grist-theme-widget-bg').trim()||getComputedStyle(document.body).getPropertyValue('--grist-theme-widget-bg').trim(),m=/^#(..)(..)(..)/.exec(c)||(/(\d+)\D+(\d+)\D+(\d+)/.exec(c)),n=false;if(m){var v=[m[1],m[2],m[3]].map(function(x){return c[0]==='#'?parseInt(x,16):+x;});n=v[0]+v[1]+v[2]<330;}var t=n?'nuit':'jour';if(h.getAttribute('data-th')!==t){h.setAttribute('data-th',t);palette();if(GR){dessiner(true);minis();}}}
function demarrer(){$('marque').innerHTML=esc(G.Titre||'Boussole')+'<small>'+esc(G.Nom||LIEU)+'</small>';document.title=(G.Titre||'Boussole')+', '+(G.Nom||LIEU);$('bandeau').textContent=G.Bandeau||'';$('bandeau').hidden=!G.Bandeau;$('nav').innerHTML=VUES.map(function(v){return'<button data-v="'+v[0]+'">'+v[1]+'</button>';}).join('');$('nav').onclick=function(e){var b=e.target.closest('button');if(b)aller(b.dataset.v);};
 $('lcom').innerHTML=R.slice().sort(function(a,b){return a.n.localeCompare(b.n);}).map(function(r){return'<option value="'+esc(r.n)+'">';}).join('');
 function sa(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();}
 function cher(net){var q=sa($('cherche').value);if(!q)return;var r=R.filter(function(r){return sa(r.n)===q;})[0]||(net&&R.filter(function(r){return sa(r.n).indexOf(q)===0;})[0]);if(r){$('cherche').value='';portrait(r);}else if(net)mot('Aucune commune '+DU+' ne porte ce nom.');}
 $('cherche').addEventListener('change',function(){cher(false);});$('cherche').addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();cher(true);}});
 $('b-methode').onclick=methode;document.addEventListener('keydown',function(e){if(e.key==='Escape'&&$('portrait').classList.contains('on'))fermer();});
 document.addEventListener('click',function(e){var b=e.target.closest('[data-com]');if(b){var r=R[+b.dataset.com];if(b.closest('#portrait')){var x=ouvrir.ret;portrait(r);ouvrir.ret=x;return;}portrait(r);}});
 var tz;addEventListener('resize',function(){clearTimeout(tz);tz=setTimeout(function(){if(VUE==='relief'){dessiner(true);minis();}},160);});
 theme();if(window.MutationObserver)new MutationObserver(theme).observe(document.documentElement,{attributes:true,attributeFilter:['class','style','data-grist-theme','data-grist-appearance']});setTimeout(theme,400);setTimeout(theme,1500);
 compte();couverture();aller('relief');}
demarrer();
}
/* lecture des tables, puis lancement */
function lireTable(t){return grist.docApi.fetchTable(t).then(function(c){return(c.id||[]).map(function(id,i){var o={id:id};Object.keys(c).forEach(function(k){o[k]=c[k][i];});return o;});},function(){return[];});}
var TABLES=['Reglages','Communes','Indicateurs','Reperes','Reponses','Croisements','Constats','Fils','Carnet','Sources'];
if(window.grist&&grist.ready){grist.ready({requiredAccess:'full'});Promise.all(TABLES.map(lireTable)).then(function(l){var T={};TABLES.forEach(function(n,i){T[n]=l[i];});T.Constats.forEach(function(c){c.Regard=c.Indicateur;});
 if(!T.Communes.length){$('mot').textContent='Les tables de la base ne sont pas lisibles. Dans Grist, ouvrir les réglages de ce widget et choisir « Accès complet au document ».';$('mot').classList.add('on');return;}lancer(T);});}
