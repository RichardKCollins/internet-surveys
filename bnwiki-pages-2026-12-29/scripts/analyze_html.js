// analyze_html.js - internal HTML analysis of saved Wikipedia pages (plain Node.js + linkedom DOM parser).
// Usage: node scripts/analyze_html.js <manifest.tsv> <out.tsv>
// manifest columns: sample_rank, page_id, title, mode, html_file (path relative to cwd, gzip)
// License: MIT. Prepared by Grok Bot for Richard Collins, The Internet Foundation.
const fs = require('fs');
const zlib = require('zlib');
const { parseHTML } = require('linkedom');

const COLS = ['sample_rank','page_id','title','mode','html_bytes','doctype','html_lang','html_dir','generator',
 'elements','max_dom_depth','distinct_tags','top_tags',
 'script_tags','script_inline','script_external','script_inline_bytes','script_json_ld',
 'link_stylesheets','style_blocks','templatestyles_blocks','style_attributes','style_attribute_bytes',
 'content_bytes','content_elements','content_text_chars',
 'images_all','images_content','images_missing_alt','images_empty_alt','content_images_latin_alt','autologin_pixels','image_hosts',
 'tables','tables_content','tables_without_th','infoboxes','references','reflist_present',
 'links_all','links_content','internal_links','internal_links_distinct','red_links','red_links_distinct','red_category_links',
 'external_links','external_links_http','external_links_https','external_domains','external_domain_list',
 'interlanguage_links','categories_visible','categories_hidden','hidden_category_list',
 'ambox','cmbox','tmbox','ombox','imbox','fmbox','maintenance_boxes','maintenance_box_classes','stub_box',
 'headings','h2','h3','heading_level_skips','empty_sections','duplicate_ids','duplicate_id_examples',
 'elements_with_lang','elements_with_dir',
 'letters_total','letters_bengali','letters_latin','latin_letter_share','body_letters','body_latin_letters','body_latin_share','body_latin_words','bengali_digits','ascii_digits_in_text',
 'zwj','zwnj','nbsp','replacement_chars','mojibake_hits','control_chars','private_use_chars',
 'links_text_here','links_empty_text','deprecated_tags','obsolete_attrs','inline_event_handlers','iframes','forms_content',
 'cite_errors','error_messages','cs1_errors','cs1_maintenance','content_lang_en','content_dir_rtl','noscript_pixels','toc_items','edit_section_links','coord','navboxes','hatnotes','short_description'];

const clean = s => String(s == null ? '' : s).replace(/[\t\r\n]/g, ' ');
function classes(el) { return (el.getAttribute('class') || '').split(/\s+/).filter(Boolean); }
function hasClass(el, c) { return classes(el).includes(c); }

