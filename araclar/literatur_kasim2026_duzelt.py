#!/usr/bin/env python3
"""Kasım 2026 literatür destesi: denetim düzeltmeleri (1 Aralık 2026).
Kullanım: python3 -I duzelt.py girdi.html cikti.html
Slayt sayısı değişmez (data-goto indeksleri korunur)."""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
log = []

def rep(old, new, n=1, s=None):
    """s verilirse yalnız o metinde değiştirir ve döndürür."""
    global h
    t = h if s is None else s
    c = t.count(old)
    assert c == n, f'{c}!={n}: {old[:70]}'
    t = t.replace(old, new)
    if s is None: h = t
    log.append(f'{n}x {old[:50]}')
    return t

TL = 'TİTCK listesi, 02.10.2026'
NOT_LISTED = 'TİTCK ruhsatlı ürünler listesinde yok (02.10.2026)'
SGLT2_SUT = ('SUT 4.2.74(2): KBH\'de RAAS inhibitörü alırken en az 3 ay persistan proteinüri (ACR ≥ 200 mg/g ya da PCR &gt; 300 mg/g) '
             've eGFR ≥ 25 (dapagliflozin) / ≥ 20 (empagliflozin) mL/dk/1,73 m² olan hastada, en az bir nefroloji uzmanının yer aldığı '
             'sağlık kurulu raporuyla ödenir.')
SZC_SUT = ('Sodyum zirkonyum siklosilikat ruhsatlı (' + TL + '). SUT 4.2.9.F: diyaliz almayan evre 4–5 KBH\'de, RAAS inhibitörü ya da MRA '
           'altında polistiren sülfonata rağmen K ≥ 6,0 mmol/L ile şiddetli hiperkalemide, nefroloji uzmanlı 3 aylık sağlık kurulu raporuyla ödenir.')

# ---- 1) Türkiye'de erişim kutuları: slayt no (1 tabanlı) -> yeni metin (None = kutuyu kaldır)
ERISIM = {
    7: None,     # ziltivekimab: araştırma aşamasında, doğrulanabilir bilgi yok
    11: f'Rituksimab ruhsatlı ({TL}); IgA nefropatisinde kullanım endikasyon dışıdır.',
    13: f'Pegsetakoplan {NOT_LISTED}.',
    24: f'Denosumab ve romosozumab ruhsatlı ({TL}); osteoporozda ödeme SUT 4.2.17 koşullarına bağlıdır.',
    39: None,    # L-karnitin
    46: SZC_SUT,
    48: f'Dapagliflozin ve empagliflozin ruhsatlı ({TL}). ' + SGLT2_SUT,
    56: f'Oktreotid ve lanreotid ruhsatlı ({TL}); polikistik karaciğer hastalığında kullanım endikasyon dışıdır.',
    58: f'Atrasentan ve sparsentan {NOT_LISTED}; çalışmadaki BQ123 yalnız araştırma amaçlı bir ajandır.',
    62: f'Semaglutid ve tirzepatid ruhsatlı ({TL}); SUT\'ta bu iki etken madde için özel ödeme maddesi yok.',
    68: f'Finerenon ruhsatlı ({TL}); SUT\'ta finerenon için özel ödeme maddesi yok. FSGS\'de kullanım endikasyon dışıdır.',
    72: f'Pegsetakoplan, iptakopan ve avakopan {NOT_LISTED}.',
    74: (f'Obinutuzumab ruhsatlı ({TL}); SUT\'taki ödeme koşulları yalnız hematolojik endikasyonlar için tanımlı. '
         'Membranöz nefropatide kullanım endikasyon dışıdır.'),
    77: None,    # mezagitamab: araştırma aşamasında
    78: f'Mikofenolat ruhsatlı ({TL}); IgA nefropatisinde kullanım endikasyon dışıdır.',
    81: f'Avakopan {NOT_LISTED}.',
    84: f'Sparsentan {NOT_LISTED}.',
    88: f'Dapagliflozin ruhsatlı ({TL}). ' + SGLT2_SUT,
    92: f'Lumasiran ve nedosiran {NOT_LISTED} ve SUT\'ta geçmiyor; erişim yurt dışından ilaç temini yoluyla olabilir.',
    93: (f'İmlifidaz {NOT_LISTED}. Daratumumab ruhsatlı; SUT\'taki ödeme koşulları hematolojik endikasyonlar için tanımlı, '
         'duyarlılaşmış nakil adayında kullanım endikasyon dışıdır.'),
    109: (f'Dapagliflozin ruhsatlı ({TL}); SUT 4.2.74 ödeme koşulları kalp yetersizliği ve KBH için tanımlı, '
          'perioperatif AKI önleme bunlar arasında değil.'),
    116: SZC_SUT,
    122: f'Finerenon ruhsatlı ({TL}); SUT\'ta finerenon için özel ödeme maddesi yok.',
}

