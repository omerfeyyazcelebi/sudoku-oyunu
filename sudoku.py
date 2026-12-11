"""
Sudoku Oyunu - Programlamaya Giriş Projesi
Sadece Python standart kütüphanesi kullanılır, ek kurulum gerekmez.

Çalıştırmak için:  python sudoku.py

Program ortama göre otomatik mod seçer:
  - Bilgisayarınızda ekran varsa  -> pencereli (tkinter) arayüz
  - Ekran yoksa (Google Colab vb.) -> konsol (yazı tabanlı) arayüz
"""

import random
import time

try:
    import tkinter as tk
    from tkinter import messagebox, ttk
    TKINTER_VAR = True
except ImportError:  # tkinter hiç kurulu değilse konsol moduna düşülür
    TKINTER_VAR = False

# Zorluk seviyesine göre silinecek hücre sayısı
ZORLUKLAR = {"kolay": 35, "orta": 45, "zor": 52}


# ---------------------------------------------------------------------------
# Sudoku mantığı (çözücü ve bulmaca üretici)
# ---------------------------------------------------------------------------

def gecerli_mi(tahta, satir, sutun, sayi):
    """Sayı, verilen hücreye satır/sütun/3x3 kutu kurallarına uygun konabilir mi?"""
    for i in range(9):
        if tahta[satir][i] == sayi or tahta[i][sutun] == sayi:
            return False
    b_satir, b_sutun = 3 * (satir // 3), 3 * (sutun // 3)
    for r in range(b_satir, b_satir + 3):
        for c in range(b_sutun, b_sutun + 3):
            if tahta[r][c] == sayi:
                return False
    return True


def bos_hucre_bul(tahta):
    """En az adayı olan boş hücreyi döndürür (hızlı çözüm için). Boş hücre yoksa None."""
    en_iyi, en_az = None, 10
    for r in range(9):
        for c in range(9):
            if tahta[r][c] == 0:
                aday_sayisi = sum(gecerli_mi(tahta, r, c, n) for n in range(1, 10))
                if aday_sayisi < en_az:
                    en_iyi, en_az = (r, c), aday_sayisi
                    if aday_sayisi == 0:
                        return en_iyi
    return en_iyi


def coz(tahta, rastgele=False):
    """Geri izleme (backtracking) ile tahtayı yerinde çözer."""
    hucre = bos_hucre_bul(tahta)
    if hucre is None:
        return True
    r, c = hucre
    sayilar = list(range(1, 10))
    if rastgele:
        random.shuffle(sayilar)
    for n in sayilar:
        if gecerli_mi(tahta, r, c, n):
            tahta[r][c] = n
            if coz(tahta, rastgele):
                return True
            tahta[r][c] = 0
    return False


def cozum_say(tahta, limit=2):
    """Çözüm sayısını sayar; 'limit' kadar çözüm bulunca durur."""
    hucre = bos_hucre_bul(tahta)
    if hucre is None:
        return 1
    r, c = hucre
    toplam = 0
    for n in range(1, 10):
        if gecerli_mi(tahta, r, c, n):
            tahta[r][c] = n
            toplam += cozum_say(tahta, limit)
            tahta[r][c] = 0
            if toplam >= limit:
                break
    return toplam


def yeni_bulmaca_uret(silinecek):
    """Tek çözümlü bir bulmaca üretir. (bulmaca, cozum) döndürür."""
    cozum = [[0] * 9 for _ in range(9)]
    coz(cozum, rastgele=True)
    bulmaca = [satir[:] for satir in cozum]

    hucreler = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(hucreler)
    silinen = 0
    for r, c in hucreler:
        if silinen >= silinecek:
            break
        yedek = bulmaca[r][c]
        bulmaca[r][c] = 0
        kopya = [satir[:] for satir in bulmaca]
        if cozum_say(kopya) == 1:
            silinen += 1
        else:
            bulmaca[r][c] = yedek  # çözüm tekil olmuyorsa geri koy
    return bulmaca, cozum


# ---------------------------------------------------------------------------
# Pencereli arayüz (tkinter) - yalnızca ekran olan bilgisayarlarda çalışır
# ---------------------------------------------------------------------------

class SudokuUygulamasi:
    HUCRE = 60
    KENAR = 2
    BOYUT = HUCRE * 9

    def __init__(self, kok):
        self.kok = kok
        kok.title("Sudoku")
        kok.resizable(False, False)

        # Üst çubuk
        ust = ttk.Frame(kok, padding=8)
        ust.pack(fill="x")
        ttk.Label(ust, text="Zorluk:").pack(side="left")
        self.zorluk_var = tk.StringVar(value="Orta")
        ttk.Combobox(ust, textvariable=self.zorluk_var,
                     values=[z.capitalize() for z in ZORLUKLAR],
                     state="readonly", width=8).pack(side="left", padx=4)
        ttk.Button(ust, text="Yeni Oyun", command=self.yeni_oyun).pack(side="left", padx=4)
        self.sure_etiketi = ttk.Label(ust, text="00:00", font=("Arial", 12, "bold"))
        self.sure_etiketi.pack(side="right")

        # Tahta
        toplam = self.BOYUT + 2 * self.KENAR
        self.tuval = tk.Canvas(kok, width=toplam, height=toplam, bg="white", highlightthickness=0)
        self.tuval.pack(padx=8)
        self.tuval.bind("<Button-1>", self.tikla)
        kok.bind("<Key>", self.tus_basildi)

        # Sayı tuşları
        sayi_cercevesi = ttk.Frame(kok, padding=(8, 8, 8, 4))
        sayi_cercevesi.pack()
        for n in range(1, 10):
            ttk.Button(sayi_cercevesi, text=str(n), width=4,
                       command=lambda n=n: self.sayi_gir(n)).grid(row=0, column=n - 1, padx=1)

        # Eylem tuşları
        eylem_cercevesi = ttk.Frame(kok, padding=(8, 0, 8, 4))
        eylem_cercevesi.pack()
        for metin, komut in [("Sil", lambda: self.sayi_gir(0)), ("Geri Al", self.geri_al),
                             ("İpucu", self.ipucu_ver), ("Kontrol Et", self.kontrol_et),
                             ("Çöz", self.cozumu_goster)]:
            ttk.Button(eylem_cercevesi, text=metin, command=komut).pack(side="left", padx=2)

        self.durum_etiketi = ttk.Label(kok, text="", padding=(8, 0, 8, 8))
        self.durum_etiketi.pack()

        self.sayac_id = None
        self.yeni_oyun()

    # --- Oyun yönetimi ---------------------------------------------------

    def yeni_oyun(self):
        if self.sayac_id is not None:
            self.kok.after_cancel(self.sayac_id)
            self.sayac_id = None
        self.durum_etiketi.config(text="Bulmaca hazırlanıyor...")
        self.kok.update_idletasks()

        silinecek = ZORLUKLAR[self.zorluk_var.get().lower()]
        self.baslangic, self.cozum = yeni_bulmaca_uret(silinecek)
        self.tahta = [satir[:] for satir in self.baslangic]
        self.secili = None
        self.hatali = set()
        self.ipuclari = set()
        self.gecmis = []
        self.ipucu_sayisi = 0
        self.bitti = False
        self.baslangic_zamani = time.time()

        self.durum_etiketi.config(text="İyi eğlenceler! Bir hücre seçip sayı girin.")
        self.cizim()
        self.zamanlayici()

    def zamanlayici(self):
        if self.bitti:
            return
        self.sure_etiketi.config(text=self.sure_metni())
        self.sayac_id = self.kok.after(1000, self.zamanlayici)

    def sure_metni(self):
        gecen = int(time.time() - self.baslangic_zamani)
        return f"{gecen // 60:02d}:{gecen % 60:02d}"

    # --- Girdi işlemleri -------------------------------------------------

    def tikla(self, olay):
        c = (olay.x - self.KENAR) // self.HUCRE
        r = (olay.y - self.KENAR) // self.HUCRE
        if 0 <= r < 9 and 0 <= c < 9:
            self.secili = (r, c)
            self.cizim()
            self.tuval.focus_set()

    def tus_basildi(self, olay):
        if self.bitti:
            return
        oklar = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
        if olay.keysym in oklar:
            if self.secili is None:
                self.secili = (0, 0)
            else:
                dr, dc = oklar[olay.keysym]
                r = min(8, max(0, self.secili[0] + dr))
                c = min(8, max(0, self.secili[1] + dc))
                self.secili = (r, c)
            self.cizim()
        elif olay.keysym in ("BackSpace", "Delete", "0"):
            self.sayi_gir(0)
        elif olay.char in tuple("123456789"):
            self.sayi_gir(int(olay.char))

    def sayi_gir(self, n):
        if self.bitti or self.secili is None:
            return
        r, c = self.secili
        if self.baslangic[r][c] != 0 or (r, c) in self.ipuclari:
            return  # sabit hücreler değiştirilemez
        eski = self.tahta[r][c]
        if eski == n:
            return
        self.gecmis.append((r, c, eski))
        self.tahta[r][c] = n
        self.hatali.clear()
        self.cizim()
        self.kazandi_mi()

    def geri_al(self):
        if self.bitti or not self.gecmis:
            return
        r, c, eski = self.gecmis.pop()
        self.tahta[r][c] = eski
        self.secili = (r, c)
        self.hatali.clear()
        self.cizim()

    def ipucu_ver(self):
        if self.bitti:
            return
        adaylar = [(r, c) for r in range(9) for c in range(9)
                   if self.tahta[r][c] != self.cozum[r][c]]
        if not adaylar:
            return
        hedef = self.secili if self.secili in adaylar else random.choice(adaylar)
        r, c = hedef
        self.gecmis = [g for g in self.gecmis if (g[0], g[1]) != (r, c)]
        self.tahta[r][c] = self.cozum[r][c]
        self.ipuclari.add((r, c))
        self.ipucu_sayisi += 1
        self.secili = hedef
        self.hatali.clear()
        self.durum_etiketi.config(text=f"İpucu kullanıldı (toplam: {self.ipucu_sayisi})")
        self.cizim()
        self.kazandi_mi()

    def kontrol_et(self):
        if self.bitti:
            return
        self.hatali = {(r, c) for r in range(9) for c in range(9)
                       if self.tahta[r][c] not in (0, self.cozum[r][c])}
        if self.hatali:
            self.durum_etiketi.config(text=f"{len(self.hatali)} hücre hatalı (kırmızı zeminle işaretlendi)")
        else:
            self.durum_etiketi.config(text="Şu ana kadar hata yok, devam edin!")
        self.cizim()

    def cozumu_goster(self):
        if self.bitti:
            return
        if messagebox.askyesno("Çöz", "Çözümü göstermek istediğinize emin misiniz?"):
            self.tahta = [satir[:] for satir in self.cozum]
            self.hatali.clear()
            self.bitti = True
            self.durum_etiketi.config(text="Çözüm gösterildi.")
            self.cizim()

    def kazandi_mi(self):
        if self.tahta == self.cozum:
            self.bitti = True
            self.durum_etiketi.config(text="Tebrikler, bulmacayı çözdünüz!")
            self.cizim()
            messagebox.showinfo(
                "Tebrikler!",
                f"Sudoku'yu çözdünüz!\nSüre: {self.sure_metni()}\nKullanılan ipucu: {self.ipucu_sayisi}")

    # --- Çizim -----------------------------------------------------------

    def cakisma_var_mi(self, r, c):
        n = self.tahta[r][c]
        for i in range(9):
            if i != c and self.tahta[r][i] == n:
                return True
            if i != r and self.tahta[i][c] == n:
                return True
        br, bc = 3 * (r // 3), 3 * (c // 3)
        for rr in range(br, br + 3):
            for cc in range(bc, bc + 3):
                if (rr, cc) != (r, c) and self.tahta[rr][cc] == n:
                    return True
        return False

    def cizim(self):
        t, H, K = self.tuval, self.HUCRE, self.KENAR
        t.delete("all")
        secili_deger = 0
        if self.secili:
            secili_deger = self.tahta[self.secili[0]][self.secili[1]]

        for r in range(9):
            for c in range(9):
                zemin = "white"
                if self.secili:
                    sr, sc = self.secili
                    if r == sr or c == sc or (r // 3 == sr // 3 and c // 3 == sc // 3):
                        zemin = "#eef2f7"
                    if secili_deger and self.tahta[r][c] == secili_deger:
                        zemin = "#fff3b0"
                    if (r, c) == self.secili:
                        zemin = "#bfdcff"
                if (r, c) in self.hatali:
                    zemin = "#ffc9c9"

                x, y = K + c * H, K + r * H
                t.create_rectangle(x, y, x + H, y + H, fill=zemin, outline="#c8c8c8")

                n = self.tahta[r][c]
                if n:
                    if self.baslangic[r][c]:
                        renk, font = "black", ("Arial", 26, "bold")
                    elif (r, c) in self.ipuclari:
                        renk, font = "#2e8b57", ("Arial", 26)
                    elif self.cakisma_var_mi(r, c):
                        renk, font = "red", ("Arial", 26)
                    else:
                        renk, font = "#1a5fb4", ("Arial", 26)
                    t.create_text(x + H / 2, y + H / 2, text=str(n), font=font, fill=renk)

        # 3x3 kutuları ayıran kalın çizgiler
        for i in range(0, 10, 3):
            p = K + i * H
            t.create_line(K, p, K + self.BOYUT, p, width=3)
            t.create_line(p, K, p, K + self.BOYUT, width=3)


# ---------------------------------------------------------------------------
# Konsol arayüzü - Google Colab, terminal ve ekransız ortamlar için
# ---------------------------------------------------------------------------

YARDIM_METNI = """
Komutlar:
  <satır> <sütun> <sayı>   Örnek: 3 5 7  -> 3. satır 5. sütuna 7 yazar
  <satır> <sütun> 0        Hücreyi siler
  geri                     Son hamleyi geri alır
  ipucu                    Rastgele bir hücreyi doğru değerle doldurur
  kontrol                  Hatalı hücreleri listeler
  coz                      Çözümü gösterir
  yeni [kolay|orta|zor]    Yeni oyun başlatır
  yardim                   Bu yardım metnini gösterir
  cik                      Oyundan çıkar
"""


class KonsolSudoku:
    def __init__(self, zorluk="orta"):
        self.zorluk = zorluk
        self.yeni_oyun()

    def yeni_oyun(self, zorluk=None):
        if zorluk:
            self.zorluk = zorluk
        print(f"\nBulmaca hazırlanıyor ({self.zorluk})...")
        self.baslangic, self.cozum = yeni_bulmaca_uret(ZORLUKLAR[self.zorluk])
        self.tahta = [satir[:] for satir in self.baslangic]
        self.gecmis = []
        self.ipucu_sayisi = 0
        self.baslangic_zamani = time.time()

    def sure_metni(self):
        gecen = int(time.time() - self.baslangic_zamani)
        return f"{gecen // 60:02d}:{gecen % 60:02d}"

    def goster(self):
        cizgi = "  +-------+-------+-------+"
        print("\n    1 2 3   4 5 6   7 8 9")
        print(cizgi)
        for r in range(9):
            satir = f"{r + 1} |"
            for c in range(9):
                n = self.tahta[r][c]
                satir += " " + (str(n) if n else ".")
                if c % 3 == 2:
                    satir += " |"
            print(satir)
            if r % 3 == 2:
                print(cizgi)
        print(f"Süre: {self.sure_metni()}   İpucu: {self.ipucu_sayisi}")

    def hatali_hucreler(self):
        return [(r, c) for r in range(9) for c in range(9)
                if self.tahta[r][c] not in (0, self.cozum[r][c])]

    def kazandi_mi(self):
        return self.tahta == self.cozum

    def komut_isle(self, komut):
        """Bir komutu işler. Oyundan çıkılacaksa False döndürür."""
        parcalar = komut.lower().split()
        if not parcalar:
            return True
        ilk = parcalar[0]

        if ilk in ("cik", "çık", "q", "exit"):
            return False
        if ilk in ("yardim", "yardım", "help", "?"):
            print(YARDIM_METNI)
        elif ilk == "yeni":
            zorluk = parcalar[1] if len(parcalar) > 1 else self.zorluk
            if zorluk not in ZORLUKLAR:
                print("Zorluk: kolay, orta veya zor olmalı.")
            else:
                self.yeni_oyun(zorluk)
                self.goster()
        elif ilk == "geri":
            if self.gecmis:
                r, c, eski = self.gecmis.pop()
                self.tahta[r][c] = eski
                self.goster()
            else:
                print("Geri alınacak hamle yok.")
        elif ilk == "ipucu":
            adaylar = [(r, c) for r in range(9) for c in range(9)
                       if self.tahta[r][c] != self.cozum[r][c]]
            if adaylar:
                r, c = random.choice(adaylar)
                self.tahta[r][c] = self.cozum[r][c]
                self.ipucu_sayisi += 1
                print(f"İpucu: {r + 1}. satır {c + 1}. sütun = {self.cozum[r][c]}")
                self.goster()
        elif ilk == "kontrol":
            hatalar = self.hatali_hucreler()
            if hatalar:
                liste = ", ".join(f"({r + 1},{c + 1})" for r, c in hatalar)
                print(f"{len(hatalar)} hatalı hücre var (satır,sütun): {liste}")
            else:
                print("Şu ana kadar hata yok, devam edin!")
        elif ilk in ("coz", "çöz"):
            self.tahta = [satir[:] for satir in self.cozum]
            self.goster()
            print("Çözüm gösterildi. Yeni oyun için 'yeni' yazın.")
            return True
        elif len(parcalar) == 3 and all(p.isdigit() for p in parcalar):
            r, c, n = (int(p) for p in parcalar)
            if not (1 <= r <= 9 and 1 <= c <= 9 and 0 <= n <= 9):
                print("Satır ve sütun 1-9, sayı 0-9 arasında olmalı.")
            elif self.baslangic[r - 1][c - 1] != 0:
                print("Bu hücre sabit, değiştirilemez.")
            else:
                self.gecmis.append((r - 1, c - 1, self.tahta[r - 1][c - 1]))
                self.tahta[r - 1][c - 1] = n
                self.goster()
                if self.kazandi_mi():
                    print(f"Tebrikler, bulmacayı çözdünüz! Süre: {self.sure_metni()}, "
                          f"ipucu: {self.ipucu_sayisi}")
                    print("Yeni oyun için 'yeni', çıkmak için 'cik' yazın.")
        else:
            print("Anlaşılamadı. Komutlar için 'yardim' yazın.")
        return True


def konsol_oyunu():
    print("=== SUDOKU (konsol modu) ===")
    print("Kolay / orta / zor seçin (boş bırakırsanız orta):")
    try:
        secim = input("Zorluk> ").strip().lower()
    except EOFError:
        return
    oyun = KonsolSudoku(secim if secim in ZORLUKLAR else "orta")
    print(YARDIM_METNI)
    oyun.goster()
    while True:
        try:
            komut = input("\n> ")
        except EOFError:
            break
        if not oyun.komut_isle(komut):
            print("Görüşürüz!")
            break


# ---------------------------------------------------------------------------
# Başlangıç noktası: ekran varsa pencere, yoksa konsol
# ---------------------------------------------------------------------------

def pencere_olustur():
    """Pencere açılabiliyorsa tk.Tk nesnesini, açılamıyorsa None döndürür."""
    if not TKINTER_VAR:
        return None
    try:
        return tk.Tk()
    except tk.TclError:  # "no display name and no $DISPLAY" gibi hatalar
        return None


if __name__ == "__main__":
    pencere = pencere_olustur()
    if pencere is not None:
        SudokuUygulamasi(pencere)
        pencere.mainloop()
    else:
        print("Grafik ekran bulunamadı (Google Colab gibi bir ortam), konsol modu açılıyor.\n")
        konsol_oyunu()