function analyze(html) {
  const o = {};
  o.html_bytes = Buffer.byteLength(html);
  const dm = html.match(/^\s*<!DOCTYPE[^>]*>/i); o.doctype = dm ? dm[0].trim() : '';
  const { document } = parseHTML(html);
  const root = document.documentElement;
  o.html_lang = root.getAttribute('lang') || '';
  o.html_dir = root.getAttribute('dir') || '';
  const gen = document.querySelector('meta[name="generator"]'); o.generator = gen ? gen.getAttribute('content') : '';
  const all = [...document.querySelectorAll('*')];
  o.elements = all.length;
  const hist = {};
  let maxDepth = 0;
  const depth = new Map(); depth.set(root, 1);
  for (const el of all) {
    const t = el.tagName.toLowerCase(); hist[t] = (hist[t] || 0) + 1;
    const d = el === root ? 1 : (depth.get(el.parentElement) || 0) + 1;
    depth.set(el, d); if (d > maxDepth) maxDepth = d;
  }
  o.max_dom_depth = maxDepth;
  o.distinct_tags = Object.keys(hist).length;
  o.top_tags = Object.entries(hist).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, v]) => k + ':' + v).join(' ');
  const scripts = [...document.querySelectorAll('script')];
  o.script_tags = scripts.length;
  o.script_external = scripts.filter(s => s.hasAttribute('src')).length;
  o.script_json_ld = scripts.filter(s => (s.getAttribute('type') || '') === 'application/ld+json').length;
  const inline = scripts.filter(s => !s.hasAttribute('src') && (s.getAttribute('type') || '').indexOf('json') < 0);
  o.script_inline = inline.length;
  o.script_inline_bytes = inline.reduce((a, s) => a + Buffer.byteLength(s.textContent || ''), 0);
  o.link_stylesheets = document.querySelectorAll('link[rel~="stylesheet"]').length;
  const styles = [...document.querySelectorAll('style')];
  o.style_blocks = styles.length;
  o.templatestyles_blocks = styles.filter(s => (s.getAttribute('data-mw-deduplicate') || '').startsWith('TemplateStyles')).length;
  const styled = [...document.querySelectorAll('[style]')];
  o.style_attributes = styled.length;
  o.style_attribute_bytes = styled.reduce((a, s) => a + Buffer.byteLength(s.getAttribute('style') || ''), 0);

  const content = document.querySelector('#mw-content-text .mw-parser-output') || document.querySelector('#mw-content-text') || document.querySelector('#content .mw-parser-output');
  o.content_bytes = content ? Buffer.byteLength(content.innerHTML) : 0;
  const cel = content ? [...content.querySelectorAll('*')] : [];
  o.content_elements = cel.length;
  // text of content excluding style/script
  let text = '';
  if (content) {
    const clone = content.cloneNode(true);
    clone.querySelectorAll('style,script,.mw-editsection,sup.reference .mw-cite-backlink').forEach(e => e.remove());
    text = clone.textContent || '';
  }
  o.content_text_chars = text.length;

  const imgs = [...document.querySelectorAll('img')];
  o.images_all = imgs.length;
  const cimgs = content ? [...content.querySelectorAll('img')] : [];
  o.images_content = cimgs.length;
  const pixel = i => /Special:CentralAutoLogin/.test(i.getAttribute('src') || '');
  o.autologin_pixels = cimgs.filter(pixel).length;
  const realImgs = cimgs.filter(i => !pixel(i));
  o.images_content = realImgs.length;
  o.images_missing_alt = realImgs.filter(i => !i.hasAttribute('alt')).length;
  o.images_empty_alt = realImgs.filter(i => i.hasAttribute('alt') && i.getAttribute('alt').trim() === '').length;
  o.content_images_latin_alt = realImgs.filter(i => /[A-Za-z]/.test(i.getAttribute('alt') || '') && !/[\u0980-\u09FF]/.test(i.getAttribute('alt') || '')).length;
  const ih = new Set();
  for (const i of imgs) { const s = i.getAttribute('src') || ''; try { ih.add(new URL(s, 'https://bn.wikipedia.org/').host); } catch (e) {} }
  o.image_hosts = [...ih].sort().join(' ');

  o.tables = document.querySelectorAll('table').length;
  const ctables = content ? [...content.querySelectorAll('table')] : [];
  o.tables_content = ctables.length;
  o.tables_without_th = ctables.filter(t => !t.querySelector('th')).length;
  o.infoboxes = content ? [...content.querySelectorAll('table')].filter(t => classes(t).includes('infobox')).length : 0;
  o.references = content ? content.querySelectorAll('li[id^="cite_note"]').length : 0;
  o.reflist_present = content && content.querySelector('.mw-references-wrap, ol.references, .references') ? 1 : 0;

  const links = [...document.querySelectorAll('a[href]')];
  o.links_all = links.length;
  const clinks = content ? [...content.querySelectorAll('a[href]')] : [];
  o.links_content = clinks.length;
  const internal = [], red = new Set(), internalSet = new Set();
  let redCat = 0, ext = 0, extHttp = 0, extHttps = 0;
  const extDomains = new Map();
  for (const a of clinks) {
    const href = a.getAttribute('href') || '';
    const isRed = hasClass(a, 'new');
    let isInternal = href.startsWith('/wiki/') || href.startsWith('/w/index.php?title=') || href.startsWith('./');
    if (!isInternal && /^https?:\/\/bn\.wikipedia\.org\/(wiki|w\/index\.php)/.test(href)) isInternal = true;
    if (href.startsWith('#')) isInternal = false;
    if (isRed) {
      if (/title=|\/wiki\//.test(href) && decodeURIComponent(href).match(/(বিষয়শ্রেণী|Category):/)) redCat++;
      red.add(href);
    }
    if (isInternal && !hasClass(a, 'external')) { internal.push(a); if (!isRed) internalSet.add(href.split('#')[0]); }
    if (/^https?:\/\//i.test(href) || href.startsWith('//')) {
      // external if not same-site internal
      let u; try { u = new URL(href, 'https://bn.wikipedia.org/'); } catch (e) { continue; }
      if (hasClass(a, 'external') || !/(^|\.)wikipedia\.org$/.test(u.host)) {
        ext++;
        if (u.protocol === 'http:') extHttp++; else if (u.protocol === 'https:') extHttps++;
        extDomains.set(u.host, (extDomains.get(u.host) || 0) + 1);
      }
    }
  }
  o.internal_links = internal.length;
  o.internal_links_distinct = internalSet.size;
  o.red_links = clinks.filter(a => hasClass(a, 'new')).length;
  o.red_links_distinct = red.size;
  o.red_category_links = [...document.querySelectorAll('#catlinks a.new')].length;
  o.external_links = ext; o.external_links_http = extHttp; o.external_links_https = extHttps;
  o.external_domains = extDomains.size;
  o.external_domain_list = [...extDomains.entries()].sort((a, b) => b[1] - a[1]).slice(0, 15).map(([k, v]) => k + ':' + v).join(' ');
  o.interlanguage_links = document.querySelectorAll('li.interlanguage-link').length;
  const norm = document.querySelector('#mw-normal-catlinks');
  o.categories_visible = norm ? norm.querySelectorAll('li').length : 0;
  const hid = document.querySelector('#mw-hidden-catlinks');
  const hidItems = hid ? [...hid.querySelectorAll('li')].map(li => li.textContent.trim()) : [];
  o.categories_hidden = hidItems.length;
  o.hidden_category_list = hidItems.join(' | ');

  const boxCount = c => content ? [...content.querySelectorAll('table,div')].filter(e => hasClass(e, c)).length : 0;
  for (const c of ['ambox','cmbox','tmbox','ombox','imbox','fmbox']) o[c] = boxCount(c);
  const mboxes = content ? [...content.querySelectorAll('.ambox, .tmbox')] : [];
  o.maintenance_boxes = mboxes.length;
  const mcls = new Set();
  for (const m of mboxes) for (const c of classes(m)) if (/^ambox-|^tmbox-/.test(c)) mcls.add(c);
  o.maintenance_box_classes = [...mcls].join(' ');
  o.stub_box = content ? content.querySelectorAll('.stub, .asbox, [id^="stub"]').length : 0;

  const heads = content ? [...content.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(h => !h.closest('.navbox')) : [];
  o.headings = heads.length;
  o.h2 = heads.filter(h => h.tagName === 'H2').length;
  o.h3 = heads.filter(h => h.tagName === 'H3').length;
  let skips = 0, prev = 1;
  for (const h of heads) { const l = +h.tagName[1]; if (l > prev + 1) skips++; prev = l; }
  o.heading_level_skips = skips;
  // empty section: a Parsoid <section> whose own content (excluding its heading and edit links)
  // has no text, image, or table, and that has no nested subsection. Falls back to sibling scan for non-section HTML.
  let empty = 0;
  const sections = content ? [...content.querySelectorAll('section[data-mw-section-id]')].filter(s => s.getAttribute('data-mw-section-id') !== '0' && s.querySelector('h1,h2,h3,h4,h5,h6')) : [];
  if (sections.length) {
    for (const s of sections) {
      if ([...s.querySelectorAll('section')].length) continue;
      const c = s.cloneNode(true);
      c.querySelectorAll('.mw-heading,h1,h2,h3,h4,h5,h6,style,script').forEach(e => e.remove());
      const has = (c.textContent || '').trim() !== '' || !!c.querySelector('img,table,figure,ul,ol');
      if (!has) empty++;
    }
  } else {
    for (const h of heads) {
      const wrap = h.parentElement && hasClass(h.parentElement, 'mw-heading') ? h.parentElement : h;
      let n = wrap.nextElementSibling; let hasContent = false;
      while (n) {
        if (/^H[1-6]$/.test(n.tagName) || hasClass(n, 'mw-heading')) {
          const hh = /^H[1-6]$/.test(n.tagName) ? n : n.querySelector('h1,h2,h3,h4,h5,h6');
          if (hh && +hh.tagName[1] > +h.tagName[1]) hasContent = true;
          break;
        }
        if ((n.textContent || '').trim() !== '' || n.querySelector('img,table')) { hasContent = true; break; }
        n = n.nextElementSibling;
      }
      if (!hasContent) empty++;
    }
  }
  o.empty_sections = empty;
  const ids = new Map();
  for (const el of all) { const id = el.getAttribute('id'); if (id) ids.set(id, (ids.get(id) || 0) + 1); }
  const dups = [...ids.entries()].filter(([k, v]) => v > 1);
  o.duplicate_ids = dups.length;
  o.duplicate_id_examples = dups.slice(0, 5).map(([k, v]) => k + 'x' + v).join(' | ');
  o.elements_with_lang = content ? content.querySelectorAll('[lang]').length : 0;
  o.elements_with_dir = content ? content.querySelectorAll('[dir]').length : 0;

  const letters = text.match(/\p{L}/gu) || [];
  const beng = text.match(/\p{Script=Bengali}/gu) || [];
  const bengLetters = beng.filter(c => /\p{L}/u.test(c));
  const latin = text.match(/\p{Script=Latin}/gu) || [];
  o.letters_total = letters.length;
  o.letters_bengali = bengLetters.length;
  o.letters_latin = latin.length;
  o.latin_letter_share = letters.length ? (latin.length / letters.length).toFixed(4) : '';
  let bodyText = '';
  if (content) {
    const c2 = content.cloneNode(true);
    c2.querySelectorAll('style,script,.mw-editsection,.mw-references-wrap,ol.references,.references,.reflist,sup.reference,.navbox,.infobox,.metadata,.ambox,.catlinks').forEach(e => e.remove());
    bodyText = c2.textContent || '';
  }
  const bl = bodyText.match(/\p{L}/gu) || [];
  const blat = bodyText.match(/\p{Script=Latin}/gu) || [];
  o.body_letters = bl.length;
  o.body_latin_letters = blat.length;
  o.body_latin_share = bl.length ? (blat.length / bl.length).toFixed(4) : '';
  o.body_latin_words = (bodyText.match(/[A-Za-z]{3,}/g) || []).length;
  o.bengali_digits = (text.match(/[\u09E6-\u09EF]/g) || []).length;
  o.ascii_digits_in_text = (text.match(/[0-9]/g) || []).length;
  o.zwj = (html.match(/\u200D/g) || []).length;
  o.zwnj = (html.match(/\u200C/g) || []).length;
  o.nbsp = (text.match(/\u00A0/g) || []).length;
  o.replacement_chars = (html.match(/\uFFFD/g) || []).length;
  o.mojibake_hits = (text.match(/à¦|à§|Ã[\u0080-\u00BF]|â€/g) || []).length;
  o.control_chars = (html.match(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g) || []).length;
  o.private_use_chars = (html.match(/[\uE000-\uF8FF]/g) || []).length;

  o.links_text_here = clinks.filter(a => /^(here|এখানে|এখানে দেখুন)$/i.test((a.textContent || '').trim())).length;
  o.links_empty_text = clinks.filter(a => (a.textContent || '').trim() === '' && !a.querySelector('img') && !(a.getAttribute('aria-label') || a.getAttribute('title'))).length;
  o.deprecated_tags = content ? content.querySelectorAll('font,center,big,strike,tt,u').length : 0;
  let obs = 0, ev = 0;
  for (const el of cel) for (const at of [...el.attributes]) {
    if (['align','bgcolor','valign','cellpadding','cellspacing','border','nowrap','clear'].includes(at.name.toLowerCase()) && ['TABLE','TD','TH','TR','DIV','P','IMG','BR'].includes(el.tagName)) obs++;
    if (at.name.toLowerCase().startsWith('on')) ev++;
  }
  o.obsolete_attrs = obs;
  o.inline_event_handlers = ev;
  o.iframes = document.querySelectorAll('iframe').length;
  o.forms_content = content ? content.querySelectorAll('form').length : 0;
  o.toc_items = document.querySelectorAll('#mw-panel-toc .vector-toc-list-item, .toc li, #toc li').length;
  o.edit_section_links = content ? content.querySelectorAll('.mw-editsection').length : 0;
  o.coord = content ? content.querySelectorAll('.geo, #coordinates, .coordinates').length : 0;
  o.navboxes = content ? content.querySelectorAll('.navbox').length : 0;
  o.hatnotes = content ? content.querySelectorAll('.hatnote').length : 0;
  o.short_description = document.querySelectorAll('.shortdescription').length;
  o.cite_errors = content ? content.querySelectorAll('.mw-ext-cite-error').length : 0;
  o.error_messages = content ? [...content.querySelectorAll('.error, strong.error, span.error')].length : 0;
  o.cs1_errors = content ? content.querySelectorAll('.cs1-errors, .cs1-visible-error').length : 0;
  o.cs1_maintenance = content ? content.querySelectorAll('.cs1-maint').length : 0;
  o.unbulleted_refs_errors = 0;
  o.content_lang_en = content ? content.querySelectorAll('[lang="en"]').length : 0;
  o.content_dir_rtl = content ? content.querySelectorAll('[dir="rtl"]').length : 0;
  o.noscript_pixels = document.querySelectorAll('noscript img[src*="CentralAutoLogin"]').length;
  o.external_links_dead = content ? content.querySelectorAll('a.external[href]').length && [...content.querySelectorAll('a.external')].filter(x => false).length : 0;
  return o;
}

const [manifest, out] = process.argv.slice(2);
const lines = fs.readFileSync(manifest, 'utf8').split('\n').filter(Boolean);
const h = lines[0].split('\t');
const rows = lines.slice(1).map(l => { const c = l.split('\t'); const r = {}; h.forEach((k, i) => r[k] = c[i]); return r; });
const ws = fs.createWriteStream(out);
ws.write(COLS.join('\t') + '\n');
let n = 0;
for (const r of rows) {
  if (!r.html_file || !fs.existsSync(r.html_file)) continue;
  const html = zlib.gunzipSync(fs.readFileSync(r.html_file)).toString('utf8');
  let o;
  try { o = analyze(html); } catch (e) { o = { html_bytes: Buffer.byteLength(html), doctype: 'ANALYZE_ERROR ' + e.message }; }
  ws.write(COLS.map(c => c === 'sample_rank' ? r.sample_rank : c === 'page_id' ? r.page_id : c === 'title' ? clean(r.title) : c === 'mode' ? r.mode : clean(o[c])).join('\t') + '\n');
  n++;
}
ws.end();
console.log('analyzed', n);
