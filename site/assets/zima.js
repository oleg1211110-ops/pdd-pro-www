/* Зимнее вступление (Олег 22.12.2026): вьюга → тихий снег → растаял. Поверх страницы, нажатиям не мешает, раз за визит. */
(function(){
var T=12,W,H,K,B=[],hd=document.querySelector('header'),c=document.createElement('canvas'),x=c.getContext('2d'),P=[],V=[],t=0,last=0,raf;
if(!x)return;
var m=(getComputedStyle(document.body).backgroundColor.match(/[\d.]+/g)||[0,0,0]).map(Number),day=m[3]!==0&&(m[0]*3+m[1]*6+m[2])/10>150;
c.setAttribute('aria-hidden','true');c.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:10001;pointer-events:none';
function size(){K=Math.min(devicePixelRatio||1,1.5);W=innerWidth;H=innerHeight;c.width=W*K;c.height=H*K}
function dot(r,a,b){var s=document.createElement('canvas'),g=s.getContext('2d'),q;s.width=s.height=r*2;q=g.createRadialGradient(r,r,0,r,r,r);
 q.addColorStop(0,'rgba('+b+','+a+')');q.addColorStop(.45,'rgba('+b+','+a*.75+')');q.addColorStop(1,'rgba('+b+',0)');g.fillStyle=q;g.fillRect(0,0,r*2,r*2);return s}
function star(r,b){var s=document.createElement('canvas'),g=s.getContext('2d'),i;s.width=s.height=r*2;g.translate(r,r);g.strokeStyle='rgba('+b+',.95)';g.lineWidth=r*.09;g.lineCap='round';
 for(i=0;i<6;i++){g.beginPath();g.moveTo(0,0);g.lineTo(0,-r*.9);[.42,.66].forEach(function(k){g.moveTo(0,-r*k);g.lineTo(r*.24,-r*(k+.2));g.moveTo(0,-r*k);g.lineTo(-r*.24,-r*(k+.2))});g.stroke();g.rotate(Math.PI/3)}return s}
var C=day?'122,158,205':'255,255,255',S=[dot(8,.95,C),dot(16,.8,C),star(28,C)],F=dot(64,.5,day?'160,186,220':'214,228,246'),R=Math.random;
function make(i){var z=R();return{x:R()*W*1.3-W*.3,y:R()*-H*1.1-10,z:z,r:z>.94?7+R()*6:1.3+z*3.6,s:z>.93?2:z>.6?1:0,f:R()*6.3,w:.5+R(),a:R()*6.3,v:R()-.5}}
function start(){size();var n=Math.min(260,Math.max(120,W*H/2500|0)),i;for(i=0;i<=W/7+2;i++)B.push(.55+.45*Math.sin(i*.55+1)*Math.sin(i*.21)+.25*R());for(i=0;i<n;i++)P.push(make(i));for(i=0;i<16;i++)V.push({x:-R()*W*1.8,y:R()*H,r:Math.max(110,W*.2)+R()*W*.32,s:1.1+R()*1.1})}
var t0=-1,sp=document.querySelector('#ms,#aep-splash');
function shut(){if(!sp)return 0;if(!sp.isConnected){sp=null;return 0}var s=getComputedStyle(sp);return s.display!=='none'&&s.visibility!=='hidden'&&+s.opacity>.15}
function step(d){t+=d;var gust=Math.exp(-Math.pow((t-1.9)/1.5,2))+.4*Math.exp(-Math.pow((t-5.6)/1.1,2)),i,p,wind=40+W*1.05*gust+26*Math.sin(t*.7),out=t>T-3?Math.max(0,(T-t)/3):1;
 x.setTransform(K,0,0,K,0,0);x.clearRect(0,0,W,H);
 if(gust>.02)for(i=0;i<V.length;i++){p=V[i];p.x+=W*p.s*d;x.globalAlpha=(day?.55:.42)*Math.min(1,gust);x.save();x.translate(p.x,p.y);x.scale(3.4,.42);x.drawImage(F,-p.r/2,-p.r/2,p.r,p.r);x.restore();if(p.x>W*1.5){p.x=-W*.6;p.y=R()*H}}
 for(i=0;i<P.length;i++){p=P[i];var k=.35+p.z*.9,vx=wind*k*(.45+p.w*.4)+Math.sin(t*p.w*1.6+p.f)*16,vy=(46+120*p.z)*(1+gust*1.5);p.x+=vx*d;p.y+=vy*d;p.a+=p.v*d;
  if(p.y>H+14){if(t<T-2.4){p.y=-12;p.x=R()*W*1.25-W*.25}else continue}if(p.x>W+20){p.x=-18;if(gust>.12&&R()<.75)p.y=R()*H*.95}
  x.globalAlpha=out*(p.s===2?.8:.45+p.z*.5)*Math.min(1,t*2);
  if(gust>.25&&p.s<2){x.save();x.translate(p.x,p.y);x.rotate(Math.atan2(vy,vx));x.scale(1+gust*3.2*k,1);x.drawImage(S[p.s],-p.r,-p.r,p.r*2,p.r*2);x.restore()}
  else if(p.s===2){x.save();x.translate(p.x,p.y);x.rotate(p.a);x.drawImage(S[2],-p.r,-p.r,p.r*2,p.r*2);x.restore()}
  else x.drawImage(S[p.s],p.x-p.r,p.y-p.r,p.r*2,p.r*2)}
 /* пока идёт вступление сайта — шапку снега не кладём: полосы сайта ещё не видно */
 if(hd&&!shut()){if(t0<0)t0=Math.max(1.2,t);var hb=hd.getBoundingClientRect().bottom,g=Math.min(1,Math.max(0,(t-t0)/3.6))*out,h=(W>820?9:7)*g;if(hb>20&&h>.3){x.globalAlpha=1;x.fillStyle='#f4f8ff';x.shadowColor='rgba(60,90,140,.35)';x.shadowBlur=5*K;x.shadowOffsetY=1.5*K;x.beginPath();x.moveTo(-7,hb-1);
  for(i=0;i<B.length;i++)x.lineTo(i*7,hb+h*B[i]*.55);x.lineTo(W+9,hb-1);for(i=B.length-1;i>=0;i--)x.lineTo(i*7,hb-1-h*B[(i+5)%B.length]*.75);x.closePath();x.fill();x.shadowColor='transparent';x.shadowBlur=0;x.shadowOffsetY=0}}
 return t<T}
function loop(n){var d=last?Math.min(.05,(n-last)/1e3):.016;last=n;if(step(d))raf=requestAnimationFrame(loop);else end()}
function end(){cancelAnimationFrame(raf);removeEventListener('resize',size);c.remove()}
start();document.body.appendChild(c);addEventListener('resize',size);
if(window.__zima_test){window.__zima_step=step;return}
raf=requestAnimationFrame(loop)})();
