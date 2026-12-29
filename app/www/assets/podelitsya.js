window.__PODEL={nabor:'kz'};

(function(){
  'use strict';
  var C=window.__PODEL||{};
  function go(){
    var f=document.querySelector('footer'); if(!f||document.getElementById('podelitsya'))return;
    if(document.querySelector('main .share a[href*="max.ru/:share"],.share a[href*="t.me/share"]'))return;   
    var L=(document.documentElement.lang||'ru').toLowerCase().slice(0,2); if(L!=='kk'&&L!=='en')L='ru';
    var N=L==='en'?'en':(C.nabor||'kz');
    var T={ru:['Поделиться страницей','Отправьте эту страницу другу или себе на заметку.','Скопировать ссылку','Скопировано','Ещё…','Почта'],
           kk:['Бетпен бөлісу','Осы бетті досыңызға жіберіңіз немесе өзіңізге сақтап қойыңыз.','Сілтемені көшіру','Көшірілді','Тағы…','Пошта'],
           en:['Share this page','Send this page to a friend or save it for yourself.','Copy link','Copied','More…','E-mail']}[L];
    var c=document.querySelector('link[rel="canonical"]'), url=(c&&c.href)||location.href.split('#')[0], u=encodeURIComponent(url),
        t=encodeURIComponent((document.title||'').trim());
    var S='fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"';
    var I={ 
      max:['MAX','#7A5CFF','https://max.ru/:share?text='+u,'<path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linejoin="round" d="M12.2 4.2a7.8 7.8 0 1 1-3.9 14.5c-1.2.9-2.5 1.3-3.4 1.1-.5-.1-.6-.6-.4-1 .5-1 .6-2 .3-3.2A7.8 7.8 0 0 1 12.2 4.2z"/><circle cx="12.2" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2.2"/>'],
      vk:['ВКонтакте','#2B8CFF','https://vk.com/share.php?url='+u,'<path fill="currentColor" d="M12.9 17.6C6.8 17.6 3.3 13.4 3.2 6.4h3.1c.1 5.1 2.3 7.3 4.1 7.7V6.4h2.9v4.4c1.8-.2 3.7-2.2 4.3-4.4h2.9c-.5 2.7-2.5 4.7-3.9 5.5 1.4.7 3.7 2.4 4.5 5.7h-3.2c-.7-2.1-2.4-3.8-4.6-4v4z"/>'],
      tg:['Telegram','#2AABEE','https://t.me/share/url?url='+u,'<path fill="currentColor" d="M20.6 3.6L2.9 10.4c-.9.4-.9 1.6.1 1.9l4.4 1.4 1.7 5.3c.2.7 1.1.9 1.6.4l2.5-2.3 4.6 3.4c.6.4 1.4.1 1.6-.6l3-14.6c.2-.9-.7-1.6-1.6-1.3zM9.6 14.1l-.4 3.5-1.3-4.2 9.3-6.1-7.6 6.8z"/>'],
      ok:['Одно&shy;классники','#FF8A1E','https://connect.ok.ru/offer?url='+u,'<circle cx="12" cy="7.4" r="3.3" fill="none" stroke="currentColor" stroke-width="2.4"/><path '+S.replace('"2"','"2.4"')+' d="M7 13.2c3 2 7 2 10 0M12 15l-3.8 4.6M12 15l3.8 4.6"/>'],
      wa:['WhatsApp','#25D366','https://wa.me/?text='+u,'<path fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.3 20.7l4.4-1.1A8.8 8.8 0 1 0 12 3.2z"/><path fill="currentColor" d="M9.3 7.6c.3-.1.6 0 .7.3l.8 1.8c.1.3 0 .6-.2.8l-.6.6c.6 1.2 1.6 2.2 2.8 2.8l.6-.6c.2-.2.5-.3.8-.2l1.8.8c.3.1.4.4.3.7-.3 1-1.2 1.6-2.2 1.5-3.3-.4-5.9-3-6.3-6.3-.1-1 .5-1.9 1.5-2.2z"/>'],
      fb:['Facebook','#3B8BFF','https://www.facebook.com/sharer/sharer.php?u='+u,'<path fill="currentColor" d="M13.6 21v-7.6h2.5l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2.2H8.1v3h2.5V21z"/>'],
      mail:[T[5],'','mailto:?subject='+t+'&body='+u,'<rect x="3.2" y="5.5" width="17.6" height="13" rx="2.2" '+S+'/><path '+S+' d="M4 7l8 6 8-6"/>'],
      copy:[T[2],'',url,'<path '+S+' d="M10 13.5a4 4 0 0 0 5.7.3l3-3a4 4 0 0 0-5.7-5.7l-1.4 1.4"/><path '+S+' d="M14 10.5a4 4 0 0 0-5.7-.3l-3 3a4 4 0 0 0 5.7 5.7l1.4-1.4"/>'],
      more:[T[4],'',url,'<circle cx="5.5" cy="12" r="2" fill="currentColor"/><circle cx="12" cy="12" r="2" fill="currentColor"/><circle cx="18.5" cy="12" r="2" fill="currentColor"/>']};
    var P={ru:'max vk tg ok mail copy more',kz:'wa tg max vk fb ok mail copy more',en:'fb wa tg mail copy more'}[N].split(' '), h='';
    for(var i=0;i<P.length;i++){ var k=P[i], x=I[k]; if(k==='more'&&!navigator.share)continue;
      h+='<a'+(N==='kz'&&(k==='max'||k==='ok')?' hidden':'')+' data-ps="'+k+'" href="'+x[2].replace(/&/g,'&amp;')+'"'+(/^https?:/.test(x[2])&&k!=='copy'&&k!=='more'?' target="_blank"':'')+' rel="nofollow noopener"'+(k==='copy'||k==='more'?' role="button"':'')+(k==='copy'?' class="cp"':'')+(x[1]?' style="--pc:'+x[1]+'"':'')+'><i><svg viewBox="0 0 24 24" aria-hidden="true">'+x[3]+'</svg></i><span>'+x[0]+'</span></a>'; }
    var st=document.createElement('style');
    st.textContent='.pdl{margin:0 0 18px;max-width:640px;text-align:left}.pdl button{display:inline-flex;align-items:center;gap:9px;min-height:44px;padding:9px 16px;border:1.5px solid;border-color:color-mix(in srgb,currentColor 38%,transparent);border-radius:999px;background:transparent;color:inherit;font-family:inherit;font-size:15px;font-weight:700;line-height:1.2;cursor:pointer}.pdl button:hover,.pdl.on button{background:rgba(128,140,155,.14)}.pdl button svg{width:18px;height:18px;flex:none}.pdl button em{font-style:normal;font-size:11px;opacity:.75;transition:transform .25s}.pdl.on button em{transform:rotate(180deg)}'
      +'.pdl-p{display:grid;grid-template-rows:0fr;opacity:0;visibility:hidden;transition:grid-template-rows .3s ease,opacity .25s ease,visibility 0s linear .3s}.pdl.on .pdl-p{grid-template-rows:1fr;opacity:1;visibility:visible;transition:grid-template-rows .3s ease,opacity .25s ease,visibility 0s}.pdl-p>div{overflow:hidden;min-height:0}.pdl-c{margin-top:10px;padding:12px;border:1px solid;border-color:color-mix(in srgb,currentColor 20%,transparent);border-radius:16px}.pdl-c p{margin:0 4px 8px!important;font-size:14px;line-height:1.4;opacity:.85}'
      +'.pdl-g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 6px}@media(min-width:620px){.pdl-g{grid-template-columns:repeat(3,minmax(0,1fr))}}footer .pdl-g a{display:flex;align-items:center;gap:9px;min-height:50px;margin:0;padding:4px 2px;border:0;border-radius:12px;color:inherit;font-size:15px;font-weight:500;line-height:1.2;text-decoration:none;white-space:normal}footer .pdl-g a[hidden]{display:none}.pdl-g a:hover{background:rgba(128,140,155,.14)}.pdl-g a:focus-visible,.pdl button:focus-visible{outline:2px solid;outline-offset:2px}.pdl-g i{flex:none;display:grid;place-items:center;width:40px;height:40px;border-radius:50%;color:var(--pc,currentColor);background:rgba(128,140,155,.16);background:color-mix(in srgb,var(--pc,currentColor) 16%,transparent)}.pdl-g svg{width:22px;height:22px;display:block}.pdl-g span{min-width:0}.pdl-g a.da i{color:#fff;background:#1F9D55}'
      +'@media(max-width:379px){footer .pdl-g a{gap:6px;padding:4px 0}}'
      +'@media(prefers-reduced-motion:reduce){.pdl-p,.pdl.on .pdl-p,.pdl button em{transition:none}}'+(C.css||'');
    document.head.appendChild(st);
    var d=document.createElement('div'); d.className='pdl'; d.id='podelitsya';
    d.innerHTML='<button type="button" aria-expanded="false" aria-controls="pdlP"><svg viewBox="0 0 24 24" aria-hidden="true" '+S+'><circle cx="18" cy="5" r="2.6"/><circle cx="6" cy="12" r="2.6"/><circle cx="18" cy="19" r="2.6"/><path d="M8.3 10.8l7.4-4.4M8.3 13.2l7.4 4.4"/></svg><span>'+T[0]+'</span><em aria-hidden="true">▾</em></button><div class="pdl-p" id="pdlP" role="group" aria-label="'+T[0]+'"><div><div class="pdl-c"><p>'+T[1]+'</p><div class="pdl-g">'+h+'</div></div></div></div>';
    var po=C.posle&&f.querySelector(C.posle);
    if(po)po.parentNode.insertBefore(d,po.nextSibling);
    else{ var w=f.querySelector('.wrap'), o=document.createElement('div'); o.className=w?w.className:''; o.style.display='block'; o.appendChild(d); f.insertBefore(o,f.firstChild); }
    var b=d.querySelector('button'), p=d.querySelector('.pdl-p');
    var kto=N!=='kz';
    function strana(){ if(kto)return; kto=1; var z=''; try{ z=Intl.DateTimeFormat().resolvedOptions().timeZone||''; }catch(e){}
      if(/^(Europe\/(Moscow|Kaliningrad|Samara|Saratov|Volgograd|Ulyanovsk|Astrakhan|Kirov|Simferopol)|Asia\/(Yekaterinburg|Omsk|Novosibirsk|Barnaul|Tomsk|Novokuznetsk|Krasnoyarsk|Irkutsk|Chita|Yakutsk|Khandyga|Vladivostok|Ust-Nera|Magadan|Sakhalin|Srednekolymsk|Kamchatka|Anadyr))$/.test(z))[['max',0],['ok',0],['wa',1],['fb',1]].forEach(function(x){ var a=d.querySelector('[data-ps="'+x[0]+'"]'); if(a)a.hidden=!!x[1]; }); }
    function set(y){ if(y)strana(); d.classList.toggle('on',y); b.setAttribute('aria-expanded',y?'true':'false');
      if(y)setTimeout(function(){ var r=p.getBoundingClientRect(), z=r.bottom-(innerHeight-(innerWidth<900?(C.niz||120):16)); if(z>0)scrollBy({top:z,behavior:C.tiho?'auto':'smooth'}); },330); }
    b.addEventListener('click',function(){ set(!d.classList.contains('on')); });
    document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&d.classList.contains('on')){ set(false); b.focus(); } });
    document.addEventListener('click',function(e){ if(d.classList.contains('on')&&!d.contains(e.target))set(false); });
    function cp(a){ var s=a.querySelector('span'), z=T[2];
      function da(){ a.classList.add('da'); s.textContent=T[3]; setTimeout(function(){ a.classList.remove('da'); s.textContent=z; },2000); }
      function st(){ var x=document.createElement('textarea'); x.value=url; x.setAttribute('readonly',''); x.style.cssText='position:fixed;top:0;left:0;opacity:0'; document.body.appendChild(x); x.select(); try{ if(document.execCommand('copy'))da(); }catch(e){} document.body.removeChild(x); }
      if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(url).then(da,st); else st(); }
    d.addEventListener('click',function(e){ var a=e.target.closest?e.target.closest('a[data-ps]'):null; if(!a)return; var m=a.getAttribute('data-ps');
      if(m==='copy'){ e.preventDefault(); cp(a); }
      else if(m==='more'){ e.preventDefault(); navigator.share({url:url}).catch(function(){}); }
      if(!C.svoj_uchet||/^(vk|fb|ok|mail|more)$/.test(m))try{ if(typeof window.gtag==='function')window.gtag('event','share',{method:m,content_type:'page',item_id:location.pathname}); }catch(x){}
    });
  }
  function start(){ if(window.requestIdleCallback)requestIdleCallback(go,{timeout:2500}); else setTimeout(go,300); }
  if(document.readyState==='complete')start(); else window.addEventListener('load',start);
})();
