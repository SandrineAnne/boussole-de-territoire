/* Boussole de territoire : tout ce qui change d'un territoire à l'autre vient des tables Grist.
   Ce fichier traduit les tables en objets utilisés par les écrans. Licence MIT. */
'use strict';
var $=function(i){return document.getElementById(i);};
function lancer(T){
var G={};T.Reglages.forEach(function(r){G[r.Cle]=r.Valeur;});
var LIEU=G.Lieu||'le territoire',DU=G.Lieu_du||'du territoire',KM=parseFloat(String(G.Km_par_unite||'0.1').replace(',','.'))||.1,PRES=num(G.Proche_km)||10,CROIS=num(G.Croiser_population)||200,POLICE=getComputedStyle(document.body).fontFamily,DOUX=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
function net(s){return String(s==null?'':s).replace(/[<>&"]/g,' ').replace(/'/g,'’').trim();}
function trace(s){return String(s||'').split(';').filter(Boolean).map(function(a){var n=a.trim().split(/[ ,]+/).map(Number),o=[];for(var i=0;i+1<n.length;i+=2)o.push([n[i],n[i+1]]);return o;});}
function num(v){return typeof v==='number'&&isFinite(v)?v:v===''||v==null||isNaN(+v)?null:+v;}
var R=T.Communes.filter(function(c){return c.Nom&&num(c.X)!=null;}).map(function(c,i){return{i:i,c:String(c.Code||''),n:net(c.Nom),g:net(c.Groupe),p:num(c.Population)||0,a:num(c.Aines)||0,x:num(c.X),y:num(c.Y),o:c,ct:trace(c.Contour)};});
var CONT=R.map(function(r){return r.ct;}),RIV=trace(G.Riviere)[0]||[];
var POPT=som(R,function(r){return r.p;})||1,PETIT=R.map(function(r){return r.p;}).sort(function(a,b){return a-b;})[Math.floor(R.length*.2)]||0,VILLES=R.slice().sort(function(a,b){return b.p-a.p;}).slice(0,4),MINI=Math.max(2,Math.min(5,Math.round(R.length*.02+1)));PETIT=Math.min(PETIT,300);
var BX=[1e9,1e9,-1e9,-1e9];CONT.forEach(function(ps){ps.forEach(function(p){p.forEach(function(q){BX[0]=Math.min(BX[0],q[0]);BX[1]=Math.min(BX[1],q[1]);BX[2]=Math.max(BX[2],q[0]);BX[3]=Math.max(BX[3],q[1]);});});});
/* indicateurs : une ligne de la table = un relief possible */
var REG={},IND=T.Indicateurs.filter(function(q){return q.Code;});
function val(r,k){return num(r.o[k]);}
IND.forEach(function(q){var l=R.map(function(r){return val(r,q.Code);}).filter(function(v){return v!=null;}).sort(function(a,b){return a-b;}),lo=num(q.Bas),hi=num(q.Haut),d=num(q.Decimales)||0,u=q.Unite?'\u00a0'+net(q.Unite):'',nom=net(q.Nom);if(lo==null)lo=l[Math.floor(l.length*.04)]||0;if(hi==null)hi=l[Math.floor(l.length*.97)]||1;if(hi===lo)hi=lo+1;
 REG[q.Code]={q:net(q.Phrase)||nom,nom:nom,src:q.Source,d:d,u:u,ap:q.Versant==='Appui'?1:0,lo:q.Inverse?hi:lo,hi:q.Inverse?lo:hi,f:function(r){return val(r,q.Code);},t:function(v){return v==null?nom+' : non disponible':nom+' : '+nb(v,d)+u;},c:function(v){return nb(v,d)+u;}};});
/* repères : un seuil simple, le même partout */
var FAM={},CI={},CMP={'>=':function(a,b){return a>=b;},'<=':function(a,b){return a<=b;},'>':function(a,b){return a>b;},'<':function(a,b){return a<b;}};CMP['≥']=CMP['>='];CMP['≤']=CMP['<='];
function repere(q){var k=q.Indicateur,s=num(q.Seuil),f=CMP[String(q.Compare).trim()]||CMP['>='],c={id:q.Code,f:net(q.Famille)||'Autre',n:net(q.Nom),s:net(q.Regle),ap:q.Versant==='Appui',pr:!!q.Principal,t:function(r){var v=val(r,k);return v!=null&&s!=null&&f(v,s);},d:REG[k]?function(r){return REG[k].t(val(r,k));}:null};FAM[c.f]=c.f;CI[c.id]=c;c.v=R.map(c.t);c.nb=c.v.filter(Boolean).length;return c;}
var TOUS=T.Reperes.filter(function(q){return q.Code&&q.Nom;}).map(repere),COND=TOUS.filter(function(c){return!c.ap;}),AP=TOUS.filter(function(c){return c.ap;});
function ids(l){return l.filter(function(c){return c.pr;}).map(function(c){return c.id;});}
var HUIT=ids(COND),HUITA=ids(AP);
R.forEach(function(r){r.h8=HUIT.filter(function(k){return CI[k].v[r.i];}).length;r.f8=HUITA.filter(function(k){return CI[k].v[r.i];}).length;});
REG.cumul_besoins={q:'plus les difficultés s’additionnent',lo:0,hi:Math.max(2,HUIT.length*.85),f:function(r){return r.h8;},t:function(v){return pl(v,'difficulté')+' sur '+HUIT.length;},c:function(v){return v+' sur '+HUIT.length;}};
REG.cumul_appuis={ap:1,q:'plus la commune réunit de points d’appui',lo:0,hi:Math.max(2,HUITA.length*.95),f:function(r){return r.f8;},t:function(v){return pl(v,'point')+' d’appui sur '+HUITA.length;},c:function(v){return v+' sur '+HUITA.length;}};
/* réponses : à chaque besoin, un ou plusieurs appuis */
var REP={},IDEE={};COND.forEach(function(c){REP[c.id]=T.Reponses.filter(function(q){return q.Besoin===c.id&&CI[q.Appui];}).map(function(q){return[q.Appui,q.Idee||''];});});
T.Croisements.forEach(function(q){IDEE[net(q.Famille_1)+'-'+net(q.Famille_2)]=q.Idee;});
function court(id,r){var g=REG[id],v=g.f(r);return v==null?'':g.c(v,r);}
function hauteur(id){var g=REG[id];return R.map(function(r){var v=g.f(r);return v==null?0:borne((v-g.lo)/(g.hi-g.lo),0,1);});}
