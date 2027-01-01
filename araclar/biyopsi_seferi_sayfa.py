#!/usr/bin/env python3
"""drsavasozturk.com · Biyopsi Seferi ders ve oyununun site sayfasini uretir (29 Aralik 2026, kullanici istegi).

Kullanim:  python3 -I araclar/biyopsi_seferi_sayfa.py "<Biyopsi Seferi oyunu.html>" [hedef]
Varsayilan hedef: biyopsi-seferi/index.html   (tekrar calistirmak guvenlidir)

Ne yapar:
  1. ./yazi/ icindeki Red Hat Display dosyalarini kullanir (SIL OFL; dis istek yok).
  2. <meta name="robots" content="noindex, nofollow"> ekler: sayfa gizli, menude ve site haritasinda yok.
  3. Sitenin giris kapisini (dk1 saglik meslek mensubu, dk2 YZ uyarisi, dk3 izinsiz kullanilamaz) ekler.
  4. Sayfanin kendisini hizmet calisani onbelleginden siler: yeni surum bir sonraki acilista gorunur.
"""
import re, sys, pathlib

kaynak = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'Biyopsi Seferi oyunu.html')
hedef = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'biyopsi-seferi/index.html')
h = kaynak.read_text(encoding='utf8')

YAZI = '<style>' + ''.join(
    '@font-face{font-family:"Red Hat Display";font-style:normal;font-weight:300 900;font-display:swap;'
    'src:url(./yazi/red-hat-display-%s-wght-normal.woff2) format("woff2");unicode-range:%s}' % (s, u)
    for s, u in [('latin-ext', 'U+100-130,U+132-13E,U+141-148,U+14A-151,U+154-17E,U+218-21B,U+237,U+2BC,U+2C7,U+2DD,U+1E80-1E85,U+1E9E,U+1EF2-1EF3,U+2020'),
                 ('latin', 'U+D,U+20-7E,U+A0-AC,U+AE-FF,U+131,U+152-153,U+2BB,U+2C6,U+2DA,U+2DC,U+300-301,U+303-304,U+308,U+2002,U+2009,U+200B,U+2013-2014,U+2018-201A,U+201C-201E,U+2022,U+2026,U+2032-2033,U+2039-203A,U+2044,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD')]) + '</style>'

KAPI_CSS = ('<style>#dkapi{position:fixed;inset:0;z-index:2147483000;background:rgba(10,15,18,.78);display:flex;align-items:center;justify-content:center;'
 'padding:16px;font:16px/1.5 "Source Sans 3","Segoe UI",system-ui,-apple-system,Arial,sans-serif;color:#13232d;color-scheme:light}#dkapi.kapali{display:none}'
 '#dkapi .dk{background:#fff;border:3px solid #c0392b;border-radius:14px;max-width:600px;width:100%;padding:20px;max-height:calc(100vh - 32px);overflow:auto;text-align:left}'
 '#dkapi h3{margin:0 0 10px;color:#c0392b;font:700 1.3em/1.2 Lora,Georgia,serif}'
 '#dkapi .dku{background:#fdecea;border:1.5px solid #c0392b;border-radius:10px;padding:12px 14px;color:#13232d}#dkapi .dku b{color:#a32a1e}'
 '#dkapi label{display:flex;gap:10px;align-items:flex-start;font-weight:700;margin:14px 0;cursor:pointer}'
 '#dkapi input{width:22px;height:22px;flex:none;margin:1px 0 0}'
 '#dkapi button{width:100%;padding:12px;border:0;border-radius:10px;background:#c0392b;color:#fff;font:700 1.05em system-ui,sans-serif;text-align:center;cursor:pointer}'
 '#dkapi button:disabled{opacity:.42;cursor:not-allowed}#dkapi .dkv{margin:12px 0 0;text-align:center}#dkapi .dkv a{color:#566873}'
 '#dkapi .dkv2{margin:6px 0 0;font-size:.85em;color:#566873;text-align:center}</style>')

