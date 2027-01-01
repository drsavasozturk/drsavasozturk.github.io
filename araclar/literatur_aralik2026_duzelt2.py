#!/usr/bin/env python3
"""Aralık 2026 literatür destesi: ikinci denetim turu (2 Ocak 2027).
Girdi: literatur_aralik2026_duzelt.py çıktısı (tek dosya deste). Slayt sayısı değişmez.
Kullanım: python3 -I araclar/literatur_aralik2026_duzelt2.py girdi.html cikti.html
Yapar: yanlış uygulamayı önlemek için 6 slayta "Dikkat" şeridi (her biri dayanağıyla); sodyum zirkonyum siklosilikat ve
obinutuzumab ödeme metni (SUT 01.07.2026); laktuloz cümlesi; kapanışta kalsiyum hatırlatması.
"Dikkat" şeridi sonraki aylarda da kullanılır: dikkat(slayt_no, metin, dayanak, anlatım_eki, [(kısaltma, açılım)]).
Kural (site sahibi): başlık "Dikkat" kalır, "hazırlayanın notu" denmez; her notun sonunda dayandığı kaynak yazılır;
not yalnız o kaynağın desteklediğini söyler. Kimin uyarısı olduğu 5. slayttaki "Nasıl kullanılır" kutusunda açıklanır."""
import re, sys
h = open(sys.argv[1], encoding='utf-8').read()
SEC = re.compile(r'<section\b.*?</section>', re.S)
secs, ara = SEC.findall(h), SEC.split(h)
N = len(secs); assert N == 143, N

CSS = ('<style id="dikkat-stil">'
       '.slide.art .box.dikkat{margin:6px 0 0;background:#fdeceb;border-left:6px solid #c0392b;color:#5a1a14;'
       'font-size:13.4px;line-height:1.38;padding:8px 14px 8px 46px}'
       '.slide.art .box.dikkat:before{content:"\\26A0";font-size:18px;top:8px;left:14px;color:#c0392b}'
       '.slide.art .box.dikkat .t{font-size:11px;color:#b3261e}'
       '.box.dikkat .dy{display:block;margin-top:3px;font-size:.9em;color:#7a3a33}'
       '.box.dikkat .dy a{color:inherit;text-decoration:none;border-bottom:1px dotted currentColor;white-space:nowrap}'
       '</style>')
PM = lambda pmid: f'<a href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/" target="_blank" rel="noopener">PMID {pmid}</a>'


def kisaltma_ekle(s, kis):
    m = re.search(r'<div class="abfn"><span class="abl">Kısaltmalar</span>(.*?)</div>', s, re.S)
    var = [x.strip() for t in re.findall(r'<b>([^<]+)</b>', m.group(1)) for x in t.split('/')] if m else []
    yeni = [f'<b>{k}</b> {a}' for k, a in kis if k not in var]
    if not yeni: return s
    if m: return s[:m.end(1)] + (' · ' if m.group(1).strip() else '') + ' · '.join(yeni) + s[m.end(1):]
    return s.replace('<div class="foot">', '<div class="abfn"><span class="abl">Kısaltmalar</span>' + ' · '.join(yeni) + '</div>\n  <div class="foot">', 1)


def narr_ekle(s, ek):
    p = s.rindex('</div>', 0, s.rindex('</section>')); assert '<div class="narr">' in s
    return s[:p].rstrip() + ' ' + ek + s[p:]


def dikkat(no, metin, dayanak, anlatim, kis=()):
    s = secs[no - 1]; assert 'class="slide art"' in s and 'box dikkat' not in s, no
    s = s.replace('class="slide art"', 'class="slide art has-itf"', 1)
    j = min(x for x in (s.find('<div class="abfn">'), s.find('<div class="foot">')) if x > 0)
    k = s.rindex('</div>', 0, j)                      # .body kapanışı: şerit iki sütunun altına girer
    s = (s[:k] + '  <div class="box dikkat"><span class="t">Dikkat</span>' + metin +
         '<span class="dy">Dayanak: ' + dayanak + '</span></div>\n  ' + s[k:])
    secs[no - 1] = kisaltma_ekle(narr_ekle(s, 'Dikkat: ' + anlatim), kis)


def degis(no, eski, yeni, n=1):
    s = secs[no - 1]; assert s.count(eski) == n, (no, s.count(eski), eski[:60])
    secs[no - 1] = s.replace(eski, yeni)


# 1) "Dikkat" şeritleri (her cümle yazılı dayanaktan doğrulandı)
dikkat(7, 'Dozlar çalışma protokolüdür, öneri değil: 500 mL %10 dekstroz 30 dakikada verildi; anürik ya da hipervolemik hastada '
          'hacim yükü gözetilmeli. EKG değişikliği varsa ilk adım intravenöz kalsiyumdur. ≥5,5 mEq/L çalışmaya alınma eşiğidir, '
          'tedavi eşiği değil. İnsülinden sonra hipoglisemi için glukoz izlenmeli.',
       'çalışmanın özeti (doz, eşik); UK Kidney Association hiperkalemi kılavuzu, Ekim 2023 (kalsiyum, glukoz izlemi).',
       'Verilen dozlar çalışma protokolüdür. Yarım litre dekstroz, idrarı olmayan ya da hacim yükü olan hastada sakıncalı olabilir. '
       'Elektrokardiyografide değişiklik varsa ilk adım damardan kalsiyumdur.')
dikkat(26, 'Devrenin ayrılması ve kanın geri verilmesi ünite protokolüne ve arrestin olası nedenine göre kararlaştırılır; hemoliz '
           'kuşkusunda devredeki kan geri verilmez. Hiçbir adım göğüs basısını ve defibrilasyonu geciktirmemeli.',
       'derlemenin özeti; hemoliz için Saha ve Allon, Clin J Am Soc Nephrol 2017 (' + PM('27831511') + ').',
       'Devrenin ayrılması ve kanın geri verilmesi arrestin olası nedenine göre kararlaştırılır; hemoliz kuşkusunda devredeki kan '
       'geri verilmez. Hiçbir adım göğüs basısını ve defibrilasyonu geciktirmemeli.')
dikkat(54, 'Meta-analizdeki ilaçlar aynı biçimde kullanılmaz. Sparsentan anjiyotensin reseptörünü de bloke eder: ACE inhibitörü ya da ARB '
           'ile birlikte verilmez, onların yerine kullanılır (PROTECT çalışmasında karşılaştırma kolu irbesartandı). Seçici antagonist '
           'atrasentan ise RAS inhibitörü alan hastalarda plaseboyla karşılaştırılmıştır (ALIGN).',
       'meta-analizin tam metni; KDIGO 2025 IgA nefropatisi kılavuzu; ALIGN çalışmasının özeti (' + PM('42242268') + ').',
       'Bu ilaçlar aynı biçimde kullanılmaz. Sparsentan anjiyotensin reseptörünü de bloke eder; anjiyotensin dönüştürücü enzim '
       'inhibitörü ya da anjiyotensin reseptör blokeriyle birlikte verilmez, onların yerine kullanılır.',
       [('ACE', 'Anjiyotensin dönüştürücü enzim'), ('ARB', 'Anjiyotensin reseptör blokeri'), ('RAS', 'Renin-anjiyotensin sistemi')])
dikkat(58, 'Bu alt grupta istenmeyen olay sıklığı benzer olsa da ana çalışmanın 24 aylık sonuçlarında ciddi enfeksiyon iptakopanla %6,7, '
           'plaseboyla %2,1 bildirildi.',
       'APPLAUSE-IgAN 24 ay sonuçları, N Engl J Med 2026 (' + PM('41910396') + '; bağlam sayfası, makale 37).',
       'Ana çalışmanın yirmi dört aylık sonuçlarında ciddi enfeksiyon iptakopanla yüzde altı virgül yedi, plaseboyla yüzde iki virgül '
       'bir bildirildi.')
dikkat(95, 'Yazarlar FEMg’yi, serum magnezyumunu 0,7 ile çarpan düzeltmeyi kullanmadan hesaplamıştır. %1 ve %3 eşikleri yalnız bu formül '
           'için geçerlidir; 0,7 düzeltmeli formül yaklaşık 1,4 kat yüksek sonuç verir ve bu eşiklerle yorumlanmamalıdır.',
       'makalenin tam metni, yöntem bölümü (PubMed Central).',
       'Bu eşikler, serum magnezyumu sıfır virgül yedi ile çarpılmadan yapılan hesap için geçerlidir. Düzeltmeli formül yaklaşık bir '
       'virgül dört kat yüksek sonuç verir ve bu eşiklerle yorumlanmamalıdır.')
