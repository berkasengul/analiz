export function createProductPage(React) {
  const h=React.createElement;
  const copy={
    tr:{home:'Ana sayfa',eyebrow:'BUZLU TÜRK KAHVESİ · 250 ML',tagline:'Köklü bir ritüel. Yeni bir yorum.',intro:'Türk kahvesinin koyu ve yoğun karakteri, soğuk bir yorumla.',facts:[['HACİM','250 ml'],['ŞEKER','Sıfır'],['SERVİS','Soğuk']],expand:'Tam ekran incele',close:'Tam ekrandan çık',film:'Filmi izle',instruction:'Ürünü sağdaki alanda sürükleyerek çevirebilirsiniz.',viewer:'360° ÜRÜN GÖRÜNÜMÜ',hint:'Sürükle ve çevir · Yakınlaştır',views:['Ön','Yan','Arka'],zoomIn:'Yakınlaştır',zoomOut:'Uzaklaştır',reset:'Görünümü sıfırla',loading:'3D görünüm hazırlanıyor',error:'3D görünüm yüklenemedi. Ürün görselini inceleyebilir veya yeniden deneyebilirsiniz.',retry:'Yeniden dene',detailLabel:'01 / DETAYLAR',detailTitle:'Bir kutudan\ndaha fazlası.',detailIntro:'İstanbul’dan izler taşıyan tasarımı her açıdan keşfedin.',tabs:['Tasarım','İçim karakteri','Ürün bilgileri'],designTitle:'İstanbul, her detayında.',designBody:'Nazar boncuğundan İstanbul silüetine, kutunun üzerindeki ayrıntılara yakından bakın.',tasteTitle:'Koyu ve yoğun.',tasteBody:'Türk kahvesinin kendine özgü karakteri, soğuk bir yorumla. Çalkalayın ve soğuk için.',infoTitle:'Kutuyu yakından tanıyın.',infoBody:'250 ml buzlu Türk kahvesi. Ambalaj üzerindeki bilgileri okumak için arka görünümü açın ve yakınlaştırın.',back:'Ambalajın arkasını incele',keyboard:'Ürün modeli. Döndürmek için sol ve sağ okları, yakınlaştırmak için artı ve eksi tuşlarını kullanın.',detailAlt:'Bold Istanbul ambalajındaki nazar boncuğu ve İstanbul çizimi'},
    en:{home:'Home',eyebrow:'ICED TURKISH COFFEE · 250 ML',tagline:'A timeless ritual. A new expression.',intro:'The dark, rich character of Turkish coffee, reimagined cold.',facts:[['VOLUME','250 ml'],['SUGAR','Zero'],['SERVE','Cold']],expand:'Explore in full screen',close:'Exit full screen',film:'Watch the film',instruction:'Drag the product on the right to turn it.',viewer:'360° PRODUCT VIEW',hint:'Drag to rotate · Zoom to explore',views:['Front','Side','Back'],zoomIn:'Zoom in',zoomOut:'Zoom out',reset:'Reset view',loading:'Preparing the 3D view',error:'The 3D view could not load. You can view the product image or try again.',retry:'Try again',detailLabel:'01 / DETAILS',detailTitle:'More than\na can.',detailIntro:'Explore a design inspired by Istanbul, from every angle.',tabs:['Design','Character','Product information'],designTitle:'Istanbul, in every detail.',designBody:'From the evil eye to the city skyline, take a closer look at the artwork on the can.',tasteTitle:'Dark and rich.',tasteBody:'The distinctive character of Turkish coffee, reimagined cold. Shake well and drink cold.',infoTitle:'A closer look at the can.',infoBody:'250 ml of iced Turkish coffee. Open the back view and zoom in to read the packaging.',back:'Explore the back label',keyboard:'Product model. Use left and right arrow keys to rotate, and plus and minus to zoom.',detailAlt:'The evil eye and Istanbul illustration on the Bold Istanbul label'}
  };
  const paths={expand:'M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5',close:'M6 6l12 12M18 6L6 18',play:'M8 5l11 7-11 7z',plus:'M12 5v14M5 12h14',minus:'M5 12h14',reset:'M4 11a8 8 0 1 1 2 6M4 4v7h7',arrow:'M5 19L19 5M6 5h13v13'};
  function Icon({name}){return h('svg',{viewBox:'0 0 24 24',fill:name==='play'?'currentColor':'none',stroke:'currentColor',strokeWidth:1.5,'aria-hidden':true},h('path',{d:paths[name],strokeLinecap:'round',strokeLinejoin:'round'}));}
  return function ProductPage({lang,canTexture,profile}) {
    const t=copy[lang==='en'?'en':'tr'];
    const canvasRef=React.useRef(null),viewerRef=React.useRef(null),api=React.useRef(null),returnFocus=React.useRef(null);
    const [status,setStatus]=React.useState('loading'),[selected,setSelected]=React.useState('front'),[expanded,setExpanded]=React.useState(false),[attempt,setAttempt]=React.useState(0),[tab,setTab]=React.useState(0);
    React.useEffect(()=>{
      const abort=new AbortController();let active=true,controller;
      setStatus('loading');
      import('./viewer.js').then(m=>{
        if(!active)return;
        return m.mount(canvasRef.current,{canTexture,profile,signal:abort.signal,onInteract:()=>active&&setSelected('')});
      }).then(c=>{if(!c)return;if(!active){c.destroy();return;}controller=c;api.current=c;setStatus('ready');setSelected('front');}).catch(error=>{if(active&&error.name!=='AbortError')setStatus('error');});
      return()=>{active=false;abort.abort();controller?.destroy();api.current=null;};
    },[canTexture,profile,attempt]);
    React.useEffect(()=>{
      if(!expanded)return;
      const previous=document.body.style.overflow;document.body.style.overflow='hidden';
      const frame=requestAnimationFrame(()=>viewerRef.current?.querySelector('.pp-fullscreen')?.focus());
      const key=e=>{
        if(e.key==='Escape'){e.preventDefault();setExpanded(false);return;}
        if(e.key!=='Tab')return;
        const focusable=[...viewerRef.current.querySelectorAll('button:not(:disabled),[tabindex="0"]')];
        const first=focusable[0],last=focusable.at(-1);
        if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
        else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
      };
      document.addEventListener('keydown',key);
      return()=>{cancelAnimationFrame(frame);document.body.style.overflow=previous;document.removeEventListener('keydown',key);returnFocus.current?.focus();};
    },[expanded]);
    const full=e=>{if(!expanded)returnFocus.current=e.currentTarget;setExpanded(v=>!v);};
    const view=name=>{api.current?.view(name);setSelected(name);};
    const action=(label,icon,fn,extra={})=>h('button',{type:'button',className:'pp-icon',title:label,'aria-label':label,onClick:fn,...extra},h(Icon,{name:icon}));
    const selectBack=()=>{view('back');viewerRef.current?.scrollIntoView({behavior:'smooth',block:'center'});canvasRef.current?.focus({preventScroll:true});};
    const modelKey=e=>{
      if(['ArrowLeft','ArrowRight','+','=','-','Home'].includes(e.key)){
        e.preventDefault();
        if(e.key==='Home'){api.current?.reset();setSelected('front');}
        else if(e.key==='ArrowLeft'||e.key==='ArrowRight'){api.current?.rotate(e.key==='ArrowLeft'?-Math.PI/12:Math.PI/12);setSelected('');}
        else api.current?.zoom(e.key==='-'?-1:1);
      }
    };
    return h('div',{className:'pp'},
      h('section',{className:'pp-hero','aria-labelledby':'pp-title'},
        h('div',{className:'pp-container'},
          h('nav',{className:'pp-breadcrumb','aria-label':lang==='en'?'Breadcrumb':'Sayfa yolu'},h('a',{href:'#flavors'},t.home),h('span',{'aria-hidden':true},'/'),h('span',null,'Bold Istanbul')),
          h('div',{className:'pp-grid'},
            h('div',{className:'pp-copy'},
              h('p',{className:'pp-eyebrow'},t.eyebrow),
              h('h1',{id:'pp-title'},'Bold ',h('br'),'Istanbul.'),
              h('p',{className:'pp-tagline'},t.tagline),
              h('p',{className:'pp-intro'},t.intro),
              h('dl',{className:'pp-facts'},t.facts.map(([label,value])=>h('div',{key:label},h('dt',null,label),h('dd',null,value)))),
              h('div',{className:'pp-actions'},h('button',{type:'button',className:'pp-button pp-button-primary',onClick:full},t.expand,h(Icon,{name:'expand'})),h('a',{className:'pp-button pp-button-secondary',href:'#/film'},t.film,h(Icon,{name:'play'}))),
              h('p',{className:'pp-instruction'},t.instruction)
            ),
            h('div',{ref:viewerRef,className:`pp-viewer${expanded?' is-expanded':''}`,role:expanded?'dialog':undefined,'aria-modal':expanded?true:undefined,'aria-label':t.viewer,'data-lenis-prevent':''},
              h('div',{className:'pp-viewer-top'},h('p',{className:'pp-eyebrow'},t.viewer),action(expanded?t.close:t.expand,expanded?'close':'expand',full,{className:'pp-icon pp-fullscreen'})),
              h('div',{className:'pp-canvas-wrap'},
                h('div',{ref:canvasRef,className:`pp-canvas${status==='ready'?' is-ready':''}`,tabIndex:0,role:'group','aria-label':t.keyboard,onKeyDown:modelKey}),

                h('div',{className:`pp-status ${status}`,role:'status','aria-live':'polite'},status==='loading'?t.loading:status==='error'?h(React.Fragment,null,t.error,h('button',{type:'button',onClick:()=>setAttempt(v=>v+1)},t.retry)):null)
              ),
              h('p',{className:'pp-viewer-hint'},t.hint),
              h('div',{className:'pp-controls'},
                h('div',{className:'pp-views',role:'group','aria-label':lang==='en'?'View':'Görünüm'},['front','side','back'].map((name,i)=>h('button',{key:name,type:'button',disabled:status!=='ready','aria-pressed':selected===name,onClick:()=>view(name)},t.views[i]))),
                h('span',{className:'pp-control-rule','aria-hidden':true}),
                action(t.zoomOut,'minus',()=>api.current?.zoom(-1),{disabled:status!=='ready'}),
                action(t.zoomIn,'plus',()=>api.current?.zoom(1),{disabled:status!=='ready'}),
                action(t.reset,'reset',()=>{api.current?.reset();setSelected('front');},{disabled:status!=='ready'}),
                action(expanded?t.close:t.expand,expanded?'close':'expand',full)
              )
            )
          )
        )
      ),
      h('section',{className:'pp-details pp-container','aria-labelledby':'pp-details-title'},
        h('div',{className:'pp-detail-copy'},h('p',{className:'pp-eyebrow'},t.detailLabel),h('h2',{id:'pp-details-title'},t.detailTitle.split('\n').map((line,i)=>h(React.Fragment,{key:line},i>0&&h('br'),line))),h('p',null,t.detailIntro)),
        h('div',{className:'pp-detail-body'},
          h('div',{className:'pp-tabs',role:'tablist','aria-label':t.detailLabel},t.tabs.map((label,i)=>h('button',{type:'button',role:'tab',key:label,id:`pp-tab-${i}`,'aria-selected':tab===i,'aria-controls':'pp-tabpanel',tabIndex:tab===i?0:-1,onClick:()=>setTab(i),onKeyDown:e=>{if(['ArrowRight','ArrowLeft','Home','End'].includes(e.key)){e.preventDefault();const next=e.key==='Home'?0:e.key==='End'?2:(i+(e.key==='ArrowRight'?1:2))%3;setTab(next);document.getElementById(`pp-tab-${next}`)?.focus();}}},label))),
          h('div',{id:'pp-tabpanel',className:'pp-tabpanel',role:'tabpanel','aria-labelledby':`pp-tab-${tab}`},h('h3',null,[t.designTitle,t.tasteTitle,t.infoTitle][tab]),h('p',null,[t.designBody,t.tasteBody,t.infoBody][tab]),tab===2&&h(React.Fragment,null,h('button',{className:'pp-text-link',type:'button',onClick:selectBack},t.back,h(Icon,{name:'arrow'}))))
        )
      )
    );
  };
}
