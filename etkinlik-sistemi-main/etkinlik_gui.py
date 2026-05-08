"""
============================================================
  ETKİNLİK SİSTEMİ — Ödeme Yöntemli Tam Sürüm
============================================================
"""
import sys
from datetime import date, timedelta
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QFrame,
    QHeaderView, QLineEdit, QDateEdit, QSpinBox, QMessageBox,
    QGraphicsDropShadowEffect, QComboBox, QGridLayout, QStackedWidget,
    QDoubleSpinBox, QTimeEdit, QScrollArea
)
from PyQt5.QtCore import Qt, QDate, QTime
from PyQt5.QtGui import QColor, QFont, QCursor

from etkinlik_sistemi import EtkinlikYonetimi

# ══════════════════════════════════════════════════════════
#  RENK PALETİ
# ══════════════════════════════════════════════════════════
C = {
    "bg":        "#F8FAFC",  
    "sidebar":   "#FFFFFF",  
    "card":      "#FFFFFF",  
    "card_alt":  "#F1F5F9",  
    "border":    "#E2E8F0",  
    "accent":    "#8B5CF6",  
    "accent_hot": "#F472B6", 
    "danger":    "#EF4444",  
    "success":   "#34D399",  
    "text_dark": "#1E293B",  
    "text_sub":  "#64748B"   
}

def style_input():
    return f"""
        QLineEdit, QDateEdit, QTimeEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
            background-color: #FFFFFF; color: {C['text_dark']};
            border: 1px solid {C['border']}; border-radius: 8px;
            padding: 10px; font-size: 14px;
        }}
        QLineEdit:focus, QDateEdit:focus, QTimeEdit:focus, QComboBox:focus {{
            border: 2px solid {C['accent']};
        }}
        QDateEdit::drop-down, QTimeEdit::drop-down, QComboBox::drop-down {{ border: none; width: 25px; }}
    """

def style_btn(renk):
    return f"""
        QPushButton {{
            background-color: {renk}; color: white;
            border-radius: 8px; padding: 12px; font-weight: bold; font-size: 14px;
        }}
        QPushButton:hover {{ background-color: {renk}CC; }}
    """

def shadow(widget):
    fx = QGraphicsDropShadowEffect(widget)
    fx.setBlurRadius(20)
    fx.setColor(QColor(0, 0, 0, 15)) 
    fx.setOffset(0, 4)
    widget.setGraphicsEffect(fx)

