/* ce sur quoi s'appuyer dans une liste de communes : ce qui y est plus présent qu'ailleurs */
function appuis(l,n){if(!l.length)return[];var t=AP.map(function(a){var k=l.filter(function(r){return a.v[r.i];}).length;return{a:a,k:k,q:k/l.length,l:(k/l.length)/(a.nb/R.length)};}).filter(function(z){return z.k;}),h=t.filter(function(z){return z.q>=.4;}).sort(function(x,y){return y.l*Math.sqrt(y.q)-x.l*Math.sqrt(x.q);});t.sort(function(x,y){return y.k-x.k;}).forEach(function(z){if(h.length<3&&h.indexOf(z)<0)h.push(z);});return h.slice(0,n||3);}
function blocAppuis(l){var a=appuis(l);return a.length?'<div class="appui"><h3>Sur quoi s’appuyer</h3><ul>'+a.map(function(z){return'<li><b>'+z.a.n+'</b> '+(z.k===l.length?(l.length>1?'dans toutes ces communes':''):'dans '+nb(z.k)+' sur '+nb(l.length))+'</li>';}).join('')+'</ul></div>':'';}
function txAppuis(l){return appuis(l).map(function(z){return z.a.n+' ('+z.k+' sur '+l.length+')';}).join(', ');}
/* grille du relief */
function Grille(NR,NC){var W=BX[2]-BX[0],H=BX[3]-BX[1],rows=[],s=(NR>40?.6:.74)*Math.sqrt(W*H*.7/Math.max(1,R.length)),bord=Math.min(70,s*1.76),dx=W/NC,dy=H/NR,dg=Math.hypot(dx,dy),M=[],i,j,k;
 var bb=CONT.map(function(ps){return ps.map(function(p){var b=[1e9,1e9,-1e9,-1e9];p.forEach(function(q){b[0]=Math.min(b[0],q[0]);b[1]=Math.min(b[1],q[1]);b[2]=Math.max(b[2],q[0]);b[3]=Math.max(b[3],q[1]);});return b;});});
 function dans(x,y){for(var i=0;i<CONT.length;i++)for(var k=0;k<CONT[i].length;k++){var b=bb[i][k];if(x<b[0]||x>b[2]||y<b[1]||y>b[3])continue;var p=CONT[i][k],c=false;for(var a=0,z=p.length-1;a<p.length;z=a++)if((p[a][1]>y)!==(p[z][1]>y)&&x<(p[z][0]-p[a][0])*(y-p[a][1])/(p[z][1]-p[a][1])+p[a][0])c=!c;if(c)return true;}return false;}
 /* distance au bord du territoire, par double balayage : le relief redescend doucement vers la frontière */
 for(j=0;j<=NR+1;j++){M.push(new Float32Array(NC+3));for(i=0;i<=NC+2;i++)M[j][i]=j>0&&j<=NR&&i>0&&i<=NC+1&&dans(BX[0]+dx*(i-1),BX[1]+dy*(j-.5))?1e6:0;}
 for(j=1;j<=NR;j++)for(i=1;i<=NC+1;i++)if(M[j][i])M[j][i]=Math.min(M[j][i],M[j][i-1]+dx,M[j-1][i]+dy,M[j-1][i-1]+dg,M[j-1][i+1]+dg);
 for(j=NR;j>0;j--)for(i=NC+1;i>0;i--)if(M[j][i])M[j][i]=Math.min(M[j][i],M[j][i+1]+dx,M[j+1][i]+dy,M[j+1][i+1]+dg,M[j+1][i-1]+dg);
 for(j=1;j<=NR;j++){var y=BX[1]+dy*(j-.5),seg=[],cur=null;for(i=1;i<=NC+2;i++){if(M[j][i]){if(!cur)cur=[];var x=BX[0]+dx*(i-1),l=[],t=0;for(k=0;k<R.length;k++){var ex=R[k].x-x,ey=R[k].y-y,d2=ex*ex+ey*ey;if(d2<s*s*7){var w=Math.exp(-d2/(2*s*s));l.push(k,w);t+=w;}}for(k=1;k<l.length;k+=2)l[k]/=t||1;var b=borne((M[j][i]-dx*.8)/bord,0,1);cur.push({x:x,w:l,b:b*(2-b)});}else if(cur){if(cur.length>=(NC>100?6:3))seg.push(cur);cur=null;}}
  rows.push({y:y,seg:seg});}
 return{NR:NR,NC:NC,rows:rows,W:W,H:H};}
