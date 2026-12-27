# 1-16. hafta maçlarını işleme rehberi

Durum: `python3 ekle.py --durum`. 8, 15 ve 16. haftalar tam; TFF ekranıyla karşılaştırılan 5 puanın 5'i de tuttu.

## Kaynaklar (yalnız bunlar, WebFetch ile)
1. Hafta listesi: `https://www.aksam.com.tr/canli-skor/futbol/turkiye-super-lig-fikstur-l9Vs8QU2GPAnAynZY/?hafta=N&season=2026-2027` → dokuz maçın mac-detay bağlantısı
2. Hafta listesi: `https://spor.com.tr/fikstur/super-lig/?hafta=N` → dokuz maçın canli-skor/mac bağlantısı
3. Akşam maç sayfası: gol dakikaları, isabetli şut, ilk 11 (tablonun ilk 11 satırı), süre, gol, asist. KARTLAR BURADA BOŞTUR.
4. spor.com.tr maç sayfası: goller ve asistler, kartlar, değişiklik dakikaları, kaçan penaltı, takım kurtarışı
5. `gol-kart.txt`: 1-12. haftaların gol ve kartları (13-15'te yalnız gol ve kırmızı). `g2` iki gol, `p` penaltı, `*Ad og` kendi kalesine. Karşılaştırma için.

Kaynak yalnız `ekle.py` içindeki GUVENILIR listesinden olur (AA, TRT, beIN, İHA, DHA, NTV, Hürriyet, Milliyet, Sabah, A Spor, CNN Türk, Habertürk, Cumhuriyet, Fanatik, Sporx, Akşam, spor.com.tr). Her maçta iki farklı yayın şart. Listeyi genişletme. Wikipedia, canligaste, yorumla, haberler.com, blog ve yerel siteler kaynak sayılmaz.
Maçkolik, Fotomaç, sporkolik ve tfffantezilig.com KULLANILMAZ. Bir sayfanın kayıtlı kopyası maç öncesine aitse ikinci kaynağı listedeki bir yayının maç sonu haberinden bul (en çok bir arama). Bulunmazsa maçı atla.

## Kaynağı zayıf kayıtlar
`python3 ekle.py --kaynak` bunları listeler. O maçları iki güvenilir yayından baştan oku, `toplu.py dosya --duzelt` ile üzerine yaz. Eski kayıtla farkları (oyuncu, süre, asist, kart, kurtarış) özetle bildir. Doğrulanamayan maçta eski kayda dokunma, adını bildir.

## WebFetch soruları
- Akşam: "First give the score block: all goals with minute and scorer (own goal/penalty marks if any), and team stats shots on target. Then for BOTH teams list, in page order, every player with a minutes value as: number | name | minutes | goals | assists | shots on target. Mark the first 11 rows (starters). Skip players with no minutes. Do not omit anyone, no commentary."
- spor.com.tr: "Give: all events with minute (goals+assist, own goals, cards, subs in/out, missed penalties, VAR), saves (kurtarış) both teams. No commentary."

## Kurallar
- `toplu.py` başındaki biçimle bir hafta için tek metin dosyası yaz (/tmp/haftaN.txt), `python3 toplu.py /tmp/haftaN.txt` çalıştır.
- Adlar `oyuncular.json` ile harfi harfine aynı. Mevki için önce `gecmis.json` içinde o oyuncunun mevkisine bak.
- Değişiklik dakikası esas alınır. Süre 95 üzerinden yazılmışsa 90'a çevir.
- Kendi kalesine gol atan oyuncuya `og=1`; golü rakibin gol dakikalarına yaz, kimseye `g` yazma.
- Kurtarış spor.com.tr'den; yoksa rakibin isabetli şutu eksi yenen gol.
- Kaçan penaltı `pm=1`; kaleci kurtardıysa ona `ps=1`. Kurtarıldığı yazmıyorsa yalnız `pm`.
- Kırmızı kartta (ikinci sarı dahil) `r=1`, sarı yazma; çıkış dakikası kartın dakikası.
- Kaynaklar çelişirse en çok bir web aramasıyla bak. Çözülmezse maçı atla. Denetimi geçmek için bilgi uydurma.

## Maç günü (17. hafta ve sonrası)
1. `git pull`, sonra `python3 macgunu.py`: işlenecek maçları ve sonraki uyandırma saatlerini yazar.
2. Hafta listelerini aç (hafta=N), yalnız işlenecek maçların Akşam ve spor.com.tr sayfalarını oku. Skor "maç sonucu" değilse ya da kurtarış/süre yoksa maç hazır değildir, 30 dakika sonra yeniden dene (en çok 3 kez).
3. Haftanın metnini yaz (`MAC 17|m1|...`), `python3 toplu.py dosya`, commit, push. Kayıt stats.json dosyasına gider, site puanı kendisi hesaplar.
4. Deneme (kaydetmez): `python3 macgunu.py --dene w16_m6 dosya`.