SEC = re.compile(r'<section\b.*?</section>', re.S)
secs = SEC.findall(h)
assert len(secs) == 174, len(secs)
BOX = re.compile(r'\n?\s*<div class="box drug"><span class="t">Türkiye\'de erişim</span>.*?</div>', re.S)
yeni = {}
for no, metin in ERISIM.items():
    s = secs[no - 1]
    assert len(BOX.findall(s)) == 1, no
    if metin is None:
        s2 = BOX.sub('', s)
    else:
        s2 = BOX.sub(lambda m: m.group(0)[:m.group(0).index('</span>') + 7] + metin + '</div>', s)
    yeni[no] = s2

# ---- 2) Dapagliflozin kalp cerrahisi slaytı (62. makale): dayandığı RKÇ'nin (MERCURI-2) PubMed özetiyle yeniden yazıldı
s = yeni[109]
s = rep('data-notes="Asıl RKÇ&#x27;yi bulup tam metinden sayıları ekle. Özet olmadığı için puan düşük tutuldu."',
        'data-notes="Dergi kulübü notu; sayılar dayandığı MERCURI-2 RKÇ&#x27;sinin özetinden. Sert sonlanım (diyaliz, mortalite) özette yok; kısa süreli, 4 dozluk bir rejim olduğu vurgulanmalı."', s=s)
s = rep("Ann Intern Med dergi kulübü özeti · dayandığı RKÇ'nin ayrıntıları özette yok",
        "dergi kulübü yorumu · dayandığı çalışma: MERCURI-2 (JAMA 2026; çift kör RKÇ, n=784)", s=s)
eski_ul = s[s.index('<ul class="clean">'):s.index('</ul>') + 5]
s = s.replace(eski_ul, '''<ul class="clean">
      <li class="x">Notun kendi özeti yok; değerlendirdiği çalışma Hollanda'da 7 merkezde yapılan <b>MERCURI-2</b> (JAMA 2026; <a href="https://pubmed.ncbi.nlm.nih.gov/42530910/" target="_blank" rel="noopener">PMID 42530910</a>).</li>
      <li class="x">Elektif kalp cerrahisi geçiren 784 erişkin: dapagliflozin 10 mg ameliyattan bir gün önce başlanıp postoperatif 2. güne dek (toplam 4 doz) ya da plasebo.</li>
      <li class="x">Birincil sonlanım, ilk 7 günde KDIGO ölçütlerine göre AKI: <b>%28 vs %52; RR 0,54 (%95 GA 0,45–0,65)</b>.</li>
      <li class="x">Hastalar ağırlıkla korunmuş böbrek işlevli (medyan eGFR 80 mL/dk/1,73 m²; medyan yaş 68). Atriyal fibrilasyon (%45 vs %45) ve reoperasyon (%11 vs %10) iki kolda benzer.</li>
      </ul>''')
s = rep("Başlıktaki olumlu sonuç bu yaklaşımı sorgulatıyor, ancak doz, zamanlama ve güvenlik bilinmeden pratik bugün değişmez. Asıl RKÇ'nin tam metni okunup kalp cerrahisi ve anestezi ile ortak değerlendirilmeli.",
        "MERCURI-2, ameliyattan bir gün önce başlanan kısa süreli dapagliflozinin AKI'yi belirgin azalttığını gösteriyor; ancak sonlanım kreatinin ve idrar çıkışına dayalı AKI, diyaliz ve mortalite özette yok. Protokol değişikliği kalp cerrahisi ve anesteziyle birlikte, tam metin üzerinden değerlendirilmeli.", s=s)
