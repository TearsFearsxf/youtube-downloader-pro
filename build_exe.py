"""
YouTube Downloader Pro - EXE Builder
Bu script uygulamayı tek bir EXE dosyasına çevirir
"""
import PyInstaller.__main__
import os
import shutil

print("=" * 60)
print("YouTube Downloader Pro - EXE Builder")
print("=" * 60)

# FFmpeg klasörünü kontrol et
ffmpeg_path = None
ffmpeg_folder = None
for item in os.listdir("."):
    if item.startswith("ffmpeg-") and os.path.isdir(item):
        ffmpeg_folder = item
        ffmpeg_path = os.path.join(item, "bin")
        break

if not ffmpeg_path or not os.path.exists(ffmpeg_path):
    print("\n⚠️  UYARI: FFmpeg bulunamadı!")
    print("   MP3 dönüşümü çalışmayacak.")
    print("   FFmpeg yüklemek için: python install_ffmpeg.py")
    response = input("\n   Yine de devam et? (e/h): ")
    if response.lower() != 'e':
        print("İptal edildi.")
        exit()
    ffmpeg_data = []
else:
    print(f"\n✓ FFmpeg bulundu: {ffmpeg_folder}")
    # FFmpeg dosyalarını ekle
    ffmpeg_data = [f'--add-data={ffmpeg_path};ffmpeg/bin']

# PyInstaller parametreleri
params = [
    'main.py',
    '--name=YouTubeDownloaderPro',
    '--onefile',
    '--windowed',
    '--icon=NONE',
    *ffmpeg_data,
    '--hidden-import=yt_dlp',
    '--hidden-import=customtkinter',
    '--hidden-import=PIL',
    '--hidden-import=requests',
    '--hidden-import=pystray',
    '--hidden-import=tkinterdnd2',
    '--collect-all=customtkinter',
    '--collect-all=tkinterdnd2',
    '--noconfirm',
]

print("\n🚀 EXE oluşturuluyor...")
print("   Bu işlem 2-5 dakika sürebilir...")
print("   Lütfen bekleyin...\n")

try:
    PyInstaller.__main__.run(params)
    
    print("\n" + "=" * 60)
    print("✅ EXE BAŞARIYLA OLUŞTURULDU!")
    print("=" * 60)
    print(f"\n📁 Konum: dist\\YouTubeDownloaderPro.exe")
    
    # Dosya boyutunu göster
    exe_path = "dist\\YouTubeDownloaderPro.exe"
    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print(f"📊 Boyut: {size_mb:.1f} MB")
    
    print("\n💡 KULLANIM:")
    print("   ✓ Sadece .exe dosyasını kopyala")
    print("   ✓ Python yüklü olmasına gerek yok")
    print("   ✓ Tüm kütüphaneler dahil")
    if ffmpeg_path:
        print("   ✓ FFmpeg dahil (MP3 çalışır)")
    else:
        print("   ✗ FFmpeg yok (sadece MP4 çalışır)")
    
    print("\n🎉 Başka bilgisayarda çalıştırmaya hazır!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ HATA: {e}")
    print("Build başarısız oldu.")
