/* Petits outils : sommes, nombres, textes, bulles. */
function som(l,f){var s=0;for(var i=0;i<l.length;i++)s+=f(l[i])||0;return s;}
function med(l){l=l.filter(function(v){return v!=null&&isFinite(v);}).sort(function(a,b){return a-b;});return l.length?(l[(l.length-1)>>1]+l[l.length>>1])/2:null;}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function nb(v,d){if(v==null||!isFinite(v))return'n.d.';return Number(v).toLocaleString('fr-FR',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});}
function typo(s){return String(s==null?'':s).replace(/ ([:;?!»%€])/g,'\u00a0$1').replace(/« /g,'«\u00a0').replace(/(\d) (\d{3})/g,'$1\u202f$2').replace(/'/g,'’');}
function pl(n,s,p){return nb(n)+'\u00a0'+(n>1?(p||s+'s'):s);}
function borne(v,a,b){return v<a?a:v>b?b:v;}
function el(h){var t=document.createElement('template');t.innerHTML=h.trim();return t.content.firstChild;}
function mot(t){var m=$('mot');m.textContent=t;m.classList.add('on');clearTimeout(mot.t);mot.t=setTimeout(function(){m.classList.remove('on');},3600);}
function tip(h,e){var t=$('tip');if(!h){t.style.display='none';return;}t.innerHTML=h;t.style.display='block';var w=t.offsetWidth,hh=t.offsetHeight,x=e.clientX+16,y=e.clientY+16;if(x+w>innerWidth-8)x=e.clientX-w-14;if(y+hh>innerHeight-8)y=e.clientY-hh-12;t.style.left=Math.max(6,x)+'px';t.style.top=Math.max(6,y)+'px';}
var CH=CONT.map(function(ps){return ps.map(function(p){return'M'+p.map(function(q){return q[0]+' '+q[1];}).join('L')+'Z';}).join('');});
function dis(a,b){return Math.hypot(a.x-b.x,a.y-b.y)*KM;}
