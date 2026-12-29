const fs=require('fs'),zlib=require('zlib');const {parseHTML}=require('linkedom');
for (const n of process.argv.slice(2)) {
  const h=zlib.gunzipSync(fs.readFileSync('raw/html/desktop_'+n.padStart(4,'0')+'.delivered.html.gz')).toString();
  const {document}=parseHTML(h);
  const c=document.querySelector('#mw-content-text .mw-parser-output');
  const secs=[...c.querySelectorAll('section[data-mw-section-id]')].filter(s=>s.getAttribute('data-mw-section-id')!=='0');
  let k=0;
  for (const s of secs){ if(s.querySelectorAll('section').length) continue; const cl=s.cloneNode(true); cl.querySelectorAll('.mw-heading,h1,h2,h3,h4,h5,h6,style,script').forEach(e=>e.remove()); const has=(cl.textContent||'').trim()!==''||!!cl.querySelector('img,table,figure,ul,ol'); if(!has){k++; if(k<=4) console.log(n,'EMPTY:',(s.querySelector('h1,h2,h3,h4,h5,h6')||{}).textContent, '| html:', cl.innerHTML.replace(/\s+/g,' ').slice(0,160));}}
  console.log(n,'empty',k);
}
