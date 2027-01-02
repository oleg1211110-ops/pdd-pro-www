(function(){
var T=[["kk-sheber-bar-zherde", "Шебер бар жерде"], ["kk-kakagan-ayaz", "Қақаған аяз"], ["kk-aldar-kose-kruzak", "Алдар Көсе мен Крузак"], ["kk-kamri-men-sagym", "Камри мен Сағым"], ["kk-bumer-temir-tulpar", "Бумер — темір тұлпар"], ["kk-ot-belgileri", "От белгілері"], ["kk-tungi-albasty", "Түнгі Албасты"], ["kk-tyshkan-khan", "Тышқан хан"], ["kk-ush-basty-aydahar", "Айдаһардың үш басы"], ["kk-subaru-men-kozhanasyr", "Субару мен Қожанасыр"]],B='https://help.avtoelektrik-pro.kz/skazaniya/audio/',K='aepMuPdd_kk',d=document,a=null,i=0,mini=null,saveAt=0,st=null;
var PL='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>',PA='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z" fill="currentColor"/></svg>';
try{st=JSON.parse(localStorage.getItem(K)||'null')}catch(e){}
if(st&&(!T[st.i]||Date.now()-(st.at||0)>2*864e5))st=null;
if(st)i=st.i;
function q(s){return d.querySelectorAll(s)}
function fmt(s){s=Math.max(0,Math.floor(s||0));return Math.floor(s/60)+':'+('0'+s%60).slice(-2)}
function on(){return !!(a&&a.src&&!a.paused)}
function save(p){if(!a||!a.src)return;try{localStorage.setItem(K,JSON.stringify({i:i,t:Math.floor(a.currentTime||0),on:p==null?on():p,at:Date.now()}))}catch(e){}}
function meta(){var m=navigator.mediaSession;if(!m||!window.MediaMetadata)return;try{m.metadata=new MediaMetadata({title:T[i][1],artist:'АвтоЭлектрик PRO',album:'Жолға арналған музыка',artwork:[{src:'/assets/icon-512.png',sizes:'512x512',type:'image/png'},{src:'/assets/icon-192.png',sizes:'192x192',type:'image/png'}]})}catch(e){}}
function audio(){if(a)return a;a=new Audio();a.preload='none';
 a.addEventListener('play',ui);a.addEventListener('pause',ui);a.addEventListener('loadedmetadata',ui);
 a.addEventListener('timeupdate',function(){tick();if(Date.now()-saveAt>4000){saveAt=Date.now();save()}});
 a.addEventListener('ended',function(){go(i+1)});
 a.addEventListener('error',function(){var x=q('.mu-tm');for(var k=0;k<x.length;k++)x[k].textContent='Жүктелмеді — қайта басыңыз'});
 var m=navigator.mediaSession;if(m){var h={play:function(){play()},pause:function(){a.pause()},nexttrack:function(){go(i+1)},previoustrack:function(){go(i-1)},seekto:function(e){if(e&&e.seekTime!=null)a.currentTime=e.seekTime}};for(var k in h){try{m.setActionHandler(k,h[k])}catch(e){}}}
 return a}
function load(n,at){audio();i=(n+T.length)%T.length;a.src=B+T[i][0]+'.mp3';
 if(at>0){var f=function(){a.removeEventListener('loadedmetadata',f);try{a.currentTime=at}catch(e){}};a.addEventListener('loadedmetadata',f)}
 meta();ui()}
function play(n,at){if(n!=null&&n!==i)load(n,0);else if(!a||!a.src)load(i,at!=null?at:(st&&st.i===i?st.t:0));
 showMini();var p=a.play();if(p&&p.catch)p.catch(function(){ui()});st=null;save(true)}
function go(n){load(n,0);play()}
function toggle(n){if(n!=null&&n!==i){play(n);return}if(on()){a.pause();save(false)}else play()}
function el(h){var x=d.createElement('div');x.innerHTML=h;return x.firstChild}
function hideMini(){if(mini&&mini.parentNode)mini.parentNode.removeChild(mini);mini=null;d.documentElement.classList.remove('mu-on')}
function showMini(){if(mini&&mini.className.indexOf('mu-res')>-1)hideMini();
 if(!mini){mini=el('<div class="mu-mini" role="region" aria-label="Ойнатқыш: Жолға арналған музыка"><button type="button" class="mu-b" data-mu="toggle"></button><div class="mu-i"><b class="mu-n"></b><span class="mu-s mu-tm"></span></div><button type="button" class="mu-b s" data-mu="next" aria-label="Келесі ән"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 6v12l8.5-6zM16 6h2.2v12H16z" fill="currentColor"/></svg></button><button type="button" class="mu-x" data-mu="close" aria-label="Ойнатқышты жабу">✕</button><span class="mu-bar" data-mu="seek"><i></i></span></div>');d.body.appendChild(mini)}
 d.documentElement.classList.add('mu-on');ui()}
function tick(){if(!a)return;var t=a.currentTime||0,du=isFinite(a.duration)?a.duration:0,s=fmt(t)+(du?' / '+fmt(du):'');
 var x=q('.mu-tm');for(var k=0;k<x.length;k++)x[k].textContent=s;
 if(mini){var b=mini.querySelector('.mu-bar i');if(b)b.style.width=(du?t/du*100:0)+'%'}}
function ui(){var p=on(),nm=T[i][1],k;
 var b=q('[data-mu="toggle"]');for(k=0;k<b.length;k++){b[k].innerHTML=p?PA:PL;b[k].setAttribute('aria-label',(p?'Кідірту: ':'Тыңдау: ')+nm)}
 var n=q('.mu-n');for(k=0;k<n.length;k++)n[k].textContent=nm;
 var c=q('[data-mu-i]');for(k=0;k<c.length;k++){var cur=+c[k].getAttribute('data-mu-i')===i&&p;c[k].classList.toggle('is-on',cur);c[k].setAttribute('aria-pressed',cur?'true':'false');var ic=c[k].querySelector('.mu-pl');if(ic)ic.innerHTML=cur?PA:PL}
 if(a&&a.src)tick()}
function list(){var o=q('[data-mu-list]');for(var k=0;k<o.length;k++){if(o[k].firstChild)continue;var h='';for(var j=0;j<T.length;j++)h+='<li><button type="button" data-mu-i="'+j+'"><span class="mu-pl">'+PL+'</span><span></span></button></li>';o[k].innerHTML=h;var s=o[k].querySelectorAll('button>span+span');for(j=0;j<s.length;j++)s[j].textContent=T[j][1]}ui()}
d.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('[data-mu],[data-mu-i]');if(!t)return;
 if(t.hasAttribute('data-mu-i')){e.preventDefault();toggle(+t.getAttribute('data-mu-i'));return}
 var v=t.getAttribute('data-mu');e.preventDefault();
 if(v==='open'){var nt=d.getElementById('nav-t');if(nt)nt.checked=false;if(on())showMini();else play()}
 else if(v==='toggle')toggle();
 else if(v==='next')go(i+1);
 else if(v==='resume')play(i,st?st.t:0);
 else if(v==='seek'){if(a&&isFinite(a.duration)){var r=t.getBoundingClientRect();a.currentTime=a.duration*Math.min(1,Math.max(0,(e.clientX-r.left)/r.width))}}
 else if(v==='close'){if(a)a.pause();save(false);st=null;try{localStorage.removeItem(K)}catch(x){}hideMini()}});
var dm=q('.mu-more');for(var k=0;k<dm.length;k++)dm[k].addEventListener('toggle',list);
window.addEventListener('pagehide',function(){save()});
d.addEventListener('visibilitychange',function(){if(d.visibilityState==='hidden')save()});
ui();
if(st&&st.t>0){var tm=q('.mu-tm');for(k=0;k<tm.length;k++)tm[k].textContent='Жалғастыру: '+fmt(st.t)}
if(st&&st.on){mini=el('<div class="mu-mini mu-res" role="region" aria-label="Музыканы жалғастыру"><button type="button" class="mu-go" data-mu="resume">▶ Жалғастыру: <b></b> <span></span></button><button type="button" class="mu-x" data-mu="close" aria-label="Ойнатқышты жабу">✕</button></div>');
 mini.querySelector('b').textContent=T[i][1];mini.querySelector('span').textContent=fmt(st.t);d.body.appendChild(mini);d.documentElement.classList.add('mu-on')}
})();
