#!/usr/bin/env python3
"""drsavasozturk.com · aylık literatür destesini (denetimden geçmiş tek dosya) site sayfasına çevirir (1.12.2026).
Kabuk (giriş kapısı dk1-dk3, meta/OG, analitik, kapı betiği, servis çalışanı kaydı) yayındaki Ekim 2026 sayfasından alınır;
slayt ibaresi imza_ekle ile eklenir. Deste içeriği değiştirilmez: denetim düzeltmeleri önceden yapılmış olmalı.
Kullanım (depo kökünden):
  python3 -I araclar/literatur_site.py <deste.html> literatur/2026-10/index.html literatur/YYYY-AA/index.html "Ay YYYY" YYYY-AA
Ardından: atlaslar.html ve index.html kartı, Son eklenenler, sitemap.xml, sw.js sürümü, surum-notlari.html, test_site.py PAGES."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imza_ekle

K = open(sys.argv[1], encoding='utf-8').read()
E = open(sys.argv[2], encoding='utf-8').read()

AY, KL = sys.argv[4], sys.argv[5]
MAKALE = len([x for x in re.findall(r'<section\b.*?</section>', K, re.S) if 'class="ttl' in x and 'slide ctx' not in x])
SLAYT = len(re.findall(r'<section\b[^>]*\bclass="slide[ "]', K))
ACIK = (f'{AY}’da PubMed’e giren {MAKALE} makale (nefroloji, dahiliye, hipertansiyon; sıvı-elektrolit ve asit-baz): '
        'ne yapıldı, ne bulundu, klinik pratiğe etkisi ne. Öne çıkan makaleler için destekleyen ve desteklemeyen literatür; '
        'her makale literatüre katkı ve klinik etki açısından puanlandı. Yalnız özetlere dayanır, tam metin okunmadı.')

# kabuk parçaları (Ekim sayfasından)
dkapi_stil = re.search(r'<style id="dkapi-stil">.*?</style>', E, re.S).group(0)
a = E.index('<link rel="canonical"'); b = E.index('</script>', a) + 9
meta = E[a:b]
eski_acik = re.search(r'<meta name="description" content="([^"]*)"', meta).group(1)
meta = meta.replace('literatur/2026-10/', f'literatur/{KL}/').replace(eski_acik, ACIK) \
           .replace('Literatürü · Ekim 2026', f'Literatürü · {AY}')
assert 'Ekim' not in meta and meta.count(KL) == 2
dkev = re.search(r'<style id="dkev-ofset">.*?</style>', E, re.S).group(0)
g0 = E.index('<div id="dkapi"'); g1 = E.index('</a>', E.index('<a id="dkev"')) + 4
kapi = E[g0:g1]
son = E[E.index("<script>(function(){var o=document.getElementById('dkapi')"):E.rindex('</body>')]

h = K
assert h.count('</head><body>') == 2
i = h.index('<meta name="theme-color"'); j = h.index('>', i) + 1
h = h[:j] + '\n<meta name="robots" content="index,follow">' + h[j:]
i = h.index('</head><body>')
h = h[:i] + dkapi_stil + meta + dkev + '</head><body>' + kapi + h[i + len('</head><body>'):]
i = h.rindex('</body>')
h = h[:i] + son + h[i:]
h = imza_ekle.isle(h)

# denetim
govde = re.sub(r'<script\b.*?</script>', '', h[h.index('<div id="deck"'):], flags=re.S)
dis = [u for u in re.findall(r'(?:href|src)="(https?:[^"]+)"', govde)
       if not re.match(r'https://(doi\.org|pubmed\.ncbi\.nlm\.nih\.gov)/', u)]
assert not dis, dis[:3]
assert ' download' not in govde
for y in ('localStorage', 'sessionStorage', 'indexedDB', 'document.cookie'):
    assert y not in h, y
n = len(re.findall(r'<section\b[^>]*\bclass="slide[ "]', h))
assert n == SLAYT and h.count(imza_ekle.IMZA) == n and h.count('id="dk3"') == 1
assert h.count('id="dkapi"') == 1
open(sys.argv[3], 'w', encoding='utf-8').write(h)
print('makale', MAKALE, 'slayt', n, 'bayt', len(h.encode()))
