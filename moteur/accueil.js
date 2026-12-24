/* accueil : les constats, un relief pour le besoin, un autre pour ce sur quoi s'appuyer */
var B={cles:T.Constats,fils:T.Fils,pistes:T.Carnet},CLE=0,GR=null,GM=null,REL={h:null,pal:null,anim:0,pos:[]};
var SEC=[{Titre:'Les constats sont introuvables',Constat:'Ils sont rangés dans la table « Constats » de la base. Chacun doit citer un indicateur qui existe.',Regard:'cumul_besoins',Versant:'Besoin',Ordre:1,Visible:true}];
function cles(){var l=B.cles.filter(function(c){return c.Visible&&REG[c.Regard];}).sort(function(a,b){return a.Ordre-b.Ordre||(a.Versant==='Appui'?1:0)-(b.Versant==='Appui'?1:0);});return l.length?l:SEC;}
function cle(){var l=cles();return l[CLE%l.length];}
function paire(c){return cles().filter(function(x){return x.Ordre===c.Ordre&&x!==c;})[0];}
function estAppui(c){return c.Versant==='Appui';}
function palDe(c){return estAppui(c)?PALS.a:PALS.b;}
function lireCle(n,muet){var l=cles();CLE=(n+l.length)%l.length;var c=cle(),g=REG[c.Regard],ap=estAppui(c),p=paire(c),rangs=l.map(function(x){return x.Ordre;}).filter(function(o,i,a){return a.indexOf(o)===i;});
 $('v-relief').classList.toggle('adret',ap);$('r-titre').textContent=typo(c.Titre);$('r-constat').textContent=typo(c.Constat);$('r-prop').textContent=typo(c.Proposition);$('r-pol').textContent=c.Politiques||'';
 $('r-fiab').textContent=c.Fiabilite||'';$('r-prec').textContent=typo(c.Precision);$('r-src').textContent=c.Source?'Source : '+c.Source+'.':'';
 $('r-suiv').textContent=CLE===l.length-1?'Revenir au début':!ap&&p?'Voir sur quoi s’appuyer':'Constat suivant';$('r-prec-b').hidden=CLE===0;$('r-rang').textContent='Constat '+(rangs.indexOf(c.Ordre)+1)+' sur '+rangs.length+(c.Theme?', « '+c.Theme+' »':'');
 Array.prototype.forEach.call($('versants').children,function(b){var moi=(b.dataset.v==='Appui')===ap;b.setAttribute('aria-pressed',moi?'true':'false');b.disabled=!moi&&!p;});
 $('r-leg').textContent='Plus la montagne est haute, '+g.q+'.';$('r-ou').textContent=LIEU.charAt(0).toUpperCase()+LIEU.slice(1)+', regardé'+(/^(la|les) /i.test(LIEU)?/^les /i.test(LIEU)?'s':'e':'')+' depuis le sud. '+(G.Riviere_nom?'Le trait '+(ap?'épais':'bleu')+' est '+G.Riviere_nom+'. ':'')+(innerWidth<900?'Touchez':'Survolez')+' une montagne pour lire la commune.';
 huit(c.Regard);$('relief').setAttribute('aria-label','Relief '+DU+'. Plus la montagne est haute, '+g.q+'.'+(' Les plus hautes : '+sommets(c.Regard,5).map(function(s){return s.n+', '+s.ct;}).join(' ; ')+'.'));
 Array.prototype.forEach.call($('somm').querySelectorAll('button'),function(b){b.setAttribute('aria-current',+b.dataset.k===CLE?'true':'false');});
 transformer(hauteur(c.Regard),palDe(c),muet?0:1100);}
/* les critères principaux, écrits à côté du relief ; au survol d'une commune, ceux qu'elle réunit s'allument */
function huit(id){var l=id==='cumul_besoins'?HUIT:id==='cumul_appuis'?HUITA:null,z=$('r-huit');if(!l){z.innerHTML='';return;}
 z.innerHTML='<p id="r-qui">'+intro(id)+'</p><ol>'+l.map(function(k){return'<li data-h="'+k+'" title="'+esc(CI[k].s)+'">'+esc(CI[k].n)+'</li>';}).join('')+'</ol>';}
