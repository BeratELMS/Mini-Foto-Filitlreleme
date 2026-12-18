# Mini Foto Filtre

Python + numpy + Pillow + Tkinter ile basit bir fotoğraf filtre uygulaması.

## Kurulum

```
pip install pillow numpy
```

(tkinter Python ile birlikte gelir. Linux'ta yoksa: `sudo apt install python3-tk`)

## Çalıştırma

Proje klasörünün (`foto_filtre/`) içindeyken:

```
python main.py
```

## Klasör yapısı

```
foto_filtre/
  main.py                 # uygulamayı başlatır
  src/core/islemler.py    # filtreler (numpy / Pillow) — çekirdek
  src/gui/uygulama.py     # Tkinter penceresi — arayüz
  ornek/manzara.png       # deneme fotoğrafı (320x240)
```

## Özellikler

- Filtreler: Gri, Parlak +, Negatif, Eşikle, Sepya, Bulanık, Kenar, Keskinleştir
- Geometrik: Döndür (90° sağa), Aynala (yatay)
- Damga: kutuya yazılan metni yarı saydam şeritle fotoğrafa basar
- Canlı parlaklık kaydırıcısı (-100 … +100)
- Aç / Sıfırla / Kaydet