# ══════════════════════════════════════════════════════════
#  ANA PENCERE
# ══════════════════════════════════════════════════════════
class EtkinlikGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎟️ EventPass - Bilet ve Etkinlik Platformu")
        self.setMinimumSize(1250, 850)
        self.setStyleSheet(f"background-color: {C['bg']}; color: {C['text_dark']};")

        self.sistem = EtkinlikYonetimi()
        self._ui_kur()

    def _ui_kur(self):
        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana_lay = QHBoxLayout(merkez)
        ana_lay.setContentsMargins(0, 0, 0, 0)
        ana_lay.setSpacing(0)

        # ─── SOL MENÜ (Sidebar) ───
        sidebar = QFrame()
        sidebar.setFixedWidth(270)
        sidebar.setStyleSheet(f"background-color: {C['sidebar']}; border-right: 1px solid {C['border']};")
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(15, 40, 15, 30)
        
        logo = QLabel("🎟️ EventPass")
        logo.setStyleSheet(f"color: {C['accent']}; font-size: 28px; font-weight: bold; margin-bottom: 40px; border: none;")
        logo.setAlignment(Qt.AlignCenter)
        sb_lay.addWidget(logo)

        self.nav_butonlari = []
        menuler = [
            ("🎭 Etkinlikler (Bilet Al)", 0), 
            ("📅 Yeni Etkinlik Oluştur", 1), 
            ("🛒 Manuel Bilet Satışı", 2), 
            ("📊 Dashboard & Biletler", 3)
        ]
        
        for metin, index in menuler:
            btn = QPushButton(metin)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda ch, i=index: self._sayfa_degistir(i))
            sb_lay.addWidget(btn)
            self.nav_butonlari.append(btn)
            
        sb_lay.addStretch()
        ana_lay.addWidget(sidebar)

        # ─── SAĞ İÇERİK (Stack) ───
        self.stack = QStackedWidget()
        ana_lay.addWidget(self.stack)

        self.sayfa_vitrin = self._sayfa_vitrin_olustur()
        self.sayfa_etkinlik = self._sayfa_etkinlik_olustur()
        self.sayfa_satis = self._sayfa_bilet_satis()
        self.sayfa_dashboard = self._sayfa_dashboard()

        self.stack.addWidget(self.sayfa_vitrin)        
        self.stack.addWidget(self.sayfa_etkinlik)      
        self.stack.addWidget(self.sayfa_satis)         
        self.stack.addWidget(self.sayfa_dashboard)     

        self._sayfa_degistir(0) 

    def _sayfa_degistir(self, index):
        self.stack.setCurrentIndex(index)
        self._refresh_all()
        
        for i, btn in enumerate(self.nav_butonlari):
            if i == index:
                btn.setStyleSheet(f"background-color: rgba(139, 92, 246, 0.15); color: {C['accent']}; text-align: left; padding: 18px; font-size: 15px; border: none; font-weight: bold; border-left: 5px solid {C['accent']}; border-radius: 6px;")
            else:
                btn.setStyleSheet(f"background-color: transparent; color: {C['text_sub']}; text-align: left; padding: 18px; font-size: 15px; border: none; border-left: 5px solid transparent;")

    # ══════════════════════════════════════════════════════════
    #  SAYFA 1: KATEGORİLİ VİTRİN
    # ══════════════════════════════════════════════════════════
    def _sayfa_vitrin_olustur(self):
        sayfa = QWidget()
        ana_v_lay = QVBoxLayout(sayfa)
        ana_v_lay.setContentsMargins(40, 30, 40, 30)
        ana_v_lay.setSpacing(15)

        ana_v_lay.addWidget(QLabel("🎭 Etkinlikler ve Biletler", styleSheet=f"color: {C['text_dark']}; font-size: 28px; font-weight: bold;"))

        kategori_lay = QHBoxLayout()
        kategoriler = ["Tümü", "🎸 Konser", "🎭 Tiyatro", "😂 Stand-Up", "🎨 Atölye"]
        self.kat_butonlari = []
        for kat in kategoriler:
            btn = QPushButton(kat)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda ch, k=kat: self._vitrin_doldur(k))
            kategori_lay.addWidget(btn)
            self.kat_butonlari.append(btn)
        kategori_lay.addStretch()
        ana_v_lay.addLayout(kategori_lay)

        # HIZLI BİLET FORMU (Ödeme Yöntemi Eklendi)
        kisi_kart = QFrame()
        kisi_kart.setStyleSheet(f"background-color: {C['card_alt']}; border-radius: 12px; border: 1px solid {C['border']};")
        shadow(kisi_kart)
        k_lay = QVBoxLayout(kisi_kart)
        k_lay.setContentsMargins(20, 15, 20, 15)
        
        lbl_info = QLabel("Hızlı Bilet İçin Katılımcı ve Ödeme Bilgilerini Doldurun:")
        lbl_info.setStyleSheet(f"color: {C['text_dark']}; font-weight: bold; font-size: 14px;")
        k_lay.addWidget(lbl_info)

        grid_yolcu_hazir = QGridLayout()
        self.inp_o_ad = QLineEdit(styleSheet=style_input(), placeholderText="Ad Soyad")
        self.inp_o_mail = QLineEdit(styleSheet=style_input(), placeholderText="E-Posta")
        self.inp_o_tel = QLineEdit(styleSheet=style_input(), placeholderText="Telefon (05...)")
        
        self.cb_o_bilet_tipi = QComboBox(styleSheet=style_input())
        self.cb_o_bilet_tipi.addItems(["🎫 Standart Bilet (Normal Fiyat)", "🌟 VIP Bilet (2.5x Fiyat)", "🎓 Öğrenci Bileti (%50 İndirim)"])
        
        self.cb_o_odeme = QComboBox(styleSheet=style_input())
        self.cb_o_odeme.addItems(["💳 Kredi/Banka Kartı", "💵 Nakit", "🏦 Havale/EFT"])
        
        # Daha düzenli görünüm için 2 satıra böldük
        grid_yolcu_hazir.addWidget(QLabel("Ad Soyad:"), 0, 0)
        grid_yolcu_hazir.addWidget(self.inp_o_ad, 1, 0)
        grid_yolcu_hazir.addWidget(QLabel("E-Posta:"), 0, 1)
        grid_yolcu_hazir.addWidget(self.inp_o_mail, 1, 1)
        grid_yolcu_hazir.addWidget(QLabel("Telefon (05...):"), 0, 2)
        grid_yolcu_hazir.addWidget(self.inp_o_tel, 1, 2)
        
        grid_yolcu_hazir.addWidget(QLabel("Bilet Türü:"), 2, 0)
        grid_yolcu_hazir.addWidget(self.cb_o_bilet_tipi, 3, 0, 1, 2) # İki sütun kaplar
        grid_yolcu_hazir.addWidget(QLabel("Ödeme Yöntemi:"), 2, 2)
        grid_yolcu_hazir.addWidget(self.cb_o_odeme, 3, 2)

        k_lay.addLayout(grid_yolcu_hazir)
        ana_v_lay.addWidget(kisi_kart)

        self.scroll_vitrin = QScrollArea()
        self.scroll_vitrin.setWidgetResizable(True)
        self.scroll_vitrin.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.icerik_vitrin = QWidget()
        self.icerik_vitrin.setStyleSheet("background: transparent;")
        self.vitrin_lay = QVBoxLayout(self.icerik_vitrin)
        self.vitrin_lay.setContentsMargins(0, 10, 0, 10)
        self.vitrin_lay.setSpacing(15)
        
        self.scroll_vitrin.setWidget(self.icerik_vitrin)
        ana_v_lay.addWidget(self.scroll_vitrin)

        self._vitrin_doldur("Tümü")
        return sayfa

    def _vitrin_doldur(self, secili_kategori):
        for btn in self.kat_butonlari:
            btn.setStyleSheet(f"background-color: {C['accent'] if btn.text() == secili_kategori else C['card']}; color: {'white' if btn.text() == secili_kategori else C['text_sub']}; border: 1px solid {C['border']}; border-radius: 20px; padding: 8px 20px; font-weight: bold;")
            
        while self.vitrin_lay.count():
            item = self.vitrin_lay.takeAt(0)
            widget = item.widget()
            if widget is not None: widget.deleteLater()

        gelecek_tarih = (date.today() + timedelta(days=10)).strftime("%Y-%m-%d")
        hazir_paketler = [
            {"ad": "Yaz Sonu Açık Hava Konseri", "kategori": "🎸 Konser", "mekan": "Harbiye Açıkhava", "tarih": gelecek_tarih, "saat": "21:00", "kapasite": 4000, "fiyat": 600.0, "aciklama": "Sezonun en beklenen açık hava konseri."},
            {"ad": "Modern Tiyatro: Hamlet", "kategori": "🎭 Tiyatro", "mekan": "Zorlu PSM", "tarih": (date.today() + timedelta(days=15)).strftime("%Y-%m-%d"), "saat": "20:00", "kapasite": 2200, "fiyat": 350.0, "aciklama": "Klasik eserin modern ve çarpıcı yorumu."},
            {"ad": "Uluslararası Stand-Up Gecesi", "kategori": "😂 Stand-Up", "mekan": "Bostancı Gösteri Merkezi", "tarih": (date.today() + timedelta(days=5)).strftime("%Y-%m-%d"), "saat": "21:30", "kapasite": 2500, "fiyat": 400.0, "aciklama": "Kahkaha dolu, kesintisiz bir gece."},
            {"ad": "Yaratıcı Seramik Atölyesi", "kategori": "🎨 Atölye", "mekan": "Moda Sanat Evi", "tarih": (date.today() + timedelta(days=3)).strftime("%Y-%m-%d"), "saat": "14:00", "kapasite": 40, "fiyat": 250.0, "aciklama": "Kendi seramiğinizi yapıp boyayın!"}
        ]

        for db_e in self.sistem.etkinlikler:
            hazir_paketler.append({
                "ad": db_e.ad, "kategori": db_e.kategori, "mekan": db_e.mekan, "tarih": db_e.tarih, 
                "saat": db_e.saat, "kapasite": db_e.kapasite, "fiyat": db_e.taban_fiyat, "aciklama": db_e.aciklama
            })

        eklenen_sayisi = 0
        for p in hazir_paketler:
            if secili_kategori != "Tümü" and p["kategori"] != secili_kategori:
                continue 
            
            eklenen_sayisi += 1
            kart = QFrame()
            kart.setStyleSheet(f"background-color: {C['card']}; border-left: 6px solid {C['accent']}; border-radius: 10px; border: 1px solid {C['border']};")
            shadow(kart)
            h_lay = QHBoxLayout(kart)
            h_lay.setContentsMargins(25, 20, 25, 20)

            bilgi_lay = QVBoxLayout()
            lbl_baslik = QLabel(f"{p['kategori']} | {p['ad']}")
            lbl_baslik.setStyleSheet(f"color: {C['text_dark']}; font-size: 18px; font-weight: bold; border: none;")
            
            lbl_detay = QLabel(f"📍 {p['mekan']}   |   📅 {p['tarih']} - {p['saat']}\n💡 {p['aciklama']}")
            lbl_detay.setStyleSheet(f"color: {C['text_sub']}; font-size: 14px; line-height: 1.5; border: none;")
            
            bilgi_lay.addWidget(lbl_baslik)
            bilgi_lay.addWidget(lbl_detay)
            h_lay.addLayout(bilgi_lay)

            fiyat_lay = QVBoxLayout()
            lbl_fiyat = QLabel(f"Biletler:\n{p['fiyat']:,.0f} ₺'den başlıyor")
            lbl_fiyat.setStyleSheet(f"color: {C['success']}; font-weight: bold; font-size: 14px; border: none;")
            lbl_fiyat.setAlignment(Qt.AlignCenter)
            
            btn_sec = QPushButton("Hemen Bilet Al")
            btn_sec.setStyleSheet(style_btn(C['accent']))
            btn_sec.setCursor(Qt.PointingHandCursor)
            btn_sec.clicked.connect(lambda ch, veri=p: self._onerilen_bilet_al(veri))

            fiyat_lay.addWidget(lbl_fiyat)
            fiyat_lay.addWidget(btn_sec)
            h_lay.addLayout(fiyat_lay)
            self.vitrin_lay.addWidget(kart)

        if eklenen_sayisi == 0:
            bos_lbl = QLabel("Bu kategoride şu an planlanmış etkinlik bulunmuyor.")
            bos_lbl.setStyleSheet(f"color: {C['text_sub']}; font-size: 16px;")
            bos_lbl.setAlignment(Qt.AlignCenter)
            self.vitrin_lay.addWidget(bos_lbl)

        self.vitrin_lay.addStretch()

    def _onerilen_bilet_al(self, veri):
        ad = self.inp_o_ad.text().strip()
        mail = self.inp_o_mail.text().strip()
        tel = self.inp_o_tel.text().strip().replace(" ", "")
        bilet_tipi = self.cb_o_bilet_tipi.currentText()
        odeme = self.cb_o_odeme.currentText()

        if not ad or not mail or not tel:
            QMessageBox.warning(self, "Eksik Bilgi", "Lütfen bilet almadan önce üst kısımdaki Katılımcı Bilgilerini doldurun.")
            return

        if "@" not in mail:
            QMessageBox.warning(self, "Hata", "Lütfen geçerli bir e-posta adresi girin.")
            return

        if not tel.isdigit() or not tel.startswith("05") or len(tel) != 11:
            QMessageBox.warning(self, "Hata", "Geçerli bir telefon numarası girin. (05... ile başlayan 11 rakam)")
            return

        hedef_etkinlik = None
        for e in self.sistem.etkinlikler:
            if e.ad == veri["ad"] and e.mekan == veri["mekan"]:
                hedef_etkinlik = e
                break
        
        if not hedef_etkinlik:
            yil, ay, gun = map(int, veri["tarih"].split("-"))
            t_obj = date(yil, ay, gun)
            hedef_etkinlik = self.sistem.etkinlik_olustur(veri["ad"], veri["kategori"], t_obj, veri["saat"], veri["mekan"], veri["kapasite"], veri["fiyat"], veri["aciklama"])

        ok, sonuc = self.sistem.kayit_ve_bilet_yap(ad, mail, tel, hedef_etkinlik, bilet_tipi, odeme)

        if ok:
            QMessageBox.information(self, "Bilet Onaylandı!", f"Tebrikler {ad},\n{veri['ad']} etkinliği için biletiniz hazır!\nTahsil edilen tutar: {sonuc.odenen_tutar:,.2f} ₺\nÖdeme: {odeme}")
            self.inp_o_ad.clear(); self.inp_o_mail.clear(); self.inp_o_tel.clear()
            self._refresh_all()
            self._sayfa_degistir(3) 
        else:
            QMessageBox.warning(self, "Hata", sonuc)

    # ══════════════════════════════════════════════════════════
    #  SAYFA 2: ETKİNLİK OLUŞTUR
    # ══════════════════════════════════════════════════════════
    def _sayfa_etkinlik_olustur(self):
        sayfa = QWidget()
        lay = QVBoxLayout(sayfa)
        lay.setContentsMargins(50, 40, 50, 40)
        lay.setSpacing(20)

        baslik = QLabel("📅 Yeni Etkinlik Oluştur")
        baslik.setStyleSheet(f"color: {C['text_dark']}; font-size: 28px; font-weight: bold;")
        lay.addWidget(baslik)

        kart = QFrame()
        kart.setStyleSheet(f"background: {C['card']}; border-radius: 15px; border: 1px solid {C['border']};")
        shadow(kart)
        grid = QGridLayout(kart)
        grid.setContentsMargins(40, 40, 40, 40)
        grid.setSpacing(20)
        
        self.inp_e_ad = QLineEdit(); self.inp_e_ad.setPlaceholderText("Örn: Rock Festivali"); self.inp_e_ad.setStyleSheet(style_input())
        self.cb_e_kategori = QComboBox()
        self.cb_e_kategori.addItems(["🎸 Konser", "🎭 Tiyatro", "😂 Stand-Up", "🎨 Atölye", "🎪 Festival", "Diğer"])
        self.cb_e_kategori.setStyleSheet(style_input())

        self.cb_mekan = QComboBox()
        self.cb_mekan.setEditable(True)
        self.cb_mekan.addItems(["", "Zorlu PSM", "Harbiye Açıkhava", "KüçükÇiftlik Park", "Volkswagen Arena", "Jolly Joker", "Bostancı Gösteri Merkezi"])
        self.cb_mekan.setStyleSheet(style_input())
        self.cb_mekan.currentTextChanged.connect(self._mekan_kapasite_doldur)

        grid.addWidget(QLabel("Etkinlik Adı:"), 0, 0); grid.addWidget(self.inp_e_ad, 1, 0)
        grid.addWidget(QLabel("Kategori:"), 0, 1); grid.addWidget(self.cb_e_kategori, 1, 1)
        grid.addWidget(QLabel("Mekan (Seç/Yaz):"), 0, 2); grid.addWidget(self.cb_mekan, 1, 2)

        self.inp_e_tarih = QDateEdit()
        self.inp_e_tarih.setCalendarPopup(True); self.inp_e_tarih.setDate(QDate.currentDate().addDays(5)); self.inp_e_tarih.setStyleSheet(style_input())
        self.inp_e_saat = QTimeEdit()
        self.inp_e_saat.setTime(QTime(20, 0)); self.inp_e_saat.setStyleSheet(style_input())

        grid.addWidget(QLabel("Tarih:"), 2, 0); grid.addWidget(self.inp_e_tarih, 3, 0)
        grid.addWidget(QLabel("Saat:"), 2, 1); grid.addWidget(self.inp_e_saat, 3, 1)

        self.inp_e_kap = QSpinBox()
        self.inp_e_kap.setRange(1, 50000); self.inp_e_kap.setValue(100); self.inp_e_kap.setStyleSheet(style_input())
        self.inp_e_fiyat = QDoubleSpinBox()
        self.inp_e_fiyat.setRange(0, 99999); self.inp_e_fiyat.setValue(250.0); self.inp_e_fiyat.setSuffix(" ₺"); self.inp_e_fiyat.setStyleSheet(style_input())

        grid.addWidget(QLabel("Kapasite (Kişi):"), 4, 0); grid.addWidget(self.inp_e_kap, 5, 0)
        grid.addWidget(QLabel("Standart Bilet Fiyatı:"), 4, 1); grid.addWidget(self.inp_e_fiyat, 5, 1)

        self.inp_e_aciklama = QLineEdit()
        self.inp_e_aciklama.setPlaceholderText("Etkinlik hakkında kısa bilgi...")
        self.inp_e_aciklama.setStyleSheet(style_input())
        grid.addWidget(QLabel("Açıklama:"), 6, 0, 1, 3); grid.addWidget(self.inp_e_aciklama, 7, 0, 1, 3)

        lay.addWidget(kart)

        btn_ekle = QPushButton("✔ Etkinliği Yayınla")
        btn_ekle.setStyleSheet(style_btn(C['accent']))
        btn_ekle.setCursor(Qt.PointingHandCursor)
        btn_ekle.clicked.connect(self._etkinlik_ekle)
        lay.addWidget(btn_ekle)
        lay.addStretch()

        return sayfa

    def _mekan_kapasite_doldur(self, metin):
        mekan = metin.strip().lower()
        if "zorlu psm" in mekan: self.inp_e_kap.setValue(2200)
        elif "harbiye" in mekan: self.inp_e_kap.setValue(4000)
        elif "küçükçiftlik" in mekan: self.inp_e_kap.setValue(10000)
        elif "volkswagen" in mekan: self.inp_e_kap.setValue(5800)
        elif "bostancı" in mekan: self.inp_e_kap.setValue(2500)
        elif "jolly joker" in mekan: self.inp_e_kap.setValue(800)

    # ══════════════════════════════════════════════════════════
    #  SAYFA 3: MANUEL SATIŞ (Ödeme Yöntemli)
    # ══════════════════════════════════════════════════════════
    def _sayfa_bilet_satis(self):
        sayfa = QWidget()
        lay = QVBoxLayout(sayfa)
        lay.setContentsMargins(50, 40, 50, 40)
        lay.setSpacing(20)

        baslik = QLabel("🛒 Manuel Bilet Satış Paneli")
        baslik.setStyleSheet(f"color: {C['text_dark']}; font-size: 28px; font-weight: bold;")
        lay.addWidget(baslik)

        kart = QFrame()
        kart.setStyleSheet(f"background: {C['card']}; border-radius: 15px; border: 1px solid {C['border']};")
        shadow(kart)
        form_lay = QVBoxLayout(kart)
        form_lay.setContentsMargins(40, 40, 40, 40)
        form_lay.setSpacing(20)

        lbl1 = QLabel("1. Kayıtlı Etkinlik Seçin:"); lbl1.setStyleSheet("font-weight: bold;")
        form_lay.addWidget(lbl1)
        
        self.cb_etkinlikler = QComboBox()
        self.cb_etkinlikler.setStyleSheet(style_input())
        form_lay.addWidget(self.cb_etkinlikler)
        self.cb_etkinlikler.currentIndexChanged.connect(self._canli_fiyat_guncelle)

        lbl2 = QLabel("2. Katılımcı Adı ve Soyadı:"); lbl2.setStyleSheet("font-weight: bold;")
        form_lay.addWidget(lbl2)
        self.inp_k_ad = QLineEdit()
        self.inp_k_ad.setStyleSheet(style_input())
        form_lay.addWidget(self.inp_k_ad)

        row_iletisim = QHBoxLayout()
        self.inp_k_mail = QLineEdit(); self.inp_k_mail.setPlaceholderText("E-Posta"); self.inp_k_mail.setStyleSheet(style_input())
        self.inp_k_tel = QLineEdit(); self.inp_k_tel.setPlaceholderText("Telefon (05...)"); self.inp_k_tel.setStyleSheet(style_input())
        
        row_iletisim.addWidget(self.inp_k_mail)
        row_iletisim.addWidget(self.inp_k_tel)
        lbl3 = QLabel("3. İletişim Bilgileri:"); lbl3.setStyleSheet("font-weight: bold;")
        form_lay.addWidget(lbl3)
        form_lay.addLayout(row_iletisim)

        lbl4 = QLabel("4. Bilet Tipi ve Ödeme Yöntemi:"); lbl4.setStyleSheet("font-weight: bold;")
        form_lay.addWidget(lbl4)
        
        row_bilet = QHBoxLayout()
        self.cb_bilet_tipi = QComboBox()
        self.cb_bilet_tipi.addItems(["🎫 Standart Bilet", "🌟 VIP Bilet", "🎓 Öğrenci Bileti"])
        self.cb_bilet_tipi.setStyleSheet(style_input())
        self.cb_bilet_tipi.currentIndexChanged.connect(self._canli_fiyat_guncelle)

        self.cb_m_odeme = QComboBox()
        self.cb_m_odeme.addItems(["💳 Kredi/Banka Kartı", "💵 Nakit", "🏦 Havale/EFT"])
        self.cb_m_odeme.setStyleSheet(style_input())
        
        row_bilet.addWidget(self.cb_bilet_tipi)
        row_bilet.addWidget(self.cb_m_odeme)
        form_lay.addLayout(row_bilet)

        self.lbl_canli_fiyat = QLabel("💰 Toplam: 0.00 ₺")
        self.lbl_canli_fiyat.setStyleSheet(f"color: {C['success']}; font-size: 22px; font-weight: bold;")
        form_lay.addWidget(self.lbl_canli_fiyat)

        form_lay.addSpacing(10)
        btn_kayit = QPushButton("🎟️ Bilet Kes ve Tahsil Et")
        btn_kayit.setStyleSheet(style_btn(C['success']))
        btn_kayit.setCursor(Qt.PointingHandCursor)
        btn_kayit.clicked.connect(self._manuel_bilet_kes)
        form_lay.addWidget(btn_kayit)

        lay.addWidget(kart)
        lay.addStretch()
        return sayfa

    def _canli_fiyat_guncelle(self):
        etkinlik = self.cb_etkinlikler.currentData()
        if not etkinlik:
            self.lbl_canli_fiyat.setText("💰 Toplam: 0.00 ₺")
            return
            
        tutar = etkinlik.taban_fiyat
        tip = self.cb_bilet_tipi.currentText()
        
        if "VIP" in tip: tutar *= 2.5
        elif "Öğrenci" in tip: tutar *= 0.5
            
        self.lbl_canli_fiyat.setText(f"💰 Toplam: {tutar:,.2f} ₺")

    def _manuel_bilet_kes(self):
        try:
            etkinlik = self.cb_etkinlikler.currentData()
            ad = self.inp_k_ad.text().strip()
            mail = self.inp_k_mail.text().strip()
            tel = self.inp_k_tel.text().strip().replace(" ", "")
            bilet_tipi = self.cb_bilet_tipi.currentText()
            odeme = self.cb_m_odeme.currentText()
            
            if not etkinlik or not ad or not tel:
                QMessageBox.warning(self, "Hata", "Lütfen ad ve telefon alanlarını doldurun.")
                return

            if "@" not in mail:
                QMessageBox.warning(self, "Hata", "Lütfen geçerli bir e-posta adresi girin.")
                return

            if not tel.isdigit() or not tel.startswith("05") or len(tel) != 11:
                QMessageBox.warning(self, "Hata", "Geçerli bir telefon numarası girin. (05... ile başlayan 11 rakam)")
                return

            ok, sonuc = self.sistem.kayit_ve_bilet_yap(ad, mail, tel, etkinlik, bilet_tipi, odeme)

            if ok:
                QMessageBox.information(self, "Bilet Kesildi!", f"Sayın {ad},\n{etkinlik.ad} biletiniz onaylandı!\nTahsil edilen tutar: {sonuc.odenen_tutar:,.2f} ₺\nÖdeme: {odeme}")
                self.inp_k_ad.clear(); self.inp_k_mail.clear(); self.inp_k_tel.clear()
                self.cb_bilet_tipi.setCurrentIndex(0)
                self.cb_m_odeme.setCurrentIndex(0)
                self._refresh_all()
                self._sayfa_degistir(3) 
            else:
                QMessageBox.warning(self, "Hata", sonuc)
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Bilet kesilirken hata oluştu: {e}")

    # ══════════════════════════════════════════════════════════
    #  SAYFA 4: DASHBOARD & İPTAL
    # ══════════════════════════════════════════════════════════
    def _sayfa_dashboard(self):
        sayfa = QWidget()
        lay = QVBoxLayout(sayfa)
        lay.setContentsMargins(40, 30, 40, 30)
        lay.setSpacing(20)

        baslik = QLabel("📊 Finansal Dashboard & Tüm Biletler")
        baslik.setStyleSheet(f"color: {C['text_dark']}; font-size: 28px; font-weight: bold;")
        lay.addWidget(baslik)

        # İstatistik Kartları
        stat_lay = QHBoxLayout()
        
        kart_etk, self.lbl_stat_etkinlik = self._stat_karti("Toplam Etkinlik", "0", C['accent'])
        kart_bilet, self.lbl_stat_bilet = self._stat_karti("Satılan Bilet", "0", C['success'])
        kart_gelir, self.lbl_stat_gelir = self._stat_karti("Toplam Gelir", "0 ₺", C['accent_hot'])
        
        stat_lay.addWidget(kart_etk)
        stat_lay.addWidget(kart_bilet)
        stat_lay.addWidget(kart_gelir)
        lay.addLayout(stat_lay)

        # Tablo
        self.tablo_biletler = QTableWidget()
        self.tablo_biletler.setColumnCount(6)
        self.tablo_biletler.setHorizontalHeaderLabels(["Bilet ID", "Etkinlik", "Katılımcı", "Bilet Tipi", "Tutar & Ödeme", "İşlemler"])
        self.tablo_biletler.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo_biletler.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tablo_biletler.verticalHeader().setVisible(False)
        self.tablo_biletler.verticalHeader().setDefaultSectionSize(65)
        self.tablo_biletler.setAlternatingRowColors(True)
        
        self.tablo_biletler.setStyleSheet(f"""
            QTableWidget {{ background: {C['card']}; border: 1px solid {C['border']}; border-radius: 10px; font-size: 14px; color: {C['text_dark']}; }}
            QTableWidget::item {{ border-bottom: 1px solid {C['border']}; padding-left: 10px; }}
            QHeaderView::section {{ background-color: #E2E8F0; color: {C['text_dark']}; padding: 15px; font-weight: bold; border: none; font-size: 14px; }}
        """)
        shadow(self.tablo_biletler)
        lay.addWidget(self.tablo_biletler)

        return sayfa

    def _stat_karti(self, baslik, deger, renk):
        kart = QFrame()
        kart.setStyleSheet(f"background-color: {C['card']}; border-radius: 12px; border-bottom: 5px solid {renk}; border-top: 1px solid {C['border']}; border-left: 1px solid {C['border']}; border-right: 1px solid {C['border']};")
        shadow(kart)
        v_lay = QVBoxLayout(kart)
        v_lay.setContentsMargins(25, 25, 25, 25)
        
        lbl_b = QLabel(baslik)
        lbl_b.setStyleSheet(f"color: {C['text_sub']}; font-weight: bold; font-size: 15px;")
        
        lbl_d = QLabel(deger)
        lbl_d.setStyleSheet(f"color: {C['text_dark']}; font-size: 28px; font-weight: bold;")
        
        v_lay.addWidget(lbl_b)
        v_lay.addWidget(lbl_d)
        
        return kart, lbl_d

    # ══════════════════════════════════════════════════════════
    #  ORTAK FONKSİYONLAR
    # ══════════════════════════════════════════════════════════
    def _refresh_all(self):
        self.cb_etkinlikler.blockSignals(True)
        self.cb_etkinlikler.clear()
        for e in self.sistem.etkinlikler:
            fiyat_metni = f"{e.taban_fiyat:,.0f} ₺"
            self.cb_etkinlikler.addItem(f"{e.ad} - {e.mekan} ({e.mevcut_doluluk()}/{e.kapasite}) | Std: {fiyat_metni}", e)
        self.cb_etkinlikler.blockSignals(False)
        self._canli_fiyat_guncelle()

        toplam_gelir = sum([b.odenen_tutar for b in self.sistem.biletler])
        self.lbl_stat_etkinlik.setText(str(len(self.sistem.etkinlikler)))
        self.lbl_stat_bilet.setText(str(len(self.sistem.biletler)))
        self.lbl_stat_gelir.setText(f"{toplam_gelir:,.0f} ₺")

        self.tablo_biletler.setRowCount(0)
        for b in self.sistem.biletler:
            r = self.tablo_biletler.rowCount()
            self.tablo_biletler.insertRow(r)
            
            self.tablo_biletler.setItem(r, 0, QTableWidgetItem(f"#{b.bilet_id}"))
            
            etk_bilgi = f"📌 {b.etkinlik.kategori} | {b.etkinlik.ad}\n📅 {b.etkinlik.tarih} - {b.etkinlik.saat}"
            self.tablo_biletler.setItem(r, 1, QTableWidgetItem(etk_bilgi))
            
            kisi_bilgi = f"👤 {b.katilimci.ad}\n📞 {b.katilimci.telefon}"
            self.tablo_biletler.setItem(r, 2, QTableWidgetItem(kisi_bilgi))
            
            tip_item = QTableWidgetItem(b.bilet_tipi)
            if "VIP" in b.bilet_tipi: tip_item.setForeground(QColor(C['accent_hot']))
            elif "Öğrenci" in b.bilet_tipi: tip_item.setForeground(QColor(C['success']))
            else: tip_item.setForeground(QColor(C['text_dark']))
            self.tablo_biletler.setItem(r, 3, tip_item)
            
            # Tutarın altına ödeme yöntemini ekledik
            tutar_item = QTableWidgetItem(f"{b.odenen_tutar:,.2f} ₺\n({b.odeme_yontemi})")
            tutar_item.setFont(QFont("Arial", 10, QFont.Bold))
            self.tablo_biletler.setItem(r, 4, tutar_item)
            
            btn_w = QWidget()
            b_lay = QHBoxLayout(btn_w)
            b_lay.setContentsMargins(5, 5, 5, 5)
            
            btn_detay = QPushButton("🔍")
            btn_detay.setToolTip("Bileti İncele")
            btn_detay.setStyleSheet(f"background: {C['accent']}; color: white; border-radius: 4px; padding: 5px; font-weight: bold;")
            btn_detay.setCursor(Qt.PointingHandCursor)
            btn_detay.clicked.connect(lambda ch, bilet=b: self._bilet_goster(bilet))
            
            btn_iptal = QPushButton("🗑️")
            btn_iptal.setToolTip("Bileti İptal Et")
            btn_iptal.setStyleSheet(f"background: {C['danger']}; color: white; border-radius: 4px; padding: 5px; font-weight: bold;")
            btn_iptal.setCursor(Qt.PointingHandCursor)
            btn_iptal.clicked.connect(lambda ch, bilet=b: self._bilet_iptal_onay(bilet))
            
            b_lay.addWidget(btn_detay)
            b_lay.addWidget(btn_iptal)
            self.tablo_biletler.setCellWidget(r, 5, btn_w)

        if self.stack.currentIndex() == 0:
            self._vitrin_doldur("Tümü")

    def _bilet_iptal_onay(self, b):
        cevap = QMessageBox.question(self, "İptal Onayı", f"#{b.bilet_id} numaralı bileti iptal etmek istediğinize emin misiniz?\n\nEtkinlik: {b.etkinlik.ad}\nKatılımcı: {b.katilimci.ad}", QMessageBox.Yes | QMessageBox.No)
        if cevap == QMessageBox.Yes:
            ok, mesaj = self.sistem.bilet_iptal_et(b)
            if ok:
                QMessageBox.information(self, "Başarılı", "Bilet iptal edildi ve kontenjan açıldı.")
                self._refresh_all()
            else:
                QMessageBox.critical(self, "Hata", mesaj)

    def _etkinlik_ekle(self):
        try:
            ad = self.inp_e_ad.text().strip()
            kategori = self.cb_e_kategori.currentText().strip()
            mekan = self.cb_mekan.currentText().strip()
            
            if not ad or not mekan:
                QMessageBox.warning(self, "Hata", "Lütfen etkinlik adı ve mekan girin.")
                return
                
            t_obj = self.inp_e_tarih.date()
            t = date(t_obj.year(), t_obj.month(), t_obj.day())
            s = self.inp_e_saat.time().toString("HH:mm")
            
            yeni = self.sistem.etkinlik_olustur(ad, kategori, t, s, mekan, self.inp_e_kap.value(), self.inp_e_fiyat.value(), self.inp_e_aciklama.text().strip())
            
            if yeni:
                self.inp_e_ad.clear()
                self.cb_mekan.setCurrentText("")
                self.inp_e_aciklama.clear()
                self._refresh_all()
                QMessageBox.information(self, "Başarılı", f"'{ad}' etkinliği başarıyla yayınlandı!")
                self._sayfa_degistir(0) 
        except Exception as e:
            QMessageBox.critical(self, "Sistem Hatası", f"Beklenmedik bir hata oluştu: {e}")

    def _bilet_goster(self, b):
        mesaj = f"""
--- BİLET DETAYI (#{b.bilet_id}) ---
🎟️ Etkinlik: {b.etkinlik.kategori} | {b.etkinlik.ad}
📍 Mekan: {b.etkinlik.mekan}
📅 Tarih ve Saat: {b.etkinlik.tarih} | {b.etkinlik.saat}

👤 Katılımcı: {b.katilimci.ad}
✉️ E-Posta: {b.katilimci.email}
📞 Telefon: {b.katilimci.telefon}

🔖 Bilet Sınıfı: {b.bilet_tipi}
💳 Ödeme Yöntemi: {b.odeme_yontemi}
💰 Ödenen Tutar: {b.odenen_tutar:,.2f} ₺
"""
        QMessageBox.information(self, f"Bilet Görüntüleyici", mesaj.strip())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = EtkinlikGUI()
    win.show()
    sys.exit(app.exec_())