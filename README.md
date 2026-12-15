# EEM3146 Elektrik Piyasası — Gelibolu RES 2025 GÖP Tahmin ve Teklif Optimizasyonu

Bu depo, Bandırma Onyedi Eylül Üniversitesi **EEM3146 Elektrik Piyasası** dersi ara sınav ödevi kapsamında **Eylül Salıncak (2411506079)** tarafından **Gelibolu RES (40W00000010539D-1616)** için hazırlanan 2025 yılı Gün Öncesi Piyasası (GÖP) üretim tahmini, senaryo tabanlı teklif optimizasyonu ve DUY ikili fiyatlandırma uzlaştırma çalışmasını içerir.

## Depo Yapısı
- `veri_seti/gelibolu_res_2025_epias_veri.csv`: EPİAŞ Şeffaflık Platformu'ndan alınan 2025 yılı saatlik Gelibolu RES üretim ve piyasa fiyat (PTF, SMF, PDF, NDF) verileri.
- `kodlar/gelibolu_gop_optimizasyon.py`: Zaman serisi üretim tahmini, Monte Carlo senaryolu teklif optimizasyonu ve DUY (%3 ikili fiyatlandırma marjı) uzlaştırma hesaplama kodu.
- `cikti_sonuclar/strateji_ozet_tablosu.csv`: Üç farklı teklif stratejisinin yıllık performans karşılaştırması.
- `cikti_sonuclar/aylik_performans_dokumu.csv`: 2025 yılının 12 ayına ait aylık üretim, GÖP geliri, dengesizlik mahsubu ve net gelir dökümü.
- `cikti_sonuclar/gelibolu_res_2025_saatlik_tahmin_teklif.csv`: Saatlik tahmin ve teklif serileri.
- `cikti_sonuclar/gelibolu_res_2025_grafik.png`: Aylık gelir, strateji kıyası ve örnek üretim/teklif profili grafikleri.
- `requirements.txt`: Gerekli Python paketleri.

## Kurulum ve Çalıştırma
```bash
pip install -r requirements.txt
python kodlar/gelibolu_gop_optimizasyon.py
```
