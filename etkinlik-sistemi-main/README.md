# 🎟️ EventPass - Kapsamlı Etkinlik ve Bilet Yönetim Sistemi

![Python Version](https://img.shields.io/badge/Python-3.8+-blue.svg?logo=python&logoColor=white)
![PyQt5](https://img.shields.io/badge/GUI-PyQt5-brightgreen.svg?logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite3-lightgrey.svg?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-success.svg)

EventPass, Python ve PyQt5 kullanılarak sıfırdan geliştirilmiş, modern ve kullanıcı dostu bir masaüstü etkinlik biletleme otomasyonudur. Pastel renk paletiyle tasarlanmış arayüzü sayesinde karmaşık işlemleri basitleştirir. 

Hem son kullanıcılar (bilet alanlar) hem de yöneticiler (etkinlik ve finans takibi yapanlar) için uçtan uca, veritabanı destekli bir çözüm sunar.

---

## 📸 Ekran Görüntüleri

*(Projenin arayüzüne ait görseller)*

### 1. Kategorili Vitrin ve Hızlı Bilet Satışı
<img width="1900" height="1144" alt="Ekran görüntüsü 2026-05-06 204224" src="https://github.com/user-attachments/assets/c9100931-35fc-45d4-aa05-459e2cac8833" />

> *Kullanıcıların Konser, Tiyatro, Stand-Up gibi kategorilerde filtreleme yapabildiği ve tek tıkla bilet alabildiği ana ekran.*

### 2. Finansal Dashboard ve Bilet Yönetimi
<img width="1612" height="653" alt="Ekran görüntüsü 2026-05-06 204257" src="https://github.com/user-attachments/assets/3ff6a239-cbad-4e6c-9b33-1f4c999ba3cf" />


> *Satılan biletlerin, toplam gelirin ve iptal işlemlerinin yönetildiği gerçek zamanlı yönetici paneli.*

### 3. Etkinlik Oluşturma ve Dinamik Kapasite
<img width="1597" height="602" alt="Ekran görüntüsü 2026-05-06 204313" src="https://github.com/user-attachments/assets/0d62052a-9d5a-4214-9301-849dbe44e7d5" />


> *Mekan seçildiğinde kapasitenin otomatik tanımlandığı etkinlik planlama modülü.*

---

## 🚀 Temel Özellikler ve Modüller

Uygulama 4 ana modülden oluşmaktadır:

### 🎭 1. Akıllı Vitrin (Müşteri Ekranı)
* **Kategori Filtreleme:** Etkinlikleri türlerine göre (Atölye, Konser vb.) listeleme.
* **Hızlı Biletleme:** Ad, E-Posta, Telefon bilgileriyle saniyeler içinde bilet oluşturma.
* **Dinamik Fiyatlandırma:** Seçilen bilet tipine göre anlık fiyat değişimi (VIP: 2.5x fiyat, Öğrenci: %50 indirim).

### 📅 2. Etkinlik Planlama
* **Mekan Entegrasyonu:** Zorlu PSM, Harbiye gibi popüler mekanlar seçildiğinde sistemin o mekanın maksimum kapasitesini otomatik olarak ataması.
* Detaylı tarih, saat ve taban fiyat belirleme imkanı.

### 🛒 3. Manuel Satış Modülü
* Yöneticilerin sistem üzerinden manuel bilet kesebildiği ekran.
* **Ödeme Yöntemi Takibi:** Bilet kesilirken ödemenin Kredi/Banka Kartı, Nakit veya Havale/EFT yöntemlerinden hangisiyle alındığının kaydedilmesi.
* Seçimlere göre Canlı Fiyat göstergesi.

### 📊 4. Dashboard ve İptal/İade Yönetimi
* **Finansal Özet:** Toplam etkinlik sayısı, satılan bilet sayısı ve elde edilen toplam gelirin anlık hesaplanması.
* **Bilet İptali:** Herhangi bir biletin iptal edilmesi durumunda, biletin veritabanından silinmesi, gelirin düşülmesi ve **etkinlik kontenjanının otomatik olarak geri açılması**.
* Detaylı Bilet İnceleme (Katılımcı bilgileri, ödeme yöntemi, bilet sınıfı).

---

## 🗄️ Veritabanı Mimarisi

Proje, herhangi bir sunucu kurulumu gerektirmeyen gömülü **SQLite3** altyapısını kullanır. Veritabanı (`etkinlik_veritabani.db`) uygulama ilk çalıştığında otomatik olarak oluşturulur ve 3 ana tablodan oluşur:

1. **`etkinlikler`**: Etkinlik adı, tarihi, saati, mekanı ve kapasitesi.
2. **`katilimcilar`**: Bilet alan kişilerin ad, e-posta ve telefon numarası bilgileri.
3. **`biletler`**: Etkinlik ve Katılımcı ID'lerini bağlayan (Foreign Key mantığı), bilet tipi, ödenen tutar ve **ödeme yöntemi** verilerini tutan ana tablo.

---

## 💻 Kurulum ve Çalıştırma

Projeyi bilgisayarınızda yerel olarak çalıştırmak için aşağıdaki adımları izleyebilirsiniz.

**Ön Koşullar:**
* Python 3.8 veya üzeri bir sürüm.
* İşletim sistemi: Windows, macOS veya Linux.

**Adımlar:**

1. Repoyu bilgisayarınıza klonlayın:
   ```bash
   git clone [https://github.com/KULLANICI_ADINIZ/EventPass.git](https://github.com/KULLANICI_ADINIZ/EventPass.git)
   cd EventPass
