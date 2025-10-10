# GitHub'a Yükleme Rehberi

## 1️⃣ GitHub'da Repo Oluştur

1. [GitHub](https://github.com) sitesine git
2. Sağ üstte **+** → **New repository** tıkla
3. Repository adı: `youtube-downloader-pro`
4. Description: `Modern GUI ile YouTube video/audio downloader`
5. **Public** seç (portfolyo için)
6. **Create repository** tıkla

## 2️⃣ Projeyi Yükle

PowerShell'de şu komutları çalıştır:

```bash
# Git başlat
git init

# Dosyaları ekle
git add .

# İlk commit
git commit -m "Initial commit: YouTube Downloader Pro with full features"

# GitHub'a bağlan (KULLANICI_ADIN yerine kendi kullanıcı adını yaz)
git remote add origin https://github.com/KULLANICI_ADIN/youtube-downloader-pro.git

# Ana branch'i main yap
git branch -M main

# Yükle
git push -u origin main
```

## 3️⃣ Release Oluştur (EXE için)

1. GitHub repo'na git
2. **Releases** → **Create a new release**
3. Tag: `v1.0.0`
4. Title: `YouTube Downloader Pro v1.0.0`
5. Description:
```
## 🎉 İlk Sürüm!

### Özellikler:
- ✅ MP3/MP4 indirme
- ✅ Playlist desteği
- ✅ Toplu indirme
- ✅ Video önizleme
- ✅ Dark/Light mode
- ✅ Drag & drop
- ✅ Keyboard shortcuts

### İndirme:
Windows için EXE dosyasını indirin ve çalıştırın.
```
6. `dist/YouTubeDownloaderPro.exe` dosyasını sürükle-bırak
7. **Publish release** tıkla

## 4️⃣ README'yi Güncelle

Repo'da README.md'yi aç ve screenshot ekle:
1. Uygulamadan screenshot al
2. GitHub'da **Add file** → **Upload files**
3. `screenshots` klasörü oluştur
4. README.md'de `*(Buraya screenshot ekleyebilirsin)*` yerine:
```markdown
![Ana Ekran](screenshots/main.png)
```

## ✅ Tamamlandı!

Artık projen GitHub'da! 🎉

Portfolio linki: `https://github.com/KULLANICI_ADIN/youtube-downloader-pro`