function haut(p,h){var v=0;for(var k=0;k<p.w.length;k+=2)v+=h[p.w[k]]*p.w[k+1];return Math.pow(v,1.55)*p.b;}
function rgb(c){c=c.trim();var m=/^#(..)(..)(..)$/.exec(c);return m?[parseInt(m[1],16),parseInt(m[2],16),parseInt(m[3],16)]:[40,53,131];}
function coul(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim();}
var PAL=[],PALS={};function palette(){PALS={b:gamme('--besoin'),a:gamme('--appui')};PAL=PALS.b;}
function meler(p,q,k){return p.map(function(c,i){var u=c.match(/\d+/g),v=q[i].match(/\d+/g);return'rgb('+u.map(function(x,j){return Math.round(+x+(v[j]-x)*k);}).join(',')+')';});}
function gamme(n){var a=rgb(coul('--encre')),b=rgb(coul(n)),f=rgb(coul('--fond')),PAL=[];for(var i=0;i<=14;i++){var t=i/14,u=borne((t-.34)/.4,0,1),c=a.map(function(v,k){return v+(b[k]-v)*u;}),o=.36+.64*Math.min(1,t*1.9);PAL.push('rgb('+c.map(function(v,k){return Math.round(f[k]+(v-f[k])*o);}).join(',')+')');}return PAL;}
function peindre(cv,G,h,opt){opt=opt||{};var dpr=Math.min(2,window.devicePixelRatio||1),w=cv.clientWidth,H=cv.clientHeight;if(!w||!H)return null;if(cv.width!==Math.round(w*dpr)||cv.height!==Math.round(H*dpr)){cv.width=Math.round(w*dpr);cv.height=Math.round(H*dpr);}
 var c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,w,H);
 var mx=opt.mini?4:w*.04+(opt.gauche||0),md=opt.mini?4:Math.max(16,w*.03),sx=(w-mx-md)/G.W,ec=opt.mini?.6:.74,amp=opt.mini?H*.44:Math.min(H*.33,250);
 if(sx*G.H*ec+amp*.8>H*.97){var s2=(H*.97-amp*.8)/(G.H*ec);if(s2<sx){mx+=(sx-s2)*G.W*(opt.mini?.5:.62);sx=s2;}}
 var y0=(H-(sx*G.H*ec+amp*.72))*.42+amp*.72;if(opt.mini)y0=Math.max(amp*.8,y0);
 var X=function(x){return mx+(x-BX[0])*sx;},Y=function(y){return y0+(y-BX[1])*sx*ec;},pas=sx*ec*G.H/G.NR,fond=coul('--fond'),PAL=opt.pal||PALS.b,riv=opt.eau?coul('--texte'):coul('--riviere'),lo=RIV,li=0;
 c.lineJoin='round';c.lineCap='round';
 G.rows.forEach(function(L,j){var by=Y(L.y),hj=opt.h2?null:h;L.seg.forEach(function(S){var n=S.length,ys=new Array(n),ts=new Array(n);for(var i=0;i<n;i++){var t=opt.melange?opt.melange(S[i],j):haut(S[i],hj);ts[i]=t;ys[i]=by-t*amp;}
   c.beginPath();c.moveTo(X(S[0].x),by+pas*1.6);for(i=0;i<n;i++)c.lineTo(X(S[i].x),ys[i]);c.lineTo(X(S[n-1].x),by+pas*1.6);c.closePath();c.fillStyle=fond;c.fill();
   c.lineWidth=opt.mini?.9:1.35;var k0=-1;for(i=1;i<n;i++){var k=Math.round(borne((ts[i]+ts[i-1])*.5*1.12,0,1)*14);if(k!==k0){if(k0>=0)c.stroke();c.beginPath();c.moveTo(X(S[i-1].x),ys[i-1]);c.strokeStyle=PAL[k];k0=k;}c.lineTo(X(S[i].x),ys[i]);}if(k0>=0)c.stroke();});
  if(!opt.mini){var yb=L.y+G.H/G.NR*.5;c.strokeStyle=riv;c.lineWidth=2.6;for(var q=1;q<lo.length;q++){var my=(lo[q][1]+lo[q-1][1])/2;if(my>L.y-G.H/G.NR*.5&&my<=yb){var a1=elev(lo[q-1]),a2=elev(lo[q]);c.beginPath();c.moveTo(X(lo[q-1][0]),Y(lo[q-1][1])-a1*amp);c.lineTo(X(lo[q][0]),Y(lo[q][1])-a2*amp);c.stroke();}}}});
 function elev(p){var j=borne(Math.floor((p[1]-BX[1])/G.H*G.NR),0,G.NR-1),b=0,m=1e9;G.rows[j].seg.forEach(function(S){for(var i=0;i<S.length;i++){var d=Math.abs(S[i].x-p[0]);if(d<m){m=d;b=S[i];}}});return b&&m<Math.max(12,G.W/G.NC*2.2)?(opt.melange?opt.melange(b,j):haut(b,h)):0;}
 return{c:c,X:X,Y:Y,amp:amp,sx:sx,elev:elev,w:w,H:H};}
