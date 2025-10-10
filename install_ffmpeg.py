import urllib.request
import zipfile
import os
import sys

def show_progress(block_num, block_size, total_size):
    downloaded = block_num * block_size
    percent = min(100, (downloaded / total_size) * 100)
    mb_downloaded = downloaded / (1024 * 1024)
    mb_total = total_size / (1024 * 1024)
    bar_length = 40
    filled = int(bar_length * percent / 100)
    bar = '█' * filled + '░' * (bar_length - filled)
    print(f'\r[{bar}] {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)', end='', flush=True)

def install_ffmpeg():
    print("FFmpeg indiriliyor...")
    
    # FFmpeg essentials build
    url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    zip_path = "ffmpeg.zip"
    
    try:
        # İndir
        print("İndirme başladı... (yaklaşık 70MB)")
        urllib.request.urlretrieve(url, zip_path, show_progress)
        print("\n✓ İndirme tamamlandı!")
        
        # Zip'i aç
        print("Dosyalar çıkarılıyor...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(".")
        
        # ffmpeg klasörünü bul
        ffmpeg_folder = None
        for item in os.listdir("."):
            if item.startswith("ffmpeg-") and os.path.isdir(item):
                ffmpeg_folder = item
                break
        
        if ffmpeg_folder:
            bin_path = os.path.join(os.getcwd(), ffmpeg_folder, "bin")
            print(f"\n✓ FFmpeg kuruldu!")
            print(f"\nFFmpeg konumu: {bin_path}")
            print("\n--- ÖNEMLİ ---")
            print("FFmpeg'i PATH'e eklemek için:")
            print("1. Windows Arama'da 'Ortam Değişkenleri' yaz")
            print("2. 'Sistem ortam değişkenlerini düzenle' aç")
            print("3. 'Ortam Değişkenleri' butonuna tıkla")
            print("4. 'Path' değişkenini seç ve 'Düzenle' tıkla")
            print("5. 'Yeni' butonuna tıkla ve şu yolu yapıştır:")
            print(f"   {bin_path}")
            print("6. Tamam'a tıkla ve PowerShell'i yeniden başlat")
            print("\nVeya şimdilik sadece bu proje için kullan:")
            print(f"$env:PATH += ';{bin_path}'")
        
        # Temizlik
        os.remove(zip_path)
        print("\n✓ Kurulum tamamlandı!")
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        if os.path.exists(zip_path):
            os.remove(zip_path)

if __name__ == "__main__":
    install_ffmpeg()