function allumer(r){var z=$('r-huit');if(!z.firstChild)return;Array.prototype.forEach.call(z.querySelectorAll('li'),function(e){e.classList.toggle('oui',!!r&&CI[e.dataset.h].v[r.i]);e.classList.toggle('non',!!r&&!CI[e.dataset.h].v[r.i]);});
 $('r-qui').textContent=r?r.n+' : '+(cle().Regard==='cumul_besoins'?r.h8+' sur '+HUIT.length:r.f8+' sur '+HUITA.length):intro(cle().Regard);}
function intro(id){return id==='cumul_besoins'?'Les '+HUIT.length+' difficultés comptées :':'Les '+HUITA.length+' points d’appui comptés :';}
function transformer(h,pal,ms,fin){cancelAnimationFrame(REL.anim);if(DOUX||!ms||!REL.h){REL.h=h;REL.pal=pal;dessiner(true);if(fin)fin();return;}
 var a=REL.h,pa=REL.pal||pal,t0=performance.now();(function pas(t){var u=(t-t0)/ms;if(u>=1.35){REL.h=h;REL.pal=pal;dessiner(!fin);if(fin)fin();return;}
  if(pa!==pal)REL.pal=meler(pa,pal,borne(u/1.35,0,1));dessiner(false,function(p,j){var k=borne(u*1.35-j/GR.NR*.45,0,1);k=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;return haut(p,a)*(1-k)+haut(p,h)*k;});REL.anim=requestAnimationFrame(pas);})(t0);}
function sommets(id,n){var g=REG[id],o=[];
 var h=hauteur(id),tx=cle().Regard===id?String(cle().Constat).replace(/'/g,'’'):'',cite=function(r){return tx.indexOf(r.n.replace(/'/g,'’'))>=0&&h[r.i]>.45?1:0;};R.filter(function(r){return r.p>=PETIT&&h[r.i]>.45||cite(r);}).sort(function(a,b){return cite(b)-cite(a)||h[b.i]-h[a.i]||b.p-a.p;}).some(function(r){if(o.every(function(s){return Math.hypot(s.x-r.x,s.y-r.y)> (cite(r)?18:105);}))o.push({n:r.n,x:r.x,y:r.y,r:r,tx:g.t(g.f(r)),ct:court(id,r)});return o.length>=n+(o.some(function(q){return q.r&&cite(q.r);})?1:0);});return o;}
function dessiner(noms,mel){if(!GR)return;var c0=cle(),ap=estAppui(c0),P=peindre($('relief'),GR,REL.h,{melange:mel,gauche:innerWidth>900?30:0,pal:REL.pal||palDe(c0),eau:ap});if(!P)return;var id=c0.Regard,c=P.c;
 if(!mel)REL.pos=R.map(function(r){return[P.X(r.x),P.Y(r.y)-P.elev([r.x,r.y])*P.amp];});
 if(!noms)return;var S=sommets(id,P.w>620?5:3),fond=coul('--fond'),txt=coul('--texte'),dx=coul('--doux'),vif=coul(ap?'--appui-t':'--besoin-t'),pris=[];
 function ecrire(t,x,y,f,co,al){c.font=f;c.textAlign=al||'center';c.lineJoin='round';c.strokeStyle=fond;c.lineWidth=5;c.strokeText(t,x,y);c.fillStyle=co;c.fillText(t,x,y);}
 VILLES.forEach(function(r){if(S.some(function(s){return s.n===r.n||(s.r&&Math.hypot(s.x-r.x,s.y-r.y)<85);}))return;var x=P.X(r.x),y=P.Y(r.y)-P.elev([r.x,r.y])*P.amp,q=court(id,r);if(pris.some(function(z){return Math.abs(z[0]-x)<100&&Math.abs(z[1]-y-22)<34;}))return;c.beginPath();c.arc(x,y,2.6,0,7);c.fillStyle=txt;c.fill();ecrire(r.n,x,y+16,'13px '+POLICE,dx);if(q)ecrire(q,x,y+31,'bold 13px '+POLICE,dx);pris.push([x,y+22,60,20]);});
 S.sort(function(a,b){return a.y-b.y;}).forEach(function(s){var x=P.X(s.x),y=P.Y(s.y)-P.elev([s.x,s.y])*P.amp,ly=y-34;c.font='bold 15px '+POLICE;var w=Math.max(c.measureText(s.n).width,c.measureText(s.ct).width)/2+8,xt=borne(x,w+4,P.w-w-4);for(var k=0;k<44&&pris.some(function(q){return Math.abs(q[0]-xt)<q[2]+w&&Math.abs(q[1]-ly)<21+q[3];});k++)ly-=9;if(ly<15)return;pris.push([xt,ly,w,17]);
  c.beginPath();c.moveTo(x,y-3);c.lineTo(x,ly+22);c.strokeStyle=txt;c.lineWidth=1;c.stroke();c.beginPath();c.arc(x,y-1,3,0,7);c.fillStyle=txt;c.fill();ecrire(s.n,xt,ly,'bold 15px '+POLICE,txt);ecrire(s.ct,xt,ly+17,'bold 15px '+POLICE,vif);});}
