#!/usr/bin/env python3
"""Aralık 2026 literatür destesi: yayın öncesi denetim düzeltmeleri (1 Ocak 2027).
Kullanım: python3 -I araclar/literatur_aralik2026_duzelt.py girdi.html cikti.html   (slayt sayısı değişmez)"""
import re, sys
h = open(sys.argv[1], encoding='utf-8').read()

def rep(eski, yeni, n=1):
    global h
    assert h.count(eski) == n, (h.count(eski), eski[:70])
    h = h.replace(eski, yeni)

# 1) Türkiye'de erişim kutuları: TİTCK listesi (Dahiliye İlaç Atlası) ve SUT 01.07.2026; SGK ifadeleri Kasım sayısında doğrulananlar
TL = 'TİTCK listesi, 02.10.2026'
SZC = ('Sodyum zirkonyum siklosilikat ruhsatlı (' + TL + '). SUT 4.2.9.F: diyaliz almayan evre 4–5 KBH\'de, RAAS inhibitörü ya da MRA '
       'altında polistiren sülfonata rağmen K ≥ 6,0 mmol/L ile şiddetli hiperkalemide, nefroloji uzmanlı 3 aylık sağlık kurulu raporuyla ödenir.')
ERISIM = {  # makale no -> metin
    39: f'Daratumumab ruhsatlı ({TL}); FSGS\'de kullanım endikasyon dışıdır.',
    40: f'Obinutuzumab ruhsatlı ({TL}); SGK yatan hastada raporla öder. Ulaşılabilen TİTCK KÜB\'ünde (tarihsiz arşiv kopyası) endikasyonlar KLL ve foliküler lenfoma; lupus nefriti yer almıyor. Kullanmadan önce güncel KÜB\'e bakılmalı.',
    41: f'Finerenon ruhsatlı ({TL}); SGK bedelini ödemez. Membranöz nefropatide kullanım endikasyon dışıdır.',
    50: f'Semaglutid ve tirzepatid ruhsatlı ({TL}); SGK geri ödemesi yok, ücretini hasta öder.',
    60: SZC, 66: SZC, 71: SZC}
SEC = re.compile(r'<section\b.*?</section>', re.S)
BOX = re.compile(r'(<div class="box drug"><span class="t">Türkiye\'de erişim</span>)(.*?)(</div>)', re.S)
ABF = re.compile(r'(<div class="abfn"><span class="abl">Kısaltmalar</span>)(.*?)(</div>)', re.S)
secs, ara = SEC.findall(h), SEC.split(h)
N = len(secs); assert N == 143, N

def gorunur(s):
    s = ABF.sub('', s); s = re.sub(r'<div class="narr">.*?</div>', '', s, flags=re.S)
    return re.sub(r'</?[a-zA-Z][^>]*>', ' ', re.sub(r'data-notes="[^"]*"', '', s))

no, yapilan = 0, []
for i, s in enumerate(secs):
    if 'class="ttl' not in s or 'slide ctx' in s: continue
    no += 1
    assert bool(BOX.search(s)) == (no in ERISIM), no
    if no not in ERISIM: continue
    s = BOX.sub(lambda m: m.group(1) + ERISIM[no] + m.group(3), s)
    m = ABF.search(s); metin = gorunur(s)
    og = [o.strip() for o in m.group(2).split(' · ')] if m else []
    kalan = [o for o in og if any(k.strip() in metin for k in re.match(r'<b>([^<]+)</b>', o).group(1).split('/'))]
    for k, a in (('TİTCK', 'Türkiye İlaç ve Tıbbi Cihaz Kurumu'), ('SGK', 'Sosyal Güvenlik Kurumu'), ('SUT', 'Sağlık Uygulama Tebliği'), ('KÜB', 'Kısa ürün bilgisi')):
        if k in metin and not any(o.startswith(f'<b>{k}</b>') for o in kalan): kalan.append(f'<b>{k}</b> {a}')
    s = ABF.sub(lambda m: m.group(1) + ' · '.join(kalan) + m.group(3), s)
    secs[i] = s; yapilan.append(no)
    print(no, 'dipnottan çıkan:', [o for o in og if o not in kalan])
assert no == 87 and yapilan == sorted(ERISIM)
h = ara[0] + ''.join(secs[i] + ara[i + 1] for i in range(N))

# 2) P değerindeki '<' işareti (HTML)
h = re.sub(r'\b([Pp])<(?=\d)', r'\1&lt;', h)
# 3) iç süreç dili
rep("Bağlam taraması: PubMed, Aralık 2026. Tüm PMID'ler arama sonuçlarından alındı ve doğrulandı.", 'Bağlam kaynakları: PubMed taraması, Aralık 2026.', 25)
rep('Taramada bulundu, makale tavanı nedeniyle özetlenmedi', 'Taramada bulundu, ayrı sayfada özetlenmedi', 8)
# 4) bölüm 4 alt başlığı: Alport makalesi 1. bölümde
rep('anti-GBM hastalığı, Alport sendromu ve merkezler için uzlaşı', 'anti-GBM hastalığı ve merkezler için uzlaşı')
# 5) sözlük
rep('NephroCheck tübüler stres belirteçleri', 'Tübüler stres (hücre döngüsü durması) belirteçleri')
rep('<div class="ab"><b>TND</b><span>Türk Nefroloji Derneği</span></div>', '')
rep('Alfabetik; destede geçen tüm kısaltmalar.', 'Alfabetik kısaltma sözlüğü.', 8)

for y in ['bu üretimde', 'doğrulanamad', 'Forziga', 'Jardiance', 'Ozempic', 'Mounjaro', 'Kerendia', 'Gazyva', 'Darzalex', 'NephroCheck', 'makale tavanı', 'İTF', 'kliniğimiz']:
    assert y not in h, y
assert len(SEC.findall(h)) == N and h.count("Türkiye'de erişim</span>") == 7
open(sys.argv[2], 'w', encoding='utf-8').write(h); print('yazıldı', len(h))
