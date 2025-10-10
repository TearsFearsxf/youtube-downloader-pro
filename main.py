import customtkinter as ctk
import yt_dlp
import os
import threading
import subprocess
from tkinter import filedialog
import json
import requests
from PIL import Image
from io import BytesIO
import winsound
import pystray
from pystray import MenuItem as item
import sys
from tkinterdnd2 import DND_FILES, TkinterDnD

# FFmpeg yolunu ayarla (EXE için)
def setup_ffmpeg():
    if getattr(sys, 'frozen', False):
        # EXE olarak çalışıyorsa
        base_path = sys._MEIPASS
        ffmpeg_path = os.path.join(base_path, 'ffmpeg', 'bin')
        if os.path.exists(ffmpeg_path):
            os.environ['PATH'] = ffmpeg_path + os.pathsep + os.environ.get('PATH', '')
    else:
        # Normal Python olarak çalışıyorsa
        for item in os.listdir("."):
            if item.startswith("ffmpeg-") and os.path.isdir(item):
                ffmpeg_path = os.path.join(os.getcwd(), item, "bin")
                if os.path.exists(ffmpeg_path):
                    os.environ['PATH'] = ffmpeg_path + os.pathsep + os.environ.get('PATH', '')
                break

setup_ffmpeg()

class YouTubeDownloader(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        self.TkdndVersion = TkinterDnD._require(self)
        
        self.title("YouTube Downloader Pro")
        self.geometry("1000x800")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.last_downloaded_file = None
        self.download_history = []
        self.stop_download = False
        self.current_thread = None
        self.batch_urls = []
        self.current_theme = "dark"
        self.tray_icon = None
        
        # Pencere kapatma olayını yakala
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Keyboard shortcuts
        self.bind("<Control-v>", self.paste_and_preview)
        self.bind("<Control-q>", lambda e: self.quit_app())
        self.bind("<Control-o>", lambda e: self.open_folder())
        self.bind("<Control-l>", lambda e: self.url_entry.focus())
        self.bind("<Escape>", lambda e: self.stop_download_action())
        
        # Ana frame
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Üst bar - Başlık ve Tema
        self.top_frame = ctk.CTkFrame(self.main_frame)
        self.top_frame.pack(pady=10, fill="x", padx=20)
        
        self.title_label = ctk.CTkLabel(self.top_frame, text="🎵 YouTube Downloader Pro", 
                                        font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(side="left", padx=10)
        
        self.theme_switch = ctk.CTkSwitch(self.top_frame, text="🌙 Dark Mode", 
                                          command=self.toggle_theme,
                                          font=ctk.CTkFont(size=12))
        self.theme_switch.pack(side="right", padx=10)
        self.theme_switch.select()
        
        # URL girişi
        self.url_label = ctk.CTkLabel(self.main_frame, text="YouTube Linki (Video veya Playlist):", 
                                      font=ctk.CTkFont(size=14))
        self.url_label.pack(pady=(10, 5))
        
        self.url_frame = ctk.CTkFrame(self.main_frame)
        self.url_frame.pack(pady=5)
        
        self.url_entry = ctk.CTkEntry(self.url_frame, width=500, 
                                      placeholder_text="Link yapıştır veya sürükle-bırak (Ctrl+V)")
        self.url_entry.pack(side="left", padx=5)
        self.url_entry.bind("<KeyRelease>", self.on_url_change)
        
        # Drag & Drop desteği
        self.url_entry.drop_target_register(DND_FILES)
        self.url_entry.dnd_bind('<<Drop>>', self.on_drop)
        
        # Hover efekti için bind
        self.url_entry.bind("<Enter>", lambda e: self.url_entry.configure(border_color="lightblue"))
        self.url_entry.bind("<Leave>", lambda e: self.url_entry.configure(border_color="gray"))
        
        self.preview_btn = ctk.CTkButton(self.url_frame, text="🔍 Önizle", width=90,
                                         command=self.show_preview,
                                         fg_color="#6f42c1", hover_color="#5a32a3")
        self.preview_btn.pack(side="left", padx=5)
        
        self.add_batch_btn = ctk.CTkButton(self.url_frame, text="➕ Listeye Ekle", width=120,
                                           command=self.add_to_batch,
                                           fg_color="#fd7e14", hover_color="#e8590c")
        self.add_batch_btn.pack(side="left", padx=5)
        
        # Önizleme alanı
        self.preview_frame = ctk.CTkFrame(self.main_frame)
        self.preview_frame.pack(pady=10, fill="x", padx=20)
        
        self.thumbnail_label = ctk.CTkLabel(self.preview_frame, text="")
        self.thumbnail_label.pack(side="left", padx=10)
        
        self.info_frame = ctk.CTkFrame(self.preview_frame)
        self.info_frame.pack(side="left", fill="both", expand=True, padx=10)
        
        self.video_title_label = ctk.CTkLabel(self.info_frame, text="", 
                                              font=ctk.CTkFont(size=13, weight="bold"),
                                              wraplength=400, justify="left")
        self.video_title_label.pack(anchor="w", pady=2)
        
        self.video_duration_label = ctk.CTkLabel(self.info_frame, text="",
                                                 font=ctk.CTkFont(size=11))
        self.video_duration_label.pack(anchor="w", pady=2)
        
        self.video_views_label = ctk.CTkLabel(self.info_frame, text="",
                                              font=ctk.CTkFont(size=11))
        self.video_views_label.pack(anchor="w", pady=2)
        
        # Toplu indirme listesi
        self.batch_label = ctk.CTkLabel(self.main_frame, text="Toplu İndirme Listesi:", 
                                        font=ctk.CTkFont(size=12, weight="bold"))
        self.batch_label.pack(pady=(10, 5))
        
        self.batch_frame = ctk.CTkFrame(self.main_frame)
        self.batch_frame.pack(pady=5, fill="x", padx=20)
        
        self.batch_listbox = ctk.CTkTextbox(self.batch_frame, width=700, height=80)
        self.batch_listbox.pack(side="left", padx=5)
        self.batch_listbox.configure(state="disabled")
        
        self.batch_buttons_frame = ctk.CTkFrame(self.batch_frame)
        self.batch_buttons_frame.pack(side="left", padx=5)
        
        self.clear_batch_btn = ctk.CTkButton(self.batch_buttons_frame, text="Temizle", 
                                             width=80, command=self.clear_batch)
        self.clear_batch_btn.pack(pady=2)
        
        self.download_batch_btn = ctk.CTkButton(self.batch_buttons_frame, text="Hepsini İndir", 
                                                width=80, command=self.download_batch)
        self.download_batch_btn.pack(pady=2)
        
        # Kayıt yeri seçimi
        self.path_frame = ctk.CTkFrame(self.main_frame)
        self.path_frame.pack(pady=10, fill="x", padx=20)
        
        self.path_label = ctk.CTkLabel(self.path_frame, text="Kayıt Yeri:", 
                                       font=ctk.CTkFont(size=12))
        self.path_label.pack(side="left", padx=5)
        
        self.output_path = os.path.join(os.getcwd(), "downloads")
        if not os.path.exists(self.output_path):
            os.makedirs(self.output_path)
        
        self.path_entry = ctk.CTkEntry(self.path_frame, width=400)
        self.path_entry.insert(0, self.output_path)
        self.path_entry.pack(side="left", padx=5)
        
        self.browse_btn = ctk.CTkButton(self.path_frame, text="Gözat", width=80,
                                        command=self.browse_folder)
        self.browse_btn.pack(side="left", padx=5)
        
        # Format ve Kalite seçimi
        self.options_frame = ctk.CTkFrame(self.main_frame)
        self.options_frame.pack(pady=15)
        
        # Format seçimi
        self.format_label = ctk.CTkLabel(self.options_frame, text="Format:", 
                                         font=ctk.CTkFont(size=13))
        self.format_label.grid(row=0, column=0, padx=10, pady=5)
        
        self.format_var = ctk.StringVar(value="mp4")
        
        self.mp4_radio = ctk.CTkRadioButton(self.options_frame, text="MP4 (Video)", 
                                            variable=self.format_var, value="mp4",
                                            font=ctk.CTkFont(size=12),
                                            command=self.on_format_change)
        self.mp4_radio.grid(row=0, column=1, padx=10)
        
        self.mp3_radio = ctk.CTkRadioButton(self.options_frame, text="MP3 (Ses)", 
                                            variable=self.format_var, value="mp3",
                                            font=ctk.CTkFont(size=12),
                                            command=self.on_format_change)
        self.mp3_radio.grid(row=0, column=2, padx=10)
        
        # Kalite seçimi
        self.quality_label = ctk.CTkLabel(self.options_frame, text="Kalite:", 
                                          font=ctk.CTkFont(size=13))
        self.quality_label.grid(row=1, column=0, padx=10, pady=5)
        
        self.quality_var = ctk.StringVar(value="best")
        self.quality_menu = ctk.CTkOptionMenu(self.options_frame, 
                                              values=["En İyi", "1080p", "720p", "480p", "360p"],
                                              variable=self.quality_var,
                                              width=150)
        self.quality_menu.grid(row=1, column=1, columnspan=2, padx=10, pady=5)
        
        # Playlist checkbox
        self.playlist_var = ctk.BooleanVar(value=False)
        self.playlist_check = ctk.CTkCheckBox(self.main_frame, 
                                              text="Playlist İndir (Tüm videoları indir)",
                                              variable=self.playlist_var,
                                              font=ctk.CTkFont(size=12))
        self.playlist_check.pack(pady=5)
        
        # İndirme ve Durdur butonları
        self.download_buttons_frame = ctk.CTkFrame(self.main_frame)
        self.download_buttons_frame.pack(pady=15)
        
        self.download_btn = ctk.CTkButton(self.download_buttons_frame, text="⬇️ İndir", 
                                          command=self.start_download,
                                          font=ctk.CTkFont(size=16, weight="bold"),
                                          height=40, width=150,
                                          fg_color="#28a745", hover_color="#218838")
        self.download_btn.pack(side="left", padx=5)
        
        self.stop_btn = ctk.CTkButton(self.download_buttons_frame, text="⏹ Durdur", 
                                      command=self.stop_download_action,
                                      font=ctk.CTkFont(size=16, weight="bold"),
                                      height=40, width=150,
                                      fg_color="#dc3545", hover_color="#c82333",
                                      state="disabled")
        self.stop_btn.pack(side="left", padx=5)
        
        # Progress bar
        self.progress = ctk.CTkProgressBar(self.main_frame, width=600, height=20)
        self.progress.pack(pady=10)
        self.progress.set(0)
        self.progress.configure(progress_color=("green", "lightgreen"))
        
        # Durum mesajı
        self.status_label = ctk.CTkLabel(self.main_frame, text="", 
                                         font=ctk.CTkFont(size=11))
        self.status_label.pack(pady=5)
        
        # Butonlar frame
        self.buttons_frame = ctk.CTkFrame(self.main_frame)
        self.buttons_frame.pack(pady=10)
        
        self.open_file_btn = ctk.CTkButton(self.buttons_frame, text="📄 Dosyayı Aç", 
                                           command=self.open_file,
                                           width=130, state="disabled",
                                           fg_color="#17a2b8", hover_color="#138496")
        self.open_file_btn.pack(side="left", padx=5)
        
        self.open_folder_btn = ctk.CTkButton(self.buttons_frame, text="📁 Klasörü Aç", 
                                             command=self.open_folder,
                                             width=130,
                                             fg_color="#ffc107", hover_color="#e0a800",
                                             text_color="black")
        self.open_folder_btn.pack(side="left", padx=5)
        
        # Geçmiş
        self.history_label = ctk.CTkLabel(self.main_frame, text="İndirme Geçmişi:", 
                                          font=ctk.CTkFont(size=13, weight="bold"))
        self.history_label.pack(pady=(15, 5))
        
        self.history_text = ctk.CTkTextbox(self.main_frame, width=600, height=100)
        self.history_text.pack(pady=5)
        self.history_text.configure(state="disabled")
        
        # Keyboard shortcuts bilgisi
        self.shortcuts_label = ctk.CTkLabel(self.main_frame, 
                                            text="⌨️ Kısayollar: Ctrl+V (Yapıştır&Önizle) | Ctrl+O (Klasör) | Ctrl+L (Link) | ESC (Durdur) | Ctrl+Q (Çıkış)",
                                            font=ctk.CTkFont(size=9),
                                            text_color="gray")
        self.shortcuts_label.pack(pady=5)
    
    def on_drop(self, event):
        # Drag & drop ile link geldiğinde
        data = event.data
        # URL'yi temizle
        if data.startswith('{') and data.endswith('}'):
            data = data[1:-1]
        
        self.url_entry.delete(0, 'end')
        self.url_entry.insert(0, data.strip())
        self.show_preview()
        return event.action
    
    def paste_and_preview(self, event=None):
        # Ctrl+V ile yapıştır ve önizle
        try:
            clipboard = self.clipboard_get()
            if clipboard and ('youtube.com' in clipboard or 'youtu.be' in clipboard):
                self.url_entry.delete(0, 'end')
                self.url_entry.insert(0, clipboard.strip())
                self.show_preview()
        except:
            pass
        return "break"
    
    def on_closing(self):
        # Pencere kapatılırken sistem tray'e gönder
        self.withdraw()
        self.create_tray_icon()
    
    def create_tray_icon(self):
        if self.tray_icon:
            return
        
        # Basit bir ikon oluştur
        image = Image.new('RGB', (64, 64), color='blue')
        
        menu = pystray.Menu(
            item('Göster', self.show_window),
            item('Çıkış', self.quit_app)
        )
        
        self.tray_icon = pystray.Icon("YouTube Downloader", image, "YouTube Downloader Pro", menu)
        
        # Tray icon'u ayrı thread'de çalıştır
        threading.Thread(target=self.tray_icon.run, daemon=True).start()
    
    def show_window(self, icon=None, item=None):
        self.deiconify()
        self.lift()
        self.focus_force()
        if self.tray_icon:
            self.tray_icon.stop()
            self.tray_icon = None
    
    def quit_app(self, icon=None, item=None):
        if self.tray_icon:
            self.tray_icon.stop()
        self.destroy()
        sys.exit(0)
    
    def toggle_theme(self):
        if self.current_theme == "dark":
            ctk.set_appearance_mode("light")
            self.theme_switch.configure(text="☀️ Light Mode")
            self.current_theme = "light"
        else:
            ctk.set_appearance_mode("dark")
            self.theme_switch.configure(text="🌙 Dark Mode")
            self.current_theme = "dark"
    
    def on_url_change(self, event):
        # URL değiştiğinde önizlemeyi temizle
        pass
    
    def show_preview(self):
        url = self.url_entry.get().strip()
        if not url:
            return
        
        # Animasyon efekti
        self.preview_btn.configure(state="disabled", text="⏳")
        self.animate_button(self.preview_btn, ["⏳", "⌛", "⏳", "⌛"])
        
        thread = threading.Thread(target=self.fetch_preview, args=(url,))
        thread.daemon = True
        thread.start()
    
    def animate_button(self, button, symbols, index=0):
        if button.cget("state") == "disabled" and index < len(symbols) * 3:
            button.configure(text=symbols[index % len(symbols)])
            self.after(200, lambda: self.animate_button(button, symbols, index + 1))
    
    def fetch_preview(self, url):
        try:
            ydl_opts = {'quiet': True, 'no_warnings': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                title = info.get('title', 'Bilinmiyor')
                duration = info.get('duration', 0)
                views = info.get('view_count', 0)
                thumbnail_url = info.get('thumbnail', '')
                
                # Süreyi formatla
                minutes = duration // 60
                seconds = duration % 60
                duration_str = f"⏱ Süre: {minutes}:{seconds:02d}"
                
                # Görüntülenme sayısını formatla
                views_str = f"👁 Görüntülenme: {views:,}"
                
                # Thumbnail indir
                if thumbnail_url:
                    response = requests.get(thumbnail_url)
                    img = Image.open(BytesIO(response.content))
                    img = img.resize((120, 90), Image.Resampling.LANCZOS)
                    photo = ctk.CTkImage(light_image=img, dark_image=img, size=(120, 90))
                    self.thumbnail_label.configure(image=photo, text="")
                    self.thumbnail_label.image = photo
                
                self.video_title_label.configure(text=f"📹 {title}")
                self.video_duration_label.configure(text=duration_str)
                self.video_views_label.configure(text=views_str)
                
        except Exception as e:
            self.video_title_label.configure(text=f"❌ Önizleme yüklenemedi: {str(e)[:50]}")
        
        self.preview_btn.configure(state="normal", text="Önizle")
    
    def add_to_batch(self):
        url = self.url_entry.get().strip()
        if url and url not in self.batch_urls:
            self.batch_urls.append(url)
            self.update_batch_list()
            self.url_entry.delete(0, 'end')
    
    def update_batch_list(self):
        self.batch_listbox.configure(state="normal")
        self.batch_listbox.delete("1.0", "end")
        for i, url in enumerate(self.batch_urls, 1):
            self.batch_listbox.insert("end", f"{i}. {url}\n")
        self.batch_listbox.configure(state="disabled")
    
    def clear_batch(self):
        self.batch_urls = []
        self.update_batch_list()
    
    def download_batch(self):
        if not self.batch_urls:
            self.status_label.configure(text="❌ Liste boş!")
            return
        
        format_type = self.format_var.get()
        quality = self.quality_var.get()
        
        self.download_btn.configure(state="disabled")
        self.download_batch_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        
        thread = threading.Thread(target=self.download_batch_videos, 
                                 args=(self.batch_urls.copy(), format_type, quality))
        thread.daemon = True
        thread.start()
    
    def download_batch_videos(self, urls, format_type, quality):
        total = len(urls)
        for i, url in enumerate(urls, 1):
            if self.stop_download:
                break
            
            self.status_label.configure(text=f"Toplu indirme: {i}/{total}")
            self.download_video(url, format_type, quality, False)
        
        self.batch_urls = []
        self.update_batch_list()
        self.download_btn.configure(state="normal")
        self.download_batch_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        
        if not self.stop_download:
            self.play_notification_sound()
            self.status_label.configure(text=f"✓ Toplu indirme tamamlandı! ({total} video)")
    
    def play_notification_sound(self):
        try:
            # Windows bildirim sesi
            winsound.MessageBeep(winsound.MB_OK)
        except:
            pass
    
    def flash_window(self):
        # Pencereyi yanıp söndür (taskbar'da dikkat çek)
        try:
            self.attributes('-topmost', True)
            self.after(100, lambda: self.attributes('-topmost', False))
        except:
            pass
    
    def browse_folder(self):
        folder = filedialog.askdirectory(initialdir=self.output_path)
        if folder:
            self.output_path = folder
            self.path_entry.delete(0, 'end')
            self.path_entry.insert(0, folder)
    
    def on_format_change(self):
        # MP3 seçildiğinde kalite menüsünü devre dışı bırak
        if self.format_var.get() == "mp3":
            self.quality_menu.configure(state="disabled")
        else:
            self.quality_menu.configure(state="normal")
    
    def open_file(self):
        if self.last_downloaded_file and os.path.exists(self.last_downloaded_file):
            os.startfile(self.last_downloaded_file)
    
    def open_folder(self):
        if os.path.exists(self.output_path):
            os.startfile(self.output_path)
    
    def add_to_history(self, title, format_type):
        timestamp = __import__('datetime').datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {title[:50]} - {format_type.upper()}\n"
        self.download_history.append(entry)
        
        self.history_text.configure(state="normal")
        self.history_text.insert("1.0", entry)
        self.history_text.configure(state="disabled")
    
    def stop_download_action(self):
        self.stop_download = True
        self.status_label.configure(text="⏸ İndirme durduruluyor...")
        self.stop_btn.configure(state="disabled")
    
    def progress_hook(self, d):
        # Durdurma kontrolü
        if self.stop_download:
            raise Exception("İndirme kullanıcı tarafından durduruldu")
        
        if d['status'] == 'downloading':
            try:
                # Fragment bazlı indirmeler için
                if 'fragment_index' in d and 'fragment_count' in d:
                    frag_index = d['fragment_index']
                    frag_count = d['fragment_count']
                    percent = (frag_index / frag_count) * 100
                    speed_str = d.get('_speed_str', 'N/A').strip()
                    eta_str = d.get('_eta_str', 'N/A').strip()
                    downloaded = d.get('_downloaded_bytes_str', '0B').strip()
                    total = d.get('_total_bytes_estimate_str', '~?').strip()
                    
                    self.progress.set(percent / 100)
                    status_text = f"İndiriliyor... {percent:.1f}% | {downloaded}/{total} | Hız: {speed_str} | Kalan: {eta_str} (frag {frag_index}/{frag_count})"
                    self.status_label.configure(text=status_text)
                else:
                    # Normal indirmeler için
                    percent_str = d.get('_percent_str', '0%').strip()
                    speed_str = d.get('_speed_str', 'N/A').strip()
                    eta_str = d.get('_eta_str', 'N/A').strip()
                    downloaded = d.get('_downloaded_bytes_str', '0B').strip()
                    total = d.get('_total_bytes_str', '?').strip()
                    
                    percent = float(percent_str.replace('%', ''))
                    self.progress.set(percent / 100)
                    
                    status_text = f"İndiriliyor... {percent_str} | {downloaded}/{total} | Hız: {speed_str} | Kalan: {eta_str}"
                    self.status_label.configure(text=status_text)
            except Exception as e:
                pass
        elif d['status'] == 'finished':
            self.progress.set(1)
            self.status_label.configure(text="✓ İndirme tamamlandı!")
    
    def get_format_string(self, quality, format_type):
        if format_type == "mp3":
            return 'bestaudio/best'
        
        quality_map = {
            "En İyi": "best[ext=mp4]/best",
            "1080p": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best",
            "720p": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best",
            "480p": "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best",
            "360p": "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best",
        }
        return quality_map.get(quality, "best[ext=mp4]/best")
    
    def download_video(self, url, format_type, quality, is_playlist):
        self.stop_download = False
        try:
            self.output_path = self.path_entry.get()
            
            if format_type == "mp3":
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                    'outtmpl': os.path.join(self.output_path, '%(title)s.%(ext)s'),
                    'progress_hooks': [self.progress_hook],
                    'noplaylist': not is_playlist,
                }
            else:
                format_str = self.get_format_string(quality, format_type)
                ydl_opts = {
                    'format': format_str,
                    'outtmpl': os.path.join(self.output_path, '%(title)s.%(ext)s'),
                    'progress_hooks': [self.progress_hook],
                    'noplaylist': not is_playlist,
                }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
                # Playlist mi tek video mu?
                if 'entries' in info:
                    # Playlist
                    count = len(info['entries'])
                    self.status_label.configure(text=f"✓ {count} video indirildi!")
                    self.add_to_history(f"Playlist: {info.get('title', 'Unknown')} ({count} video)", format_type)
                else:
                    # Tek video
                    title = info.get('title', 'Video')
                    self.status_label.configure(text=f"✓ İndirildi: {title[:50]}")
                    self.add_to_history(title, format_type)
                    
                    # Son indirilen dosyayı bul
                    ext = 'mp3' if format_type == 'mp3' else 'mp4'
                    self.last_downloaded_file = os.path.join(self.output_path, f"{title}.{ext}")
                    self.open_file_btn.configure(state="normal")
            
            # Bildirim sesi çal ve animasyon
            if not self.stop_download:
                self.play_notification_sound()
                self.flash_window()
            
            self.download_btn.configure(state="normal", text="✅ İndir")
            self.stop_btn.configure(state="disabled")
            
        except Exception as e:
            error_msg = str(e)
            if "durduruldu" in error_msg.lower():
                self.status_label.configure(text="⏸ İndirme durduruldu!")
                self.progress.set(0)
            elif "ffmpeg" in error_msg.lower():
                self.status_label.configure(text="❌ MP3 için FFmpeg gerekli! README'ye bak")
            else:
                self.status_label.configure(text=f"❌ Hata: {error_msg[:80]}")
            self.download_btn.configure(state="normal", text="İndir")
            self.stop_btn.configure(state="disabled")
            self.progress.set(0)
    
    def start_download(self):
        url = self.url_entry.get().strip()
        
        if not url:
            self.status_label.configure(text="❌ Lütfen bir YouTube linki girin!")
            self.shake_window()
            return
        
        format_type = self.format_var.get()
        quality = self.quality_var.get()
        is_playlist = self.playlist_var.get()
        
        self.download_btn.configure(state="disabled", text="⬇️ İndiriliyor...")
        self.stop_btn.configure(state="normal")
        self.progress.set(0)
        self.status_label.configure(text="🚀 Başlatılıyor...")
        self.open_file_btn.configure(state="disabled")
        
        # Thread ile indirme
        self.current_thread = threading.Thread(target=self.download_video, args=(url, format_type, quality, is_playlist))
        self.current_thread.daemon = True
        self.current_thread.start()
    
    def shake_window(self):
        # Hata animasyonu - pencereyi hafifçe salla
        x = self.winfo_x()
        y = self.winfo_y()
        for i in range(3):
            self.geometry(f"+{x+5}+{y}")
            self.update()
            self.after(50)
            self.geometry(f"+{x-5}+{y}")
            self.update()
            self.after(50)
        self.geometry(f"+{x}+{y}")

if __name__ == "__main__":
    app = YouTubeDownloader()
    app.mainloop()