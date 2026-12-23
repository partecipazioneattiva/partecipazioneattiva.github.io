/* Addobbo di Natale del sito: l'Italia disegnata dalle luci dei suoi comuni.
   Si spegne da solo dal 7 gennaio 2027. Per toglierlo prima: rimuovere la riga <script src="js/natale.js">. */
(function(){
  var ora = new Date();
  if(!window.NATALE_PROVA && ora >= new Date(2027,0,7)) return;
  var QUI = document.currentScript ? document.currentScript.src : '';
  var fermo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ORO = '#e9cd8b';

  function stile(){
    var s=document.createElement('style');
    s.textContent=
     '#navbar{border-bottom:1px solid '+ORO+' !important;box-shadow:0 1px 14px rgba(233,205,139,.55)}'+
     '.natale{position:relative;grid-column:1/-1;flex:0 0 auto;width:100vw;margin-left:calc(50% - 50vw);height:740px;margin-bottom:40px;overflow:hidden;'+
       'background:radial-gradient(ellipse 42% 45% at 20% 62%,rgba(150,30,45,.28),transparent 70%),radial-gradient(ellipse 60% 75% at 68% 46%,#1a3060 0%,#0b142c 50%,#04070f 100%);isolation:isolate}'+
     '.natale canvas{position:absolute;inset:0;width:100%;height:100%;display:block}'+
     '.natale-testo{position:absolute;left:max(13vw,calc(50% - 460px));top:50%;transform:translateY(-50%);max-width:470px;pointer-events:none;text-align:left}'+
     '.natale-testo p{margin:0;color:#fff;font:500 21px/1.6 Montserrat,system-ui,sans-serif;text-shadow:0 1px 3px rgba(0,0,0,.9),0 0 18px rgba(4,7,15,.9)}'+
     '.natale-testo .sopra{color:'+ORO+';font-size:12px;letter-spacing:.42em;text-transform:uppercase;margin-bottom:18px}'+
     '.natale-testo .titolo{font:300 clamp(46px,6.4vw,88px)/1.02 "Cormorant Garamond","Hoefler Text",Baskerville,Georgia,serif;margin:0 0 22px;text-shadow:none;filter:drop-shadow(0 2px 6px rgba(0,0,0,.6));'+
       'background:linear-gradient(100deg,#b88f45 0%,#f7e7bd 30%,#d9b56a 50%,#fff6dc 70%,#b88f45 100%);background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:nriflesso 9s linear infinite}'+
     '@keyframes nriflesso{to{background-position:-220% 0}}'+
     '.natale-testo i{display:block;width:64px;height:1px;background:'+ORO+';margin:0 0 22px}'+
     '.natale-nome{position:absolute;pointer-events:none;padding:6px 13px;border:1px solid rgba(233,205,139,.6);border-radius:30px;background:rgba(5,9,20,.85);color:#fbefd0;font:600 13px Montserrat,system-ui,sans-serif;white-space:nowrap;opacity:0;transition:opacity .25s;transform:translate(-50%,-150%)}'+
     '.natale-musica{position:fixed;left:16px;bottom:84px;z-index:9100;box-shadow:0 0 22px rgba(233,205,139,.4);padding:10px 18px;border:1px solid rgba(233,205,139,.6);border-radius:30px;background:rgba(5,9,20,.88);color:'+ORO+';font:600 11px Montserrat,system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;cursor:pointer}'+
     '.natale-musica.in-testata{position:static;width:42px;height:42px;flex:0 0 42px;margin-left:10px;padding:0;box-sizing:border-box;border:2px solid #e8900a;border-radius:50%;background:#fff;color:#9c5b00;box-shadow:none;font-size:18px;letter-spacing:0;display:flex;align-items:center;justify-content:center}'+
     '@media (max-width:800px){.natale-musica.in-testata{margin-left:auto}.natale-musica.in-testata+.pa-cerca-btn{margin-left:8px!important}}'+
     '.natale-scelta{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:100001;box-sizing:border-box;width:max-content;max-width:calc(100vw - 24px);display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px 16px;padding:14px 20px;border:2px solid '+ORO+';border-radius:18px;background:#fff;color:#2b1a00;box-shadow:0 12px 40px rgba(0,0,0,.45);font:500 16px/1.4 Montserrat,system-ui,sans-serif}'+
     '.natale-scelta p{margin:0}.natale-scelta button{cursor:pointer;min-height:44px;padding:10px 20px;border-radius:30px;font:700 15px Montserrat,system-ui,sans-serif}'+
     '.natale-scelta .si{border:0;background:#188038;color:#fff}.natale-scelta .no{border:1px solid #b9b2a5;background:#fff;color:#5a5348}'+
     '.natale-striscia{height:3px;background:linear-gradient(90deg,transparent,'+ORO+',transparent)}'+
     '@media (max-width:800px){.natale{height:800px}.natale-testo{left:24px;right:24px;top:100px;transform:none;text-align:center}'+
       '.natale-testo i{margin:0 auto 14px}.natale-testo .sopra{margin-bottom:10px;font-size:10px}.natale-testo .titolo{margin-bottom:12px}.natale-testo p{font-size:17px;line-height:1.55}.natale-musica{padding:9px 13px}}'+
     '@media (prefers-reduced-motion:reduce){.natale-testo .titolo{animation:none}}';
    document.head.appendChild(s);
  }

  /* Il brano suona una volta sola per visita, con il tasto per zittirlo.
     Se il browser vieta l'avvio da solo, parte al primo tocco o tasto sulla pagina. */
  function musica(){
    var audio=new Audio(window.NATALE_AUDIO || new URL('natale-musica.m4a',QUI).href);
    audio.preload='auto'; audio.volume=.7;
    var memoria={leggi:function(k){ try{ return sessionStorage.getItem(k); }catch(e){ return null; } },
                 scrivi:function(k,v){ try{ sessionStorage.setItem(k,v); }catch(e){} }};
    var b=document.createElement('button'); b.type='button'; b.className='natale-musica'; b.setAttribute('data-pagefind-ignore','');
    document.body.appendChild(b);
    // accanto alla lente di ricerca (che il sito crea dopo: la si aspetta)
    var giri=0;
    (function accanto(){
      var l=[].filter.call(document.querySelectorAll('.pa-cerca-btn'),function(x){ return x.offsetParent; })[0];
      if(l){ b.classList.add('in-testata'); l.parentNode.insertBefore(b,l); }
      else if(giri++<40) setTimeout(accanto,100);
    })();
    function scritta(){
      var suona=!audio.paused;
      b.textContent=!suona?'\u266A':(audio.muted?'\uD83D\uDD07':'\uD83D\uDD0A');
      b.title=!suona?'Ascolta la musica di Natale':(audio.muted?'Riattiva la musica':'Muta');
      b.setAttribute('aria-label',!suona?'Ascolta la musica di Natale':(audio.muted?'Riattiva la musica':'Disattiva la musica'));
    }
    function parti(){ return audio.play().then(function(){ memoria.scrivi('nataleSentita','1'); scritta(); }); }
    b.addEventListener('click',function(){
      if(audio.paused){ audio.muted=false; audio.currentTime=0; parti().catch(function(){}); }
      else { audio.muted=!audio.muted; scritta(); }
    });
    ['play','pause','ended'].forEach(function(e){ audio.addEventListener(e,scritta); });
    var riquadro=null;
    function togli(){ if(riquadro){ riquadro.remove(); riquadro=null; } }
    function scelta(){
      riquadro=document.createElement('div'); riquadro.className='natale-scelta'; riquadro.setAttribute('role','dialog'); riquadro.setAttribute('aria-label','Musica di Natale'); riquadro.setAttribute('data-pagefind-ignore','');
      riquadro.innerHTML='<p>\uD83C\uDF84 <b>Buon Natale!</b> Vuoi la musica?</p><button type="button" class="si">\u266A Sì, avvia</button><button type="button" class="no">No, grazie</button>';
      document.body.appendChild(riquadro);
      riquadro.querySelector('.si').addEventListener('click',function(){ parti().catch(function(){}); togli(); });
      riquadro.querySelector('.no').addEventListener('click',function(){ memoria.scrivi('nataleSentita','1'); togli(); });
    }
    audio.addEventListener('play',togli);
    scritta();
    if(!memoria.leggi('nataleSentita')){
      parti().catch(function(){ scelta(); });
    }
  }

  function luce(rgb,dim){                     // una sola sfera di luce, poi ricopiata
    var c=document.createElement('canvas'); c.width=c.height=dim; var g=c.getContext('2d'), r=dim/2;
    var gr=g.createRadialGradient(r,r,0,r,r,r);
    gr.addColorStop(0,'rgba(255,252,240,1)'); gr.addColorStop(.18,'rgba('+rgb+',.95)'); gr.addColorStop(.45,'rgba('+rgb+',.22)'); gr.addColorStop(1,'rgba('+rgb+',0)');
    g.fillStyle=gr; g.fillRect(0,0,dim,dim); return c;
  }

  /* ---------- addobbi: abete con lucine, palle di vetro, stella ---------- */
  function caso(seme){ return function(){ seme=(seme*16807)%2147483647; return seme/2147483647; }; }
  function nuovaTela(w,h,d){ var c=document.createElement('canvas'); c.width=Math.ceil(w*d); c.height=Math.ceil(h*d); var g=c.getContext('2d'); g.scale(d,d); return [c,g]; }

  function festone(W,tel,d){
    var alto=tel?120:175, t=nuovaTela(W,alto,d), g=t[1], r=caso(11), lampade=[], ganci=[];
    var n=tel?2:4, L=W/n, giu=tel?30:52, spess=tel?17:26;
    var verdi=['#0d2a1c','#123824','#1a4a2e','#245c39','#316e45','#47855a'];
    function y(x){ var u=(x%L)/L; return (tel?6:10)+Math.sin(Math.PI*u)*giu; }
    g.lineCap='round';
    for(var strato=0;strato<3;strato++){
      for(var x=-10;x<W+10;x+=(tel?3.4:2.8)){
        var cy=y((x+W)%W)+(r()-.5)*spess*.5;
        for(var k=0;k<5;k++){
          var verso=r()<.5?1:-1, ang=verso*(.35+r()*1.15)+(r()<.5?0:Math.PI), l=(tel?9:13)+r()*(tel?11:18);
          var sx=x+(r()-.5)*10, sy=cy+(r()-.5)*spess*.6;
          g.strokeStyle=verdi[Math.min(5,strato*2+(r()*2|0))]; g.lineWidth=.8+r()*.9;
          g.beginPath(); g.moveTo(sx,sy); g.quadraticCurveTo(sx+Math.cos(ang)*l*.5,sy+Math.sin(ang)*l*.5+2,sx+Math.cos(ang)*l,sy+Math.sin(ang)*l+3); g.stroke();
          if(strato===2 && r()<.05){ g.strokeStyle='rgba(235,240,250,.75)'; g.lineWidth=1; g.beginPath(); g.moveTo(sx+Math.cos(ang)*l*.65,sy+Math.sin(ang)*l*.65+2); g.lineTo(sx+Math.cos(ang)*l,sy+Math.sin(ang)*l+3); g.stroke(); }
        }
      }
    }
    for(var b=12;b<W;b+=(tel?31:42)) lampade.push({x:b+(r()-.5)*14,y:y(b)+(r()-.3)*spess,f:r()*6.28,v:.7+r()*1.6,d:(tel?17:25)+r()*8});
    for(var i=0;i<=n;i++){
      var bx=i*L, by=y(0.001)+4, gr=g.createLinearGradient(bx-24,by-14,bx+24,by+34);
      gr.addColorStop(0,'#f6e2a8'); gr.addColorStop(.45,'#b98d3c'); gr.addColorStop(1,'#6e4f1c'); g.fillStyle=gr;
      var k2=tel?.7:1;
      g.save(); g.translate(bx,by); g.scale(k2,k2);
      g.beginPath(); g.moveTo(0,0); g.bezierCurveTo(-34,-22,-40,14,-3,5); g.bezierCurveTo(-8,20,-16,34,-20,46); g.lineTo(-9,41); g.lineTo(-4,49); g.bezierCurveTo(-2,30,0,16,2,8);
      g.bezierCurveTo(5,22,10,36,8,47); g.lineTo(15,40); g.lineTo(23,43); g.bezierCurveTo(15,28,10,16,4,5); g.bezierCurveTo(40,14,34,-22,0,0); g.fill();
      g.beginPath(); g.ellipse(0,3,6,7,0,0,6.29); g.fill(); g.restore();
    }
    return {tela:t[0],alto:alto,lampade:lampade,y:y};
  }

  function palla(rag,tinta,d){                // vetro soffiato: ombra, riflessi, cappuccio d'oro
    var lato=rag*2+30, t=nuovaTela(lato,lato+14,d), g=t[1], cx=lato/2, cy=rag+24;
    var alone=g.createRadialGradient(cx,cy,rag*.7,cx,cy,rag+14); alone.addColorStop(0,'rgba('+tinta.alone+',.35)'); alone.addColorStop(1,'rgba('+tinta.alone+',0)');
    g.fillStyle=alone; g.fillRect(0,0,lato,lato+14);
    var corpo=g.createRadialGradient(cx-rag*.35,cy-rag*.4,rag*.05,cx,cy,rag);
    corpo.addColorStop(0,tinta.a); corpo.addColorStop(.45,tinta.b); corpo.addColorStop(.88,tinta.c); corpo.addColorStop(1,tinta.b);
    g.fillStyle=corpo; g.beginPath(); g.arc(cx,cy,rag,0,6.29); g.fill();
    g.save(); g.clip();
    g.strokeStyle='rgba(255,228,165,.75)'; g.lineWidth=1.1;
    [-.12,.2].forEach(function(q){ g.beginPath(); g.ellipse(cx,cy+rag*q-rag*.25,rag*1.05,rag*.3,0,.1,Math.PI-.1); g.stroke(); });
    var r=caso(rag*13); g.fillStyle='rgba(255,236,190,.85)';
    for(var i=0;i<46;i++){ g.beginPath(); g.arc(cx+(r()-.5)*rag*2,cy-rag*.08+(r()-.5)*rag*.32,r()*1.1,0,6.29); g.fill(); }
    var sotto=g.createRadialGradient(cx+rag*.2,cy+rag*.85,0,cx+rag*.2,cy+rag*.85,rag*.8); sotto.addColorStop(0,'rgba(255,214,150,.55)'); sotto.addColorStop(1,'rgba(255,214,150,0)');
    g.fillStyle=sotto; g.fillRect(0,0,lato,lato+14); g.restore();
    g.save(); g.translate(cx-rag*.42,cy-rag*.45); g.rotate(-.7); g.fillStyle='rgba(255,255,255,.75)'; g.beginPath(); g.ellipse(0,0,rag*.26,rag*.14,0,0,6.29); g.fill(); g.restore();
    g.fillStyle='rgba(255,255,255,.9)'; g.beginPath(); g.arc(cx-rag*.12,cy-rag*.6,rag*.05,0,6.29); g.fill();
    var oro=g.createLinearGradient(cx-9,0,cx+9,0); oro.addColorStop(0,'#7a5a22'); oro.addColorStop(.4,'#fbeab4'); oro.addColorStop(1,'#8d6a2a');
    g.fillStyle=oro; g.fillRect(cx-rag*.2,cy-rag-8,rag*.4,10);
    g.strokeStyle=oro; g.lineWidth=2; g.beginPath(); g.arc(cx,cy-rag-12,4,0,6.29); g.stroke();
    return {tela:t[0],w:lato,h:lato+14,sopra:cy-rag-16};
  }

  var ROSSO={a:'#ff8d8d',b:'#a50f26',c:'#3c0510',alone:'255,60,80'}, DORO={a:'#fff3c8',b:'#c2963f',c:'#5b3f10',alone:'255,205,110'},
      PERLA={a:'#ffffff',b:'#a9b8d6',c:'#3c4a6e',alone:'170,195,255'};

  function scintilla(g,x,y,r,a){             // bagliore a stella
    if(a<=0) return; g.globalAlpha=a;
    [[r,r*.055],[r*.055,r],[r*.45,r*.045],[r*.045,r*.45]].forEach(function(q,i){
      g.save(); g.translate(x,y); if(i>1) g.rotate(Math.PI/4);
      var gr=g.createRadialGradient(0,0,0,0,0,1); gr.addColorStop(0,'rgba(255,250,230,1)'); gr.addColorStop(1,'rgba(255,215,130,0)');
      g.scale(q[0],q[1]); g.fillStyle=gr; g.beginPath(); g.arc(0,0,1,0,6.29); g.fill(); g.restore(); });
  }

  function italia(scena,comuni){
    var cv=scena.querySelector('canvas'), g=cv.getContext('2d'), nome=scena.querySelector('.natale-nome');
    var oro=luce('240,196,110',32), chiaro=luce('255,232,180',32), neveL=luce('190,210,255',32);
    var W,H,punti=[],fiocchi=[],inizio=null,scelto=null,visibile=true,abete,palle=[],stella,scintille=[];
    function misura(){
      var d=Math.min(devicePixelRatio||1,2); W=scena.clientWidth; H=scena.clientHeight;
      cv.width=W*d; cv.height=H*d; g.setTransform(d,0,0,d,0,0);
      var tel=W<=800, k=Math.cos(42*Math.PI/180);
      var alto=tel?330:105, basso=tel?58:24;
      var h=H-alto-basso, w=h*(11.95*k)/11.65;
      if(w>W*(tel?.94:.5)){ w=W*(tel?.94:.5); h=w*11.65/(11.95*k); }
      var x0=tel?(W-w)/2:Math.min(W*.73,W/2+290)-w/2, y0=alto+(H-alto-basso-h)/2;
      punti=comuni.map(function(c,i){
        var x=x0+(c[4]-6.6)/11.95*w, y=y0+(47.1-c[3])/11.65*h, s=(i*9301+49297)%233280/233280, t=(i*4273+1013)%9973/9973;
        return {x:x,y:y,sx:x+(s-.5)*260,sy:-40-t*H,rit:(47.1-c[3])/11.65*1.1+s*.5,fase:s*6.28,v:.6+t*1.7,d:(tel?3.6:4.6)+(t>.985?5:s*2),c:t>.8?chiaro:oro,n:c[0],p:c[1]};
      });
      abete=festone(W,tel,d);
      var R=tel?.6:1, m=caso(5);
      var dove=tel?[[.06,130,22,ROSSO],[.93,160,24,DORO],[.84,62,16,PERLA]]
                  :[[.035,190,40,ROSSO],[.085,52,24,DORO],[.47,66,24,PERLA],[.53,120,32,ROSSO],[.905,270,46,DORO],[.955,150,30,ROSSO],[.865,100,22,PERLA]];
      palle=dove.map(function(q,i){ var x=q[0]*W; return {x:x,y:abete.y(x)+6,filo:q[1],s:palla(q[2],q[3],d),f:i*1.7,v:.55+m()*.35}; });
      stella={x:x0+w*.86,y:y0+h*.1,r:tel?34:62,da:[W+80,-40]};
      scintille=[]; for(var z2=0;z2<(tel?10:22);z2++) scintille.push({x:(tel?m():.5+m()*.5)*W,y:(tel?.55+m()*.45:m())*H,f:m()*6.28,v:.6+m(),r:5+m()*11});
      fiocchi=[]; for(var i=0;i<(tel?55:110);i++){ var z=Math.random(); fiocchi.push([Math.random()*W,Math.random()*H,z*z*z*26+2,.12+z*.5,Math.random()*6.28,z>.82?.12:.35]); }
    }
    function disegna(ms){
      if(inizio===null) inizio=ms;
      var t=fermo?99:(ms-inizio)/1000;
      g.globalCompositeOperation='source-over'; g.clearRect(0,0,W,H);
      g.globalCompositeOperation='lighter';
      var onda=((t-4)%7)/3.2;                         // un'onda di luce da Nord a Sud
      for(var i=0;i<punti.length;i++){
        var p=punti[i], a=Math.min(1,Math.max(0,(t-p.rit)/1.7)), e=1-Math.pow(1-a,3);
        if(!a) continue;
        var x=p.sx+(p.x-p.sx)*e, y=p.sy+(p.y-p.sy)*e, d=p.d, luc=.5+.28*Math.sin(t*p.v+p.fase);
        if(t>4 && onda<1){ var dist=Math.abs(p.y/H-onda); if(dist<.07){ var f=1-dist/.07; luc+=f*.5; d*=1+f*.5; } }
        g.globalAlpha=Math.min(1,luc*a); g.drawImage(p.c,x-d/2,y-d/2,d,d);
      }
      for(var j=0;j<fiocchi.length;j++){
        var f=fiocchi[j];
        if(!fermo){ f[1]+=f[3]; f[4]+=.008; f[0]+=Math.sin(f[4])*.25; if(f[1]>H+20){ f[1]=-20; f[0]=Math.random()*W; } }
        g.globalAlpha=f[5]; g.drawImage(neveL,f[0]-f[2]/2,f[1]-f[2]/2,f[2],f[2]);
      }
      // stella cometa: arriva, lascia la scia e resta a brillare
      var c=Math.min(1,Math.max(0,(t-1.4)/2.4)), ec=1-Math.pow(1-c,3);
      if(c>0){
        var sx=stella.da[0]+(stella.x-stella.da[0])*ec, sy=stella.da[1]+(stella.y-stella.da[1])*ec-Math.sin(Math.PI*ec)*40;
        var coda=stella.r*2.6, sm=caso(77);
        for(var k=0;k<90;k++){ var u=sm(), sp=(sm()-.5)*26*u, dd=2+(1-u)*7;
          g.globalAlpha=(1-u)*(.35+.45*Math.abs(Math.sin(t*2+k))); g.drawImage(oro,sx+u*coda+sp*.3-dd/2,sy-u*coda*.42+sp-dd/2,dd,dd); }
        g.globalAlpha=.55; g.drawImage(chiaro,sx-stella.r,sy-stella.r,stella.r*2,stella.r*2);
        scintilla(g,sx,sy,stella.r*(1+.12*Math.sin(t*2.2)),c);
      }
      for(var q=0;q<scintille.length;q++){ var s1=scintille[q]; scintilla(g,s1.x,s1.y,s1.r,Math.pow(Math.max(0,Math.sin(t*s1.v+s1.f)),8)*.9); }
      // palle di vetro appese, che oscillano piano
      g.globalCompositeOperation='source-over'; g.globalAlpha=1;
      for(var b=0;b<palle.length;b++){
        var pa=palle[b], ang=fermo?0:Math.sin(t*pa.v+pa.f)*.045;
        g.save(); g.translate(pa.x,pa.y); g.rotate(ang);
        g.strokeStyle='rgba(233,205,139,.7)'; g.lineWidth=1; g.beginPath(); g.moveTo(0,0); g.lineTo(0,pa.filo); g.stroke();
        g.drawImage(pa.s.tela,-pa.s.w/2,pa.filo-pa.s.sopra,pa.s.w,pa.s.h); g.restore();
      }
      // abete e lucine calde
      g.drawImage(abete.tela,0,0,W,abete.alto);
      g.globalCompositeOperation='lighter';
      for(var l=0;l<abete.lampade.length;l++){ var la=abete.lampade[l], acc=.7+.3*Math.sin(t*la.v+la.f);
        g.globalAlpha=acc; g.drawImage(oro,la.x-la.d/2,la.y-la.d/2,la.d,la.d); g.drawImage(chiaro,la.x-4,la.y-4,8,8); }
      if(scelto){ g.globalAlpha=1; g.drawImage(chiaro,scelto.x-15,scelto.y-15,30,30); }
      g.globalAlpha=1;
      if(!fermo && visibile) requestAnimationFrame(disegna);
    }
    function cerca(ev){
      var r=cv.getBoundingClientRect(), x=ev.clientX-r.left, y=ev.clientY-r.top, m=144, q=null;
      for(var i=0;i<punti.length;i++){ var dx=punti[i].x-x, dy=punti[i].y-y, d=dx*dx+dy*dy; if(d<m){ m=d; q=punti[i]; } }
      scelto=q; nome.style.opacity=q?1:0;
      if(q){ nome.textContent=q.n+' ('+q.p+')'; nome.style.left=q.x+'px'; nome.style.top=q.y+'px'; }
      if(fermo) requestAnimationFrame(disegna);
    }
    cv.addEventListener('pointermove',cerca); cv.addEventListener('pointerdown',cerca);
    misura(); addEventListener('resize',function(){ misura(); if(fermo) requestAnimationFrame(disegna); });
    new IntersectionObserver(function(v){ var prima=visibile; visibile=v[0].isIntersecting; if(visibile&&!prima) requestAnimationFrame(disegna); }).observe(scena);
    requestAnimationFrame(disegna);
  }

  function avvia(){
    stile(); musica();
    var h1=document.querySelector('h1'), casa=window.NATALE_PROVA||/^\/(index\.html)?$/.test(location.pathname);
    var hero=h1&&(h1.closest('section,header,.hero')||h1.parentElement);
    if(!casa||!hero){                              // nelle altre pagine solo il filo d'oro
      var nav=document.getElementById('navbar'); if(nav){ var f=document.createElement('div'); f.className='natale-striscia'; nav.appendChild(f); }
      return;
    }
    var box=h1; while(box.parentElement!==hero) box=box.parentElement;
    hero.style.setProperty('background','linear-gradient(180deg,#04070f,#0b1530)','important');
    hero.style.paddingTop='0';
    var s=document.createElement('div'); s.className='natale'; s.setAttribute('data-pagefind-ignore','');
    s.innerHTML='<canvas role="img" aria-label="L\'Italia disegnata dalle luci dei suoi comuni"></canvas>'+
      '<div class="natale-testo"><p class="sopra">Natale 2026</p><p class="titolo">Buon Natale Italia</p><i></i>'+
      '<p>Ogni luce è un comune. Da Nord a Sud, un augurio a chi ogni giorno sceglie di partecipare.</p></div><span class="natale-nome"></span>';
    hero.insertBefore(s,box);
    function via(d){ italia(s,d); }
    if(window.NATALE_COMUNI) via(window.NATALE_COMUNI);
    else fetch(new URL('../dati/comuni.json',QUI)).then(function(r){ return r.json(); }).then(via).catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',avvia); else avvia();
})();