KAPI = ('<div id="dkapi" role="dialog" aria-modal="true" aria-labelledby="dkh"><div class="dk"><h3 id="dkh">⚠ Önemli uyarı</h3>'
 '<div class="dku"><b>Yapay zekâ uyarısı.</b> Bu ders ve oyun <b>yapay zekâ (YZ) araçlarının desteğiyle</b> hazırlanmıştır. '
 '<b>YZ hata yapabilir;</b> metinler, çizimler, hastalık, skorlama ve tedavi bilgileri eksik, hatalı ya da '
 'güncelliğini yitirmiş olabilir. Mikroskop görüntüleri bilgisayarda üretilmiş, basitleştirilmiş şemalardır. Yalnız “Vaka soruları” bölümünde gerçek malzeme vardır: Prof. Dr. Özgür Akın Oto’nun kimlik bilgisi alınmadan yeniden yazılmış patoloji raporları ve kendi mikroskop fotoğrafları. İçerik yalnız eğitim amaçlıdır; hekim '
 'değerlendirmesinin, tanı ve tedavi kararlarının yerine geçmez. Bilgiler kullanılmadan önce güncel kılavuzlar ve kaynak metinlerle '
 'doğrulanmalıdır. Bilgilerin kullanımından doğan sorumluluk kullanıcıya aittir.</div>'
 '<label><input type="checkbox" id="dk1" autocomplete="off"> Sağlık meslek mensubuyum (hekim, eczacı, diş hekimi ya da hemşire) ya da tıp öğrencisiyim; bu sayfayı mesleki ve eğitim amacıyla kullanıyorum.</label>'
 '<label><input type="checkbox" id="dk2" autocomplete="off"> Yapay zekâ uyarısını okudum ve kabul ediyorum.</label>'
 '<label><input type="checkbox" id="dk3" autocomplete="off"> Bu ders ve oyunun Prof. Dr. Savaş Öztürk tarafından hazırlandığını; kaynak gösterilmeden ve kendisinden izin alınmadan '
 'kopyalanamayacağını, çoğaltılamayacağını, değiştirilemeyeceğini ve başka bir ad altında sunulamayacağını kabul ediyorum. İzin için: savasozturkdr@gmail.com</label>'
 '<button id="dkb" type="button" disabled>Derse ve oyuna geç →</button>'
 '<p class="dkv"><a href="../">Sağlık meslek mensubu değilim, ana sayfaya dön</a></p>'
 '<p class="dkv2">Onay her girişte yeniden istenir ve hiçbir yerde saklanmaz.</p></div></div>')

KAPI_JS = ("<script>(function(){var o=document.getElementById('dkapi'),C=[document.getElementById('dk1'),document.getElementById('dk2'),document.getElementById('dk3')],"
 "b=document.getElementById('dkb'),acik=false;"
 "function kilit(v){[].forEach.call(document.body.children,function(x){if(x!==o&&x.tagName!=='SCRIPT'&&x.tagName!=='STYLE'){if(v)x.setAttribute('inert','');else x.removeAttribute('inert');}});}"
 "function es(){b.disabled=!C.every(function(c){return c.checked;});}"
 "function ac(){acik=true;C.forEach(function(c){c.checked=false;});es();o.classList.remove('kapali');kilit(true);setTimeout(function(){try{C[0].focus();}catch(e){}},0);}"
 "function kapat(){acik=false;o.classList.add('kapali');kilit(false);}"
 "C.forEach(function(c){['change','input','click'].forEach(function(t){c.addEventListener(t,function(){setTimeout(es,0);});});});"
 "b.addEventListener('click',function(){if(C.every(function(c){return c.checked;}))kapat();});"
 "['click','pointerdown','pointerup','mousedown','mouseup','touchstart','touchmove','touchend','wheel','keydown','keyup'].forEach(function(t){o.addEventListener(t,function(e){e.stopPropagation();},false);});"
 "window.addEventListener('keydown',function(e){if(acik&&!o.contains(e.target)){e.stopImmediatePropagation();e.preventDefault();}},true);"
 "window.addEventListener('pageshow',function(e){if(e.persisted)ac();});ac();})();</script>")

TAZE = ("<script>(function(){function s(){try{if(window.caches)caches.keys().then(function(k){k.forEach(function(a){caches.open(a).then(function(c){"
 "c.delete(location.href.split('#')[0],{ignoreSearch:true});});});}).catch(function(){});}catch(e){}}"
 "addEventListener('load',function(){setTimeout(s,3000);});addEventListener('pagehide',s);})();</script>")

# 1) dis yazi tipi kalmasin, yerel yazi tipi gelsin
h = re.sub(r'<link rel="stylesheet"[^>]*fonts\.googleapis\.com[^>]*>', '', h)
h = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', h)
assert 'fonts.googleapis' not in h and 'fonts.gstatic' not in h, 'dis yazi tipi istegi kaldi'
assert not re.search(r'<script[^>]*\ssrc=', h), 'tek dosya degil: once paketleyin'
# 2) noindex
assert h.count('<meta name="viewport"') == 1
h = h.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<link rel="icon" href="../ikon.svg">\n<meta name="viewport"', 1)
# 3) giris kapisi
i = h.find('</head>')
assert i > 0 and h.count('<body>') == 1
h = (h[:i] + YAZI + '\n' + KAPI_CSS + '\n' + h[i:]).replace('<body>', '<body>\n' + KAPI, 1)
i = h.rfind('</body>')
assert i > 0, 'body kapanisi yok'
h = h[:i] + KAPI_JS + '\n' + TAZE + '\n' + h[i:]

hedef.parent.mkdir(parents=True, exist_ok=True)
hedef.write_text(h, encoding='utf8')
print('%s · %d KB' % (hedef, len(h.encode()) // 1024))
