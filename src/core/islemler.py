"""Çekirdek: saf görüntü işlemleri.

Her fonksiyon bir numpy dizisi (yükseklik, genişlik, 3) alır ve yeni bir
numpy dizisi döndürür. Pencere/buton bilmez -> tek başına test edilebilir.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


# ====================================================================
# TEMEL: yükle / kaydet
# ====================================================================
def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """numpy dizisini dosyaya yaz."""
    Image.fromarray(d.astype(np.uint8)).save(yol)


# ====================================================================
# ADIM 1: Gri tonlama
# ====================================================================
def gri(d: np.ndarray) -> np.ndarray:
    """Gri tonlama. Göz yeşili en çok, maviyi en az görür; bu yüzden
    ağırlıklı ortalama: 0.299·R + 0.587·G + 0.114·B."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)  # üç kanala kopyala (gri de RGB'dir)


# ====================================================================
# ADIM 2: Parlaklık (+ taşma tuzağı)
# ====================================================================
def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Her piksele 'miktar' ekle/çıkar. 0–255 dışına taşmayı 'clip' önler
    (yoksa 260 değeri 4'e döner = beyaz yerine siyah noktalar)."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


# ====================================================================
# ADIM 3: Negatif
# ====================================================================
def negatif(d: np.ndarray) -> np.ndarray:
    """Negatif: her değeri 255'ten çıkar. Siyah beyaz, renkler tersine döner."""
    return (255 - d).astype(np.uint8)


# ====================================================================
# ADIM 4: Eşikleme
# ====================================================================
def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Eşikleme: önce gri yap, sonra her piksel t'den büyükse BEYAZ değilse SİYAH.
    Fotoğrafı saf siyah-beyaza indirger (ara ton yok)."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


# ====================================================================
# ADIM 5: Sepya
# ====================================================================
def sepya(d: np.ndarray) -> np.ndarray:
    """Sepya (eski fotoğraf tonu): her kanalı üç kanalın ağırlıklı toplamıyla
    yeniden hesapla. Bir 'renk karıştırma' örneği."""
    d = d.astype(np.float32)
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


# ====================================================================
# ADIM 6: Hazır filtreler (Pillow): bulanık + kenar
# ====================================================================
def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Bulanıklaştırma (Gauss). Her piksel komşularının ortalamasına kayar;
    Pillow bu matematiği bizim için yapar."""
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d: np.ndarray) -> np.ndarray:
    """Kenar bulma: komşu pikseller arasındaki ani değişimleri işaretler.
    Pillow'un FIND_EDGES filtresiyle; sonuç tek kanalı üçe kopyalanır."""
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


# ====================================================================
# ADIM 7 (BONUS): Damga
# ====================================================================
def _font(boyut: int):
    """Türkçe karakter ve © destekleyen bir yazı tipi bulmaya çalış."""
    for ad in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf",
               "arial.ttf", "Arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(ad, boyut)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=boyut)  # Pillow >= 10.1
    except TypeError:
        return ImageFont.load_default()


def damga(d: np.ndarray, metin: str = "© Foto Filtre") -> np.ndarray:
    """Fotoğrafın alt kısmına yarı saydam şerit + beyaz yazı basar."""
    im = Image.fromarray(d).convert("RGBA")
    w, h = im.size

    # 1) ayrı, tamamen ŞEFFAF bir katman
    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)

    # 2) katmana yarı saydam şerit + beyaz yazı
    font = _font(max(12, h // 14))
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    yazi_g, yazi_y = sag - sol, alt - ust
    bosluk = max(6, h // 40)
    serit_y = yazi_y + 2 * bosluk
    ciz.rectangle([0, h - serit_y, w, h], fill=(0, 0, 0, 110))
    x = w - yazi_g - 2 * bosluk          # sağ alt köşe
    y = h - serit_y + bosluk - ust
    ciz.text((x, y), metin, font=font, fill=(255, 255, 255, 235))

    # 3) iki katmanı üst üste bindir
    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


# ====================================================================
# ADIM 8: Döndür (geometrik)
# ====================================================================
def dondur(d: np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür. Piksel değerleri DEĞİŞMEZ, sadece yerleri
    değişir. np.rot90 varsayılan olarak sola döndürür; k=-1 ile sağa.
    .copy() ile dizi bitişik (contiguous) olur ki Pillow sorunsuz göstersin."""
    return np.rot90(d, k=-1).copy()


# ====================================================================
# ADIM 9: Aynala (geometrik)
# ====================================================================
def aynala(d: np.ndarray) -> np.ndarray:
    """Yatay aynalama (sağ-sol ters çevir). Değerler değişmez, her satır
    ters çevrilir (ilk sütun son sütun olur)."""
    return np.fliplr(d).copy()


# ====================================================================
# ADIM 10: Keskinleştir (Pillow)
# ====================================================================
def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Keskinleştirme. Bulanığın TERSİ: komşu pikseller arası farkları artırır,
    böylece kenarlar/ayrıntılar daha net görünür."""
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)
