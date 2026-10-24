// Kutubxona (Library) bridge mock: kitoblar /qabooks/ dan; libParsed — oldindan Java parser bilan tayyorlangan JSON
(function(){
  const sync=(u,h)=>{const x=new XMLHttpRequest();x.open('GET',u,false);if(h)for(const k in h)x.setRequestHeader(k,h[k]);x.overrideMimeType('text/plain; charset=x-user-defined');try{x.send();return x}catch(e){return null}};
  const b64=s=>{let o='';for(let i=0;i<s.length;i++)o+=String.fromCharCode(s.charCodeAt(i)&255);return btoa(o)};
  const name=u=>decodeURIComponent(u.split('/').pop());
  const covers={};window.__read=[];
  Object.assign(window.Native,{
    libPick(){window.__calls.push(['libPick'])}, libPickFolder(){window.__calls.push(['libPickFolder'])}, libFolders:()=>JSON.stringify(window.__folders||[]),
    libRemoveFolder(u){window.__folders=(window.__folders||[]).filter(x=>x!==u)}, libRescan(){window.__calls.push(['libRescan'])},
    libSize(u){const x=new XMLHttpRequest();x.open('HEAD','/qabooks/'+name(u),false);x.send();return +x.getResponseHeader('Content-Length')},
    libRange(u,s,e){const x=sync('/qabooks/'+name(u));if(!x)return '';return b64(x.responseText.slice(s,e))},
    libParse(u,n,req){setTimeout(()=>{const x=sync('/qabooks/'+name(u)+'.json');window.App.onLibParsed(req,x&&x.status===200?'ok':'err',x&&x.status===200?'':'parse fail')},60)},
    libParsed(u){const x=new XMLHttpRequest();x.open('GET','/qabooks/'+name(u)+'.json',false);x.send();return x.responseText},
    libRes:(u,n,p)=>'data:image/svg+xml;base64,'+btoa('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="300"><rect width="200" height="300" fill="#4a8"/></svg>'),
    libCoverGet:(id)=>covers[id]||'', libCoverPut(id,d){covers[id]=d}, libPendingView:()=>'',
    libSaveText(t,txt){return JSON.stringify({id:'tx'+Date.now(),uri:'file:///data/books/t.txt',name:'t.txt',ext:'txt',size:txt.length,mod:Date.now(),folder:''})},
    libDeleteLocal:()=>true, libClearCache(){}, libCacheSize:()=>1234567,
    libHttp(u,req){setTimeout(()=>window.App.onLibHttp(req,'200',window.__opds||'<feed xmlns="http://www.w3.org/2005/Atom"><title>T</title><entry><title>Alice in Wonderland</title><author><name>Lewis Carroll</name></author><link rel="http://opds-spec.org/acquisition" type="application/epub+zip" href="/a.epub"/></entry><entry><title>Popular</title><link rel="subsection" type="application/atom+xml;profile=opds-catalog" href="/pop"/></entry></feed>',u),50)},
    libDownload(u,n,req){setTimeout(()=>window.App.onLibDl(req,'ok',JSON.stringify({id:'dl1',uri:'file:///books/t.epub',name:'t.epub',ext:'epub',size:1960,mod:0,folder:''})),80)},
    readStart(j,l,f){const a=JSON.parse(j);window.__read.push([a.length,l,f]);clearInterval(window.__rdT);let i=f;window.App.onRead('engine','offline');
      window.__rdT=setInterval(()=>{if(i>=a.length){clearInterval(window.__rdT);window.App.onRead('done','');return}window.App.onRead('idx',String(i++))},120)},
    readStop(){clearInterval(window.__rdT)}, uzWarm(){},
  });
})();