s = rep("Özet yok, yalnız başlık var; tasarım, örneklem, AKI tanımı ve güvenlik değerlendirilemiyor.",
        "Notun özeti yok; veriler dayandığı RKÇ'nin özetinden. Çalışma Hollanda'da, ağırlıkla beyaz ve eGFR'si korunmuş hastalarda yapıldı; ileri KBH'ye ve acil cerrahiye genellenebilirliği belirsiz. Öglisemik ketoasidoz gibi SGLT2i'ye özgü güvenlik verisi özette ayrıca raporlanmamış.", s=s)
eski_narr = s[s.index('<div class="narr">'):s.index('</div>', s.index('<div class="narr">')) + 6]
s = s.replace(eski_narr, '<div class="narr">Annals of Internal Medicine&#x27;in dergi kulübü sayfasından kısa bir not; dayandığı çalışma JAMA&#x27;da yayımlanan MERCURI-2. Hollanda&#x27;da yedi merkezde, elektif kalp cerrahisi geçiren yedi yüz seksen dört erişkin. Dapagliflozin on miligram ameliyattan bir gün önce başlanmış ve ameliyat sonrası ikinci güne kadar, toplam dört doz verilmiş; karşılaştırma plasebo. İlk yedi günde akut böbrek hasarı yüzde yirmi sekize karşı yüzde elli iki; göreli risk sıfır virgül elli dört. Atriyal fibrilasyon ve yeniden ameliyat iki kolda benzer. Neden önemli? Kalp cerrahisi öncesi konsültasyonlarda nefrologlara sık gelen soru, sodyum glukoz kotransporter iki inhibitörünün kesilip kesilmeyeceği; yaygın yaklaşım ameliyat öncesi kesmek. Bu çalışma tersine, kısa süreli başlamanın yararlı olabileceğini gösteriyor. Ancak sonlanım laboratuvar temelli akut böbrek hasarı; diyaliz ve mortalite özette yok, hastaların böbrek işlevi de büyük ölçüde korunmuş. Protokolü değiştirmeden önce kalp cerrahisi ve anesteziyle birlikte tam metni değerlendirmek gerekiyor.</div>')
s = s.replace('<b>SGLT2i</b> Sodyum-glukoz ko-transporter 2 inhibitörü',
              '<b>SGLT2i</b> Sodyum-glukoz ko-transporter 2 inhibitörü · <b>KDIGO</b> Kidney Disease: Improving Global Outcomes (uluslararası kılavuz kuruluşu) · <b>RR</b> Göreli risk · <b>GA</b> Güven aralığı')
yeni[109] = s

# ---- 3) Bağlam sayfalarında iç süreç dili
def sec_rep(no, old, new, n=1):
    s = yeni.get(no, secs[no - 1])
    yeni[no] = rep(old, new, n, s=s)

sec_rep(10, '; özetin sonuç bölümü burada kısmen kesik olduğundan etki büyüklükleri ayrıca tam metinden doğrulanmalıdır.', '.', 2)
sec_rep(23, '; bağlam olarak yalnızca derleme düzeyinde kaynak verilebildi.', '; bu nedenle bağlam derleme düzeyindeki kaynaklara dayanıyor.', 2)
sec_rep(83, '; özet yok, içerik başlıktan çıkarsanıyor.', ' (PubMed kaydında özet yok).', 2)
sec_rep(110, 'Girdi, Ann Intern Med&#x27;deki özet niteliğinde bir kayıttır; dayandığı JAMA RKÇ&#x27;si (PMID 42530910) bağlam olarak sayılmadı.',
        'Ann Intern Med notu, JAMA&#x27;da yayımlanan MERCURI-2 RKÇ&#x27;sinin (PMID 42530910) dergi kulübü yorumudur; makale slaytındaki sayılar bu RKÇ&#x27;den.', 2)

