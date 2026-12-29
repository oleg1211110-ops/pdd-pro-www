/* Зимнее вступление (Олег 22.12.2026): вьюга → тихий снег → растаял. Поверх страницы, нажатиям не мешает, раз за визит.
   28.12: снег рисует отдельный поток (этот же файл как Worker, холст OffscreenCanvas) — страница на нажатия отвечает сразу; вид прежний.
   Браузер не умеет — рисуем по-старому, в самой странице. */
(function(){
var T=12,D=typeof document!=='undefined'?document:0;
/* рисунок: x — холст, W/H/K — окно и плотность, day — светлая страница, hb() — низ верхней полосы (0 — полосы ещё не видно), nov — чистый холст */
function sneg(x,W,H,K,day,hb0,nov){
var B=[],P=[],V=[],t=0,t0=-1,R=Math.random;
function dot(r,a,b){var s=nov(r*2),g=s.getContext('2d'),q=g.createRadialGradient(r,r,0,r,r,r);
 q.addColorStop(0,'rgba('+b+','+a+')');q.addColorStop(.45,'rgba('+b+','+a*.75+')');q.addColorStop(1,'rgba('+b+',0)');g.fillStyle=q;g.fillRect(0,0,r*2,r*2);return s}
function star(r,b){var s=nov(r*2),g=s.getContext('2d'),i;g.translate(r,r);g.strokeStyle='rgba('+b+',.95)';g.lineWidth=r*.09;g.lineCap='round';
 for(i=0;i<6;i++){g.beginPath();g.moveTo(0,0);g.lineTo(0,-r*.9);[.42,.66].forEach(function(k){g.moveTo(0,-r*k);g.lineTo(r*.24,-r*(k+.2));g.moveTo(0,-r*k);g.lineTo(-r*.24,-r*(k+.2))});g.stroke();g.rotate(Math.PI/3)}return s}
var C=day?'122,158,205':'255,255,255',S=[dot(8,.95,C),dot(16,.8,C),star(28,C)],F=dot(64,.5,day?'160,186,220':'214,228,246');
function make(i){var z=R();return{x:R()*W*1.3-W*.3,y:R()*-H*1.1-10,z:z,r:z>.94?7+R()*6:1.3+z*3.6,s:z>.93?2:z>.6?1:0,f:R()*6.3,w:.5+R(),a:R()*6.3,v:R()-.5}}
var n=Math.min(260,Math.max(120,W*H/2500|0)),i;for(i=0;i<=W/7+2;i++)B.push(.55+.45*Math.sin(i*.55+1)*Math.sin(i*.21)+.25*R());for(i=0;i<n;i++)P.push(make(i));for(i=0;i<16;i++)V.push({x:-R()*W*1.8,y:R()*H,r:Math.max(110,W*.2)+R()*W*.32,s:1.1+R()*1.1});
return{size:function(w,h,k){W=w;H=h;K=k},step:function(d){t+=d;var gust=Math.exp(-Math.pow((t-1.9)/1.5,2))+.4*Math.exp(-Math.pow((t-5.6)/1.1,2)),i,p,wind=40+W*1.05*gust+26*Math.sin(t*.7),out=t>T-3?Math.max(0,(T-t)/3):1;
 x.setTransform(K,0,0,K,0,0);x.clearRect(0,0,W,H);
 if(gust>.02)for(i=0;i<V.length;i++){p=V[i];p.x+=W*p.s*d;x.globalAlpha=(day?.55:.42)*Math.min(1,gust);x.save();x.translate(p.x,p.y);x.scale(3.4,.42);x.drawImage(F,-p.r/2,-p.r/2,p.r,p.r);x.restore();if(p.x>W*1.5){p.x=-W*.6;p.y=R()*H}}
 for(i=0;i<P.length;i++){p=P[i];var k=.35+p.z*.9,vx=wind*k*(.45+p.w*.4)+Math.sin(t*p.w*1.6+p.f)*16,vy=(46+120*p.z)*(1+gust*1.5);p.x+=vx*d;p.y+=vy*d;p.a+=p.v*d;
  if(p.y>H+14){if(t<T-2.4){p.y=-12;p.x=R()*W*1.25-W*.25}else continue}if(p.x>W+20){p.x=-18;if(gust>.12&&R()<.75)p.y=R()*H*.95}
  x.globalAlpha=out*(p.s===2?.8:.45+p.z*.5)*Math.min(1,t*2);
  if(gust>.25&&p.s<2){x.save();x.translate(p.x,p.y);x.rotate(Math.atan2(vy,vx));x.scale(1+gust*3.2*k,1);x.drawImage(S[p.s],-p.r,-p.r,p.r*2,p.r*2);x.restore()}
  else if(p.s===2){x.save();x.translate(p.x,p.y);x.rotate(p.a);x.drawImage(S[2],-p.r,-p.r,p.r*2,p.r*2);x.restore()}
  else x.drawImage(S[p.s],p.x-p.r,p.y-p.r,p.r*2,p.r*2)}
 /* пока идёт вступление сайта — шапку снега не кладём: полосы сайта ещё не видно (hb0() меньше нуля) */
 var hb=hb0();
 if(hb>-2){if(t0<0)t0=Math.max(1.2,t);var g=Math.min(1,Math.max(0,(t-t0)/3.6))*out,h=(W>820?9:7)*g;if(hb>20&&h>.3){x.globalAlpha=1;x.fillStyle='#f4f8ff';x.shadowColor='rgba(60,90,140,.35)';x.shadowBlur=5*K;x.shadowOffsetY=1.5*K;x.beginPath();x.moveTo(-7,hb-1);
  for(i=0;i<B.length;i++)x.lineTo(i*7,hb+h*B[i]*.55);x.lineTo(W+9,hb-1);for(i=B.length-1;i>=0;i--)x.lineTo(i*7,hb-1-h*B[(i+5)%B.length]*.75);x.closePath();x.fill();x.shadowColor='transparent';x.shadowBlur=0;x.shadowOffsetY=0}}
 return t<T}}}
/* ходит по кадрам; end — когда растаял */
function hod(s,raf,end){var last=0,id=0,on=1;function loop(n){id=0;var d=last?Math.min(.05,(n-last)/1e3):.016;last=n;if(s.step(d)){if(on)id=raf(loop)}else{on=0;end()}}id=raf(loop);
 return{pauza:function(){on=0},dalshe:function(){if(!on){on=1;if(!id)id=raf(loop)}},stop:function(){on=0}}}

if(!D){                                                                       /* ── отдельный поток ── */
 var s,c,h,hbv=-2,raf=self.requestAnimationFrame?function(f){return requestAnimationFrame(f)}:function(f){return setTimeout(function(){f(performance.now())},16)};
 onmessage=function(e){var m=e.data;
  if(m.c){c=m.c;var x=c.getContext('2d');if(!x)throw 0;hbv=m.hb;s=sneg(x,m.W,m.H,m.K,m.day,function(){return hbv},function(n){return new OffscreenCanvas(n,n)});h=hod(s,raf,function(){postMessage('vse')});return}
  if('hb'in m)hbv=m.hb;if(m.W&&s){c.width=m.W*m.K;c.height=m.H*m.K;s.size(m.W,m.H,m.K)}if('vid'in m&&h)m.vid?h.dalshe():h.pauza()};
 return}

var W,H,K,hd=D.querySelector('header'),sp=D.querySelector('#ms,#aep-splash'),src=(D.currentScript||{}).src;
var m=(getComputedStyle(D.body).backgroundColor.match(/[\d.]+/g)||[0,0,0]).map(Number),day=m[3]!==0&&(m[0]*3+m[1]*6+m[2])/10>150;
function mer(){K=Math.min(devicePixelRatio||1,1.5);W=innerWidth;H=innerHeight}
function holst(){var c=D.createElement('canvas');c.setAttribute('aria-hidden','true');c.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:10001;pointer-events:none';c.width=W*K;c.height=H*K;return c}
function shut(){if(!sp)return 0;if(!sp.isConnected){sp=null;return 0}var s=getComputedStyle(sp);return s.display!=='none'&&s.visibility!=='hidden'&&+s.opacity>.15}
function niz(){return!hd||shut()?-2:Math.max(-1,hd.getBoundingClientRect().bottom)}
function tut(){                                                               /* как раньше, в самой странице */
 mer();var c=holst(),x=c.getContext('2d');if(!x)return;var s=sneg(x,W,H,K,day,niz,function(n){var q=D.createElement('canvas');q.width=q.height=n;return q});
 function sz(){mer();c.width=W*K;c.height=H*K;s.size(W,H,K)}
 D.body.appendChild(c);addEventListener('resize',sz);
 if(window.__zima_test){window.__zima_step=s.step;return}
 hod(s,function(f){return requestAnimationFrame(f)},function(){removeEventListener('resize',sz);c.remove()})}
function potok(){
 mer();var c=holst(),w,o,hb=niz(),zh=0,iv;
 try{w=new Worker(src);o=c.transferControlToOffscreen();w.postMessage({c:o,W:W,H:H,K:K,day:day,hb:hb},[o])}catch(e){if(w)w.terminate();tut();return}
 function pol(){zh=0;var n=niz();if(n!==hb){hb=n;w.postMessage({hb:n})}}
 function sk(){if(!zh){zh=1;requestAnimationFrame(pol)}}
 function sz(){mer();w.postMessage({W:W,H:H,K:K,hb:hb=niz()})}
 function vid(){w.postMessage({vid:D.visibilityState!=='hidden'})}
 function end(){clearInterval(iv);removeEventListener('scroll',sk);removeEventListener('resize',sz);D.removeEventListener('visibilitychange',vid);w.terminate();c.remove()}
 w.onmessage=end;w.onerror=function(){end();tut()};
 D.body.appendChild(c);addEventListener('scroll',sk,{passive:true});addEventListener('resize',sz);D.addEventListener('visibilitychange',vid);
 iv=setInterval(pol,sp?100:400);if(D.visibilityState==='hidden')vid()}
if(!window.__zima_test&&src&&window.Worker&&window.OffscreenCanvas&&HTMLCanvasElement.prototype.transferControlToOffscreen)potok();else tut()})();