function proche(e){var b=$('relief').getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top,m=24,q=null;REL.pos.forEach(function(p,i){var d=Math.hypot(p[0]-x,p[1]-y);if(d<m){m=d;q=R[i];}});return q;}
function couverture(){GR=Grille(innerWidth>900?70:52,innerWidth>900?190:130);palette();
 var cv=$('relief');cv.onmousemove=function(e){var r=proche(e),g=REG[cle().Regard];cv.style.cursor=r?'pointer':'default';allumer(r);tip(r&&'<b>'+esc(r.n)+'</b>'+esc(g.t(g.f(r))),e);};cv.onmouseleave=function(){tip();allumer(null);};cv.onclick=function(e){var r=proche(e);if(r)portrait(r);};
 $('r-suiv').onclick=function(){lireCle(CLE+1);if(innerWidth<900)scrollTo(0,0);};$('r-prec-b').onclick=function(){lireCle(CLE-1);};
 $('versants').onclick=function(e){var b=e.target.closest('button'),p=paire(cle());if(b&&p&&b.getAttribute('aria-pressed')!=='true')lireCle(cles().indexOf(p));};
 $('r-garde').onclick=function(){var c=cle(),p=paire(c),o={Titre:c.Titre,Vue:'Accueil',Constat:c.Constat,Lieux:sommets(c.Regard,5).map(function(s){return s.n;}).join(', '),Politiques:c.Politiques,Proposition:c.Proposition};if(p&&!estAppui(c))o.Appui=p.Titre+' '+p.Constat;garder(o);};
 document.addEventListener('keydown',function(e){if(VUE!=='relief'||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)||$('portrait').classList.contains('on'))return;if(e.key==='ArrowRight')lireCle(CLE+1);if(e.key==='ArrowLeft')lireCle(CLE-1);});
 var L=cles(),vu={},h='',th='';L.forEach(function(c){if(vu[c.Ordre])return;vu[c.Ordre]=1;if(c.Theme&&c.Theme!==th){th=c.Theme;h+='<li class="th"><h3>'+esc(th)+'</h3></li>';}h+='<li>'+L.filter(function(x){return x.Ordre===c.Ordre;}).map(function(x){return'<button data-k="'+L.indexOf(x)+'" class="'+(estAppui(x)?'ap':'')+'"><canvas aria-hidden="true"></canvas><span>'+esc(typo(x.Titre))+'</span></button>';}).join('')+'</li>';});$('somm').innerHTML=h;
 $('somm').onclick=function(e){var b=e.target.closest('button');if(b){lireCle(+b.dataset.k);scrollTo({top:0,behavior:DOUX?'auto':'smooth'});}};
 REL.h=R.map(function(){return 0;});ouverture();setTimeout(minis,60);}
/* ouverture : le territoire plat, puis son relief */
function ouverture(){lireCle(0,true);if(DOUX)return;var h=REL.h,p=REL.pal;REL.h=R.map(function(){return 0;});dessiner(false);setTimeout(function(){if(CLE===0&&VUE==='relief')transformer(h,p,1900);},650);}
function minis(){GM=GM||Grille(26,90);var L=cles();Array.prototype.forEach.call($('somm').querySelectorAll('button'),function(b){var c=L[+b.dataset.k];peindre(b.firstChild,GM,hauteur(c.Regard),{mini:1,pal:palDe(c)});});}