dikkat(125, 'Hastalık günü önerisi, bu ilaçların sıcak havada rutin kesilmesi demek değildir. Akut hastalık ya da belirgin sıvı kaybı '
            'sırasında geçici ara verilirse, ne zaman yeniden başlanacağı hastaya açıkça söylenmeli ve kayda geçirilmelidir; yeniden '
            'başlanmaması zarar verebilir.',
       'KDIGO 2024 kronik böbrek hastalığı kılavuzu, uygulama noktaları 4.3.2 ve 4.3.3.',
       'Hastalık günü önerisi, ilaçların sıcak havada rutin kesilmesi demek değildir. Geçici ara verilirse yeniden başlama zamanı '
       'hastaya açıkça söylenmeli; yeniden başlanmaması zarar verebilir.')

# 1b) Kimin uyarısı: "Nasıl kullanılır" kutusu (5. slayt)
degis(5, '</p>\n      </div>\n      <div>',
      '</p>\n        <p style="font-size:12.5px;line-height:1.4;margin:10px 0 0;color:#5a1a14;background:#fdeceb;border-left:4px solid #c0392b;'
      'border-radius:8px;padding:7px 10px"><b>“Dikkat” kutuları</b> makale yazarlarının ifadesi değildir; yayın öncesi denetimde, sonunda '
      'yazılı dayanağa göre eklenmiş okuma uyarılarıdır. Klinik öneri değildir.</p>\n      </div>\n      <div>')
secs[4] = narr_ekle(secs[4], 'Bazı sayfaların altında Dikkat kutusu var. Bu kutular makale yazarlarının ifadesi değildir; yayın öncesi '
                             'denetimde, sonunda yazılı dayanağa göre eklenmiş okuma uyarılarıdır.')

# 2) Sodyum zirkonyum siklosilikat: SUT 4.2.9.F'nin iki fıkrası (01.07.2026 metni)
SZC0 = ('SUT 4.2.9.F: diyaliz almayan evre 4–5 KBH\'de, RAAS inhibitörü ya da MRA altında polistiren sülfonata rağmen K ≥ 6,0 mmol/L ile '
        'şiddetli hiperkalemide, nefroloji uzmanlı 3 aylık sağlık kurulu raporuyla ödenir.')
SZC1 = ('SUT 4.2.9.F: RAAS inhibitörü ya da MRA kullanan, diyaliz almayan evre 4–5 KBH\'de, son 1 ayda polistiren sülfonata rağmen '
        'şiddetli hiperkalemi atağı ve K ≥ 6,0 mmol/L varsa, nefroloji uzmanlı 3 aylık sağlık kurulu raporuyla ödenir. Yılda en çok '
        '2 atak için toplam 6 kutu; her atakta koşullar yeniden aranır.')
for no in (90, 99, 104): degis(no, SZC0, SZC1)

# 3) Obinutuzumab: SUT'ta ödeme yalnız KLL koşullarında; lupus nefritinde hüküm yok
degis(65, 'SGK yatan hastada raporla öder. Ulaşılabilen TİTCK KÜB\'ünde (tarihsiz arşiv kopyası) endikasyonlar KLL ve foliküler lenfoma; '
          'lupus nefriti yer almıyor. Kullanmadan önce güncel KÜB\'e bakılmalı.',
      'SUT\'ta (01.07.2026) SGK ödemesi yalnız KLL koşullarında tanımlı; lupus nefritinde ödeme hükmü yok. Ulaşılabilen TİTCK '
      'KÜB\'ünde (tarihsiz arşiv kopyası) de lupus nefriti endikasyonu yer almıyor; güncel KÜB\'e bakılmalı.')
secs[64] = kisaltma_ekle(secs[64], [('SUT', 'SGK Sağlık Uygulama Tebliği')])

# 4) Laktuloz: öneri gibi okunan cümle
degis(104, 'SZC\'ye erişilemeyen durumda laktuloz sınırlı bir seçenek olabilir.',
      'Bu veri, laktulozu akut hiperkalemide tedavi seçeneği olarak önermeye yetmez.')

# 5) Kapanış: kalsiyum hatırlatması
degis(127, 'insüline göre 0,22 mEq/L daha fazla düşürdü. <span class="jump"',
      'insüline göre 0,22 mEq/L daha fazla düşürdü; EKG değişikliğinde ilk adım yine intravenöz kalsiyumdur. <span class="jump"')

h = ara[0] + ''.join(secs[i] + ara[i + 1] for i in range(N))
assert h.count('<style id="dolu">') == 1
h = h.replace('<style id="dolu">', CSS + '\n<style id="dolu">')
assert len(SEC.findall(h)) == N and h.count('class="box dikkat"') == 6 == h.count('class="dy"')
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('slayt', N, 'dikkat', h.count('class="box dikkat"'), 'bayt', len(h.encode()))