# ---- 4) Doğrulanmamış Türkiye ifadeleri (metin, anlatım, not)
sec_rep(13, "Türkiye'de erişim doğrulanamadığından bugün klinik pratik değişmiyor",
        f"Pegsetakoplan Türkiye'de ruhsatlı olmadığından ({TL}) bugün klinik pratik değişmiyor")
sec_rep(62, 'Asıl kısıt biyolojik değil ekonomik: semaglutid SGK tarafından ödenmiyor, maliyeti hasta karşılıyor.',
        "Türkiye'de uygulamada belirleyici olan biyolojiden çok erişim ve maliyet olabilir.")
sec_rep(62, 'Türkiye&#x27;de asıl kısıt biyoloji değil geri ödeme: ilacı hasta kendi cebinden alıyor.',
        'Türkiye&#x27;de uygulamada belirleyici olan biyolojiden çok erişim ve maliyet olabilir.')
sec_rep(68, "Ancak finerenonun Türkiye'deki endikasyonu tip 2 diyabetle ilişkili KBH ve SGK ödemesi yok;",
        "Ancak FSGS finerenonun onaylı endikasyonları arasında değil;")
sec_rep(68, 'Türkiye&#x27;de finerenonun endikasyonu tip iki diyabetle ilişkili böbrek hastalığı ve geri ödemesi yok;',
        'Ancak fokal segmental glomerüloskleroz finerenonun onaylı endikasyonları arasında değil;')
sec_rep(72, "bu ajanlara Türkiye'de erişim doğrulanamadı,", f"pegsetakoplan ve iptakopan Türkiye'de ruhsatlı değil ({TL}),")
sec_rep(81, "avacopana Türkiye'de erişim doğrulanamadı;", f"avakopan Türkiye'de ruhsatlı değil ({TL});")
sec_rep(84, "ve sparsentanın Türkiye'deki erişimi doğrulanamadı.", f"ve sparsentan Türkiye'de ruhsatlı değil ({TL}).")
sec_rep(122, 'Derlenen ilaç bilgisine göre Türkiye ruhsatı kalp yetersizliği endikasyonunu içermiyor; bu veri Türkiye için daha çok güvenlik açısından değerli.',
        'Asıl değeri, finerenon kullanan hastada potasyum güvenliğine dair bilgi vermesi.')
sec_rep(122, 'Doz randomize değil. Türkiye&#x27;de finerenon yalnız T2DM ilişkili albüminürik KBH&#x27;de ruhsatlı, SGK ödemiyor.',
        'Doz randomize değil; doz-yanıt ilişkisi nedensel okunmamalı.')
sec_rep(142, "Türkiye'de test erişimi ve geri ödeme koşulları bu üretimde değerlendirilmedi.",
        "Türkiye'de test erişimi ve geri ödeme koşulları ayrıca değerlendirilmelidir.")
sec_rep(142, 'data-notes="Türkiye&#x27;de genetik test erişimi ve SGK koşulu bu üretimde doğrulanmadı."',
        'data-notes="Rapor ABD sağlık sistemine göre yazılmış; öneriler yerel erişim koşullarına uyarlanmalı."')
sec_rep(46, 'AstraZeneca destekli araştırmacı başlatmalı çalışma.', 'Endüstri destekli, araştırmacı başlatmalı çalışma.')
sec_rep(29, 'iki haftalık başlangıç', 'haftada iki seansla başlangıç', 2)

# ---- 5) Tür rozeti: randomize karşılaştırması olmayan ikincil analizler
sec_rep(60, '<span class="chip k-rct">RKÇ</span> <b>Kidney Int Reports</b>', '<span class="chip k-coh">Kohort</span> <b>Kidney Int Reports</b>')
sec_rep(122, '<span class="chip k-rct">RKÇ</span> <b>Diabetes Obes Metab</b>', '<span class="chip k-coh">Kohort</span> <b>Diabetes Obes Metab</b>')

# ---- 6) İçindekiler etiketi (makale 73)
for no in range(1, 175):
    s = yeni.get(no, secs[no - 1])
    if 'Ameliyat sabahı ACEi/ARB: hipotansiyon azalıyor' in s:
        yeni[no] = s.replace('Ameliyat sabahı ACEi/ARB: hipotansiyon azalıyor', 'Ameliyat sabahı ACEi/ARB atlanınca hipotansiyon azalıyor')

