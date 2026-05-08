"""
============================================================
  ETKİNLİK SİSTEMİ - Ödeme Yöntemli İş Mantığı
============================================================
"""
import sqlite3
from datetime import date

class Katilimci:
    def __init__(self, katilimci_id, ad, email, telefon):
        self.katilimci_id = katilimci_id
        self.ad = ad
        self.email = email
        self.telefon = telefon

class Etkinlik:
    def __init__(self, etkinlik_id, ad, kategori, tarih, saat, mekan, kapasite, taban_fiyat, aciklama):
        self.etkinlik_id = etkinlik_id
        self.ad = ad
        self.kategori = kategori
        self.tarih = tarih
        self.saat = saat
        self.mekan = mekan
        self.kapasite = kapasite
        self.taban_fiyat = taban_fiyat
        self.aciklama = aciklama
        self.katilimcilar = []

    def katilimci_ekle(self, katilimci):
        if len(self.katilimcilar) < self.kapasite:
            self.katilimcilar.append(katilimci)
            return True, "Başarılı"
        return False, "Kapasite tam dolu!"

    def mevcut_doluluk(self):
        return len(self.katilimcilar)

class Bilet:
    def __init__(self, bilet_id, etkinlik, katilimci, bilet_tipi, odenen_tutar, odeme_yontemi):
        self.bilet_id = bilet_id
        self.etkinlik = etkinlik
        self.katilimci = katilimci
        self.bilet_tipi = bilet_tipi
        self.odenen_tutar = odenen_tutar
        self.odeme_yontemi = odeme_yontemi

class EtkinlikYonetimi:
    def __init__(self):
        self.db_yol = "etkinlik_veritabani.db"
        self.etkinlikler = []
        self.katilimcilar = []
        self.biletler = []
        self.db_kur()
        self.verileri_yukle()

    def db_kur(self):
        try:
            with sqlite3.connect(self.db_yol) as conn:
                cursor = conn.cursor()
                cursor.execute("""CREATE TABLE IF NOT EXISTS etkinlikler 
                                  (id INTEGER PRIMARY KEY, ad TEXT, kategori TEXT, tarih TEXT, saat TEXT, 
                                   mekan TEXT, kapasite INTEGER, taban_fiyat REAL, aciklama TEXT)""")
                cursor.execute("""CREATE TABLE IF NOT EXISTS katilimcilar 
                                  (id INTEGER PRIMARY KEY, ad TEXT, email TEXT, telefon TEXT)""")
                # Ödeme Yöntemi sütunu eklendi
                cursor.execute("""CREATE TABLE IF NOT EXISTS biletler 
                                  (id INTEGER PRIMARY KEY, etkinlik_id INTEGER, katilimci_id INTEGER, 
                                   bilet_tipi TEXT, odenen_tutar REAL, odeme_yontemi TEXT)""")
                conn.commit()
        except Exception as e:
            print(f"Veritabanı kurulum hatası: {e}")

    def verileri_yukle(self):
        self.etkinlikler = []
        self.katilimcilar = []
        self.biletler = []
        try:
            with sqlite3.connect(self.db_yol) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM etkinlikler")
                for row in cursor.fetchall():
                    self.etkinlikler.append(Etkinlik(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]))
                
                cursor.execute("SELECT * FROM katilimcilar")
                for row in cursor.fetchall():
                    self.katilimcilar.append(Katilimci(row[0], row[1], row[2], row[3]))
                
                cursor.execute("SELECT * FROM biletler")
                for row in cursor.fetchall():
                    e = next((x for x in self.etkinlikler if x.etkinlik_id == row[1]), None)
                    k = next((x for x in self.katilimcilar if x.katilimci_id == row[2]), None)
                    if e and k:
                        e.katilimcilar.append(k)
                        self.biletler.append(Bilet(row[0], e, k, row[3], row[4], row[5]))
        except Exception as e:
            print(f"Veri yükleme hatası: {e}")

    def etkinlik_olustur(self, ad, kategori, tarih, saat, mekan, kapasite, taban_fiyat, aciklama):
        try:
            with sqlite3.connect(self.db_yol) as conn:
                cursor = conn.cursor()
                cursor.execute("""INSERT INTO etkinlikler (ad, kategori, tarih, saat, mekan, kapasite, taban_fiyat, aciklama) 
                                  VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", 
                               (ad, kategori, str(tarih), saat, mekan, kapasite, taban_fiyat, aciklama))
                last_id = cursor.lastrowid
                yeni_e = Etkinlik(last_id, ad, kategori, str(tarih), saat, mekan, kapasite, taban_fiyat, aciklama)
                self.etkinlikler.append(yeni_e)
                return yeni_e
        except Exception as e:
            print(f"Etkinlik oluşturma hatası: {e}")
            return None

    def kayit_ve_bilet_yap(self, ad, email, telefon, etkinlik: Etkinlik, bilet_tipi, odeme_yontemi):
        try:
            tutar = etkinlik.taban_fiyat
            if "VIP" in bilet_tipi: tutar *= 2.5
            elif "Öğrenci" in bilet_tipi: tutar *= 0.5
            
            with sqlite3.connect(self.db_yol) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO katilimcilar (ad, email, telefon) VALUES (?, ?, ?)", (ad, email, telefon))
                k_id = cursor.lastrowid
                yeni_k = Katilimci(k_id, ad, email, telefon)
                self.katilimcilar.append(yeni_k)

                basari, mesaj = etkinlik.katilimci_ekle(yeni_k)
                if basari:
                    cursor.execute("INSERT INTO biletler (etkinlik_id, katilimci_id, bilet_tipi, odenen_tutar, odeme_yontemi) VALUES (?, ?, ?, ?, ?)", 
                                   (etkinlik.etkinlik_id, k_id, bilet_tipi, tutar, odeme_yontemi))
                    b_id = cursor.lastrowid
                    yeni_b = Bilet(b_id, etkinlik, yeni_k, bilet_tipi, tutar, odeme_yontemi)
                    self.biletler.append(yeni_b)
                    return True, yeni_b
                return False, mesaj
        except Exception as e:
            return False, f"Bilet işlemi hatası: {e}"

    def bilet_iptal_et(self, bilet: Bilet):
        try:
            with sqlite3.connect(self.db_yol) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM biletler WHERE id = ?", (bilet.bilet_id,))
                conn.commit()
                if bilet in self.biletler:
                    self.biletler.remove(bilet)
                if bilet.katilimci in bilet.etkinlik.katilimcilar:
                    bilet.etkinlik.katilimcilar.remove(bilet.katilimci)
                return True, "Bilet iptal edildi."
        except Exception as e:
            return False, f"İptal sırasında hata: {e}"