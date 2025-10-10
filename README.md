# 🎵 YouTube Downloader Pro

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)](https://www.microsoft.com/windows)

Modern, şık ve özellik dolu GUI ile YouTube videolarını MP3 veya MP4 formatında indirin!

> ⚠️ **Yasal Uyarı:** Bu araç yalnızca eğitim amaçlıdır. YouTube'un kullanım şartlarına uygun kullanın. Telif hakkı korumalı içerikleri indirmek yasaktır.

## ✨ Özellikler

### 📥 İndirme
- 🎥 MP4 (Video) - Kalite seçimi (360p, 480p, 720p, 1080p, En İyi)
- 🎵 MP3 (Ses) - 192 kbps kalite
- 📋 Playlist desteği - Tüm listeyi tek seferde indir
- 📦 Toplu indirme - Birden fazla link ekle, sırayla indir
- ⏸️ Durdurma - İstediğin zaman durdur

### 🎨 Arayüz
- 🌙 Dark/Light mode - Tema değiştirme
- 🔍 Video önizleme - Thumbnail, başlık, süre, görüntülenme
- 📊 Canlı progress bar - Hız, boyut, kalan süre
- 🎯 Drag & Drop - Link sürükle-bırak
- ⌨️ Keyboard shortcuts - Hızlı erişim

### 🔧 Diğer
- 📁 Kayıt yeri seçimi - İstediğin klasöre kaydet
- 📜 İndirme geçmişi - Son indirmeleri gör
- 🔔 Bildirim sesi - İndirme bitince ses
- 🖥️ Sistem tray - Arka planda çalış
- 📄 Dosya/Klasör aç - Hızlı erişim

## 📦 Kurulum

### Yöntem 1: EXE Kullan (Önerilen)
1. `YouTubeDownloaderPro.exe` dosyasını indir
2. Çift tıkla ve kullan
3. Python yüklü olmasına gerek yok!

### Yöntem 2: Python ile Çalıştır
1. Gerekli kütüphaneleri yükle:
```bash
pip install -r requirements.txt
```

2. FFmpeg'i yükle (MP3 için gerekli):
```bash
python install_ffmpeg.py
```

3. Uygulamayı çalıştır:
```bash
python main.py
```

## 🚀 Kullanım

### Temel Kullanım
1. YouTube linkini yapıştır (veya sürükle-bırak)
2. "Önizle" ile video bilgilerini gör
3. Format (MP3/MP4) ve kalite seç
4. "İndir" butonuna tıkla
5. İndirme bitince "Dosyayı Aç" veya "Klasörü Aç"

### Toplu İndirme
1. Link yapıştır
2. "Listeye Ekle" butonuna tıkla
3. Diğer linkleri de ekle
4. "Hepsini İndir" ile tümünü indir

### Playlist İndirme
1. Playlist linkini yapıştır
2. "Playlist İndir" checkbox'ını işaretle
3. "İndir" butonuna tıkla

### Keyboard Shortcuts
- `Ctrl+V` - Yapıştır ve önizle
- `Ctrl+L` - Link kutusuna odaklan
- `Ctrl+O` - Klasörü aç
- `ESC` - İndirmeyi durdur
- `Ctrl+Q` - Uygulamadan çık

## 🛠️ EXE Oluşturma

Kendi EXE'ni oluşturmak için:

```bash
python build_exe.py
```

veya

```bash
build.bat
```

EXE dosyası `dist/YouTubeDownloaderPro.exe` konumunda oluşur.

## 📝 Notlar

- İndirilen dosyalar varsayılan olarak `downloads` klasörüne kaydedilir
- MP3 kalitesi: 192 kbps
- MP4 kalitesi: Seçtiğin kaliteye göre
- FFmpeg MP3 dönüşümü için gereklidir
- Playlist indirirken internet hızına bağlı olarak uzun sürebilir

## 🎯 Sistem Gereksinimleri

- Windows 10/11
- İnternet bağlantısı
- (EXE için) Hiçbir şey gerekmez!
- (Python için) Python 3.8+

## 📸 Ekran Görüntüleri

*(Buraya screenshot ekleyebilirsin)*

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'Add some amazing feature'`)
4. Push yapın (`git push origin feature/amazing-feature`)
5. Pull Request açın

## 🐛 Sorun Giderme

**MP3 indirme çalışmıyor:**
- FFmpeg yüklü mü kontrol et: `ffmpeg -version`
- Yoksa: `python install_ffmpeg.py`

**Video indirme yavaş:**
- İnternet hızını kontrol et
- Daha düşük kalite seç

**EXE çalışmıyor:**
- Windows Defender'ı kontrol et
- Antivirüs'ü geçici kapat

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.

## ⚖️ Yasal Uyarı

Bu araç yalnızca eğitim ve kişisel kullanım amaçlıdır. YouTube'un [Hizmet Şartları](https://www.youtube.com/t/terms)'na uygun kullanın. Telif hakkı korumalı içerikleri izinsiz indirmek yasaktır.

## 🙏 Teşekkürler

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - Video indirme motoru
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern GUI framework
- [FFmpeg](https://ffmpeg.org/) - Medya işleme

---

⭐ Beğendiysen yıldız vermeyi unutma!

Made with ❤️ in Python