# ---- 7) Diğer yayınlar: özetsiz haber/yorum kayıtları (yöntem: Letter/Comment/Editorial dışlanır)
OZETSIZ = ['42993529', '43000000', '43018964', '43024245', '43084263', '43084279', '43037972', '42994447', '43057707']
for no in range(154, 162):
    s = yeni.get(no, secs[no - 1])
    for p in OZETSIZ:
        s = re.sub(r'<div class="drow">(?:(?!<div class="drow">).)*?pubmed\.ncbi\.nlm\.nih\.gov/' + p + r'/.*?</div>', '', s, flags=re.S)
    s = s.replace('Ayrı sayfa açılmayan 150 yayın', 'Ayrı sayfa açılmayan 141 yayın')
    yeni[no] = s

# slaytları geri yaz
parcalar = SEC.split(h)
assert len(parcalar) == 175
out = parcalar[0]
for i in range(174):
    out += yeni.get(i + 1, secs[i]) + parcalar[i + 1]
h = out
for p in OZETSIZ:
    assert f'pubmed.ncbi.nlm.nih.gov/{p}/' not in h, p

# ---- 8) Genel metin düzeltmeleri
rep('90 makale özetlendi, 150 yayın listelendi, ilgili 141 yayın listelenmedi;',
    '90 makale özetlendi, 141 yayın listelendi, ilgili 141 yayın listelenmedi, özetsiz 9 haber ve yorum kaydı dışarıda bırakıldı;')
rep('<span class="chip k-rct">RKÇ 23</span> <span class="chip k-coh">Kohort 42</span>',
    '<span class="chip k-rct">RKÇ 21</span> <span class="chip k-coh">Kohort 44</span>')
h = re.sub(r'(?<![\wçğıöşüÇĞİÖŞÜ])öviolemi', 'övolemi', h)
h = re.sub(r'(?<![\wçğıöşüÇĞİÖŞÜ])ovolemi', 'övolemi', h)
rep("Bağlam taraması: PubMed, Kasım 2026. Tüm PMID'ler arama sonuçlarından alındı ve doğrulandı.",
    'Bağlam kaynakları: PubMed taraması, Kasım 2026.', 47)
rep('siklosilat', 'siklosilikat', 5)

# ---- 9) Kısaltma açılımları (slayt dipnotları)
for eski, yeni_ in [('<b>C4</b> 4 ', '<b>C4</b> Kompleman bileşeni 4 '),
                    ('<b>IgM</b> M ', '<b>IgM</b> İmmünoglobulin M '),
                    ('<b>DSApos</b> Pozitif ', '<b>DSApos</b> Donöre özgü antikor pozitif '),
                    ('<b>HFmrEF</b> Hafif azalmış ', '<b>HFmrEF</b> Hafif azalmış ejeksiyon fraksiyonlu kalp yetersizliği '),
                    ('<b>MIC-B</b> B (MHC class I chain-related) ', '<b>MIC-B</b> MHC sınıf I ilişkili zincir B '),
                    ('<b>CAR makrofaj</b> Makrofaj tedavisi ', '<b>CAR makrofaj</b> Kimerik antijen reseptörlü makrofaj tedavisi '),
                    ('<b>C3M</b> Tip III kollajen yıkım ', '<b>C3M</b> Tip III kollajen yıkım fragmanı '),
                    ('<b>PRO-C3</b> Tip III kollajen oluşum ', '<b>PRO-C3</b> Tip III kollajen oluşum fragmanı '),
                    ('<b>Embase</b> Elsevier biyomedikal', '<b>Embase</b> Biyomedikal literatür veri tabanı')]:
    rep(eski, yeni_)
