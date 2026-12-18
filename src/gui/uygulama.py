"""Arayüz: Tkinter penceresi.

Butona basınca çekirdekteki (src/core/islemler.py) filtreyi çağırır ve
sonucu gösterir. Filtrelerin nasıl çalıştığını bilmez.
"""
import os
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk

from src.core import islemler as F

# Proje kökündeki ornek/manzara.png
ORNEK_YOL = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "ornek", "manzara.png",
)
EKRAN_SINIRI = 700  # çok büyük fotoğraflar pencereye sığsın diye


class Uygulama:
    def __init__(self, kok: tk.Tk):
        self.kok = kok
        kok.title("Mini Foto Filtre")

        # --- açılış fotoğrafı ---
        if os.path.exists(ORNEK_YOL):
            self.orijinal = F.yukle(ORNEK_YOL)
        else:  # örnek yoksa gri bir tuval
            self.orijinal = np.full((240, 320, 3), 200, dtype=np.uint8)
        self.dizi = self.orijinal.copy()   # ekrandaki (filtreli) hâl
        self.taban = self.dizi.copy()      # kaydırıcının üzerine uygulandığı hâl

        # --- üst çubuk: Aç · Sıfırla · Döndür · Aynala · Kaydet ---
        self._buton_cubugu([
            ("Aç", self.ac),
            ("⟲ Sıfırla", self.sifirla),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("Kaydet", self.kaydet),
        ])

        # --- resim alanı ---
        self.resim_etiketi = tk.Label(kok, bg="#222")
        self.resim_etiketi.pack(padx=8, pady=8)

        # --- filtre butonları ---
        self._buton_cubugu([
            ("Gri", lambda: self.uygula(F.gri)),
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
            ("Negatif", lambda: self.uygula(F.negatif)),
        ])
        self._buton_cubugu([
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
            ("Sepya", lambda: self.uygula(F.sepya)),
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
        ])

        # --- damga satırı ---
        cerceve = tk.Frame(kok)
        cerceve.pack(pady=4)
        self.damga_metni = tk.Entry(cerceve, width=24)
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="left", padx=4)
        tk.Button(cerceve, text="Damgala", command=self.damgala).pack(side="left")

        # --- parlaklık kaydırıcısı ---
        cerceve = tk.Frame(kok)
        cerceve.pack(pady=(4, 10))
        tk.Label(cerceve, text="Parlaklık").pack(side="left", padx=4)
        self.kaydirici = tk.Scale(cerceve, from_=-100, to=100, length=300,
                                  orient="horizontal", command=self.kaydir)
        self.kaydirici.pack(side="left")

        self.goster()

    # ------------------------------------------------------------------
    def _buton_cubugu(self, butonlar):
        """(metin, fonksiyon) listesinden yan yana butonlar oluşturur."""
        cerceve = tk.Frame(self.kok)
        cerceve.pack(pady=3)
        for metin, fn in butonlar:
            tk.Button(cerceve, text=metin, command=fn, width=11).pack(side="left", padx=2)

    def goster(self):
        """self.dizi'yi pencerede gösterir."""
        im = Image.fromarray(self.dizi)  # numpy -> PIL
        if max(im.size) > EKRAN_SINIRI:  # sadece GÖSTERİM küçülür, veri değil
            im = im.copy()
            im.thumbnail((EKRAN_SINIRI, EKRAN_SINIRI))
        self.tk_resim = ImageTk.PhotoImage(im)  # saklamazsak çöpe gider!
        self.resim_etiketi.config(image=self.tk_resim)

    def _taban_guncelle(self):
        """Yeni bir işlemden sonra kaydırıcı bu hâlin üzerinden çalışsın."""
        self.taban = self.dizi.copy()
        self._kaydirici_sifirla()

    def _kaydirici_sifirla(self):
        self._sessiz = True
        self.kaydirici.set(0)
        self._sessiz = False

    # ------------------------------------------------------------------
    def uygula(self, fn):
        """Bir filtreyi güncel görüntüye uygula."""
        self.dizi = fn(self.dizi)   # çekirdeği çağır
        self._taban_guncelle()
        self.goster()               # sonucu göster

    def damgala(self):
        metin = self.damga_metni.get()  # kutudaki yazı
        self.dizi = F.damga(self.dizi, metin)
        self._taban_guncelle()
        self.goster()

    def kaydir(self, deger):
        """Kaydırıcı her hareket ettiğinde çağrılır: taban + değer."""
        if getattr(self, "_sessiz", False):
            return
        self.dizi = F.parlaklik(self.taban, int(float(deger)))
        self.goster()

    def ac(self):
        yol = filedialog.askopenfilename(
            filetypes=[("Resimler", "*.png *.jpg *.jpeg *.bmp *.gif"), ("Tümü", "*.*")])
        if yol:
            try:
                self.orijinal = F.yukle(yol)
            except Exception as e:
                messagebox.showerror("Hata", f"Dosya açılamadı:\n{e}")
                return
            self.dizi = self.orijinal.copy()
            self._taban_guncelle()
            self.goster()

    def sifirla(self):
        self.dizi = self.orijinal.copy()
        self._taban_guncelle()
        self.goster()

    def kaydet(self):
        yol = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("Tümü", "*.*")])
        if yol:
            F.kaydet(self.dizi, yol)
            messagebox.showinfo("Kaydedildi", yol)


def calistir():
    kok = tk.Tk()
    Uygulama(kok)   # pencereyi kur
    kok.mainloop()  # olay döngüsü