rep('<b>RASi</b> İnhibitörü', '<b>RASi</b> Renin-anjiyotensin sistemi inhibitörü', 6)
rep('<b>eGFRcys</b> Sistatin C temelli ', '<b>eGFRcys</b> Sistatin C temelli tahmini GFR ', 2)
rep('<b>CAR-T</b> Bu reseptörü taşıyan T hücre ', '<b>CAR-T</b> Kimerik antijen reseptörlü T hücre ', 3)
# PD: periton diyalizi (yalnız FINEARTS-HF slaytında farmakodinamik)
n_pd = 0
def pd_fix(m):
    global n_pd
    s = m.group(0)
    if 'FINEARTS-HF' in s: return s
    n_pd += s.count('<b>PD</b> Farmakodinamik')
    return s.replace('<b>PD</b> Farmakodinamik', '<b>PD</b> Periton diyalizi')
h = re.sub(r'<div class="abfn">.*?</div>', pd_fix, h, flags=re.S)
assert n_pd == 5, n_pd
# NephroCheck (ticari test adı) sözlükte
c = h.count('NephroCheck'); assert c == 1, c
h = h.replace('NephroCheck tübüler stres belirteçleri', 'Tübüler stres (hücre döngüsü durması) belirteçleri')

# ---- 10) Değişen slaytlarda kısaltma dipnotu: TİTCK ekle, artık geçmeyenleri çıkar
ABF = re.compile(r'<div class="abfn"><span class="abl">Kısaltmalar</span>(.*?)</div>', re.S)
def gorunur(s):
    s = ABF.sub('', s); s = re.sub(r'<div class="narr">.*?</div>', '', s, flags=re.S)
    s = re.sub(r'data-notes="[^"]*"', '', s)
    return re.sub(r'<[^>]+>', ' ', s)
secs2 = SEC.findall(h)
parcalar = SEC.split(h)
for no in list(ERISIM) + [110]:
    s = secs2[no - 1]
    m = ABF.search(s)
    if not m: continue
    metin = gorunur(s)
    ogeler = [o.strip() for o in m.group(1).split(' · ')]
    kalan = []
    for o in ogeler:
        k = re.match(r'<b>([^<]+)</b>', o).group(1)
        if k in metin: kalan.append(o)
        else: log.append(f's{no} dipnottan çıktı: {k}')
    if 'TİTCK' in metin and not any(o.startswith('<b>TİTCK</b>') for o in kalan):
        kalan.append('<b>TİTCK</b> Türkiye İlaç ve Tıbbi Cihaz Kurumu')
    yeni_abf = '<div class="abfn"><span class="abl">Kısaltmalar</span>' + ' · '.join(kalan) + '</div>' if kalan else ''
    secs2[no - 1] = s[:m.start()] + yeni_abf + s[m.end():]
h = parcalar[0] + ''.join(secs2[i] + parcalar[i + 1] for i in range(174))

# sözlük: TEB artık geçmiyor → çıkar; TİTCK ekle (TKV'den önce)
if 'TEB' not in gorunur(re.sub(r'<div class="ab"><b>TEB</b>.*?</div>', '', h)):
    h = re.sub(r'<div class="ab"><b>TEB</b><span>[^<]*</span></div>', '', h)
if '<b>TİTCK</b><span>' not in h:
    i = h.index('<div class="ab"><b>TKV</b>')
    h = h[:i] + '<div class="ab"><b>TİTCK</b><span>Türkiye İlaç ve Tıbbi Cihaz Kurumu</span></div>' + h[i:]

# ---- son denetim
for yasak in ['bu üretimde', 'doğrulanamad', 'Forziga', 'Jardiance', 'Ozempic', 'Mounjaro', 'Kerendia', 'Gazyva', 'Darzalex',
              'Oxlumo', 'Rivfloza', 'Simkelma', 'Anti-Potasium', 'Veltassa', 'AstraZeneca', 'içerik başlıktan', 'kısmen kesik',
              'arama sonuçlarından', 'öviolemi', 'Farmakodinamik</div>', 'NephroCheck', 'Girdi, ']:
    assert yasak not in h, (yasak, h[h.find(yasak)-250:h.find(yasak)+80])
assert len(SEC.findall(h)) == 174
assert h.count("Türkiye'de erişim</span>") == 20, h.count("Türkiye'de erişim</span>")
open(dst, 'w', encoding='utf-8').write(h)
print('\n'.join(l for l in log if 'dipnottan' in l))
print('yazıldı', dst, len(h))
