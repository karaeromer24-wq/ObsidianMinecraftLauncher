import os
import json
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import minecraft_launcher_lib

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

CONFIG_FILE = "oxygen_config.json"
MINECRAFT_DIR = minecraft_launcher_lib.utils.get_minecraft_directory()

LANGUAGES = {
    "Türkçe 🇹🇷": "TR",
    "English 🇬🇧": "EN",
    "Русский 🇷🇺": "RU",
    "Deutsch 🇩🇪": "DE",
    "Ελληνικά 🇬🇷": "EL"
}

TRANSLATIONS = {
    "TR": {
        "acc_title": "HESAP SEÇİMİ",
        "ver_title": "SÜRÜM SEÇİMİ",
        "play_btn": "OYUNU BAŞLAT",
        "add_btn": "+ Ekle",
        "del_btn": "Sil",
        "ready": "Hazır",
        "checking": "Dosyalar Kontrol Ediliyor...",
        "downloading": "{version} İndiriliyor...",
        "connecting": "Oyuna Bağlanılıyor...",
        "add_user_title": "Yeni Hesap",
        "add_user_prompt": "Kullanıcı Adı Girin:",
        "del_confirm": "'{user}' hesabını silmek istiyor musunuz?",
        "missing_info": "Lütfen bir hesap ve sürüm seçin!",
        "error": "Hata"
    },
    "EN": {
        "acc_title": "ACCOUNT SELECTION",
        "ver_title": "VERSION SELECTION",
        "play_btn": "PLAY GAME",
        "add_btn": "+ Add",
        "del_btn": "Delete",
        "ready": "Ready",
        "checking": "Checking Files...",
        "downloading": "Downloading {version}...",
        "connecting": "Connecting to Game...",
        "add_user_title": "New Account",
        "add_user_prompt": "Enter Username:",
        "del_confirm": "Do you want to delete account '{user}'?",
        "missing_info": "Please select an account and a version!",
        "error": "Error"
    },
    "RU": {
        "acc_title": "ВЫБОР АККАУНТА",
        "ver_title": "ВЫБОР ВЕРСИИ",
        "play_btn": "ИГРАТЬ",
        "add_btn": "+ Добавить",
        "del_btn": "Удалить",
        "ready": "Готово",
        "checking": "Проверка файлов...",
        "downloading": "Скачивание {version}...",
        "connecting": "Запуск игры...",
        "add_user_title": "Новый аккаунт",
        "add_user_prompt": "Введите имя пользователя:",
        "del_confirm": "Удалить аккаунт '{user}'?",
        "missing_info": "Пожалуйста, выберите аккаунт и версию!",
        "error": "Ошибка"
    },
    "DE": {
        "acc_title": "KONTO AUSWÄHLEN",
        "ver_title": "VERSION AUSWÄHLEN",
        "play_btn": "SPIEL STARTEN",
        "add_btn": "+ Hinzufügen",
        "del_btn": "Löschen",
        "ready": "Bereit",
        "checking": "Dateien werden geprüft...",
        "downloading": "{version} wird heruntergeladen...",
        "connecting": "Spiel wird gestartet...",
        "add_user_title": "Neues Konto",
        "add_user_prompt": "Benutzernamen eingeben:",
        "del_confirm": "Möchten Sie das Konto '{user}' löschen?",
        "missing_info": "Bitte wählen Sie ein Konto und eine Version aus!",
        "error": "Fehler"
    },
    "EL": {
        "acc_title": "ΕΠΙΛΟΓΗ ΛΟΓΑΡΙΑΣΜΟΥ",
        "ver_title": "ΕΠΙΛΟΓΗ ΕΚΔΟΣΗΣ",
        "play_btn": "ΕΝΑΡΞΗ ΠΑΙΧΝΙΔΙΟΥ",
        "add_btn": "+ Προσθήκη",
        "del_btn": "Διαγραφή",
        "ready": "Έτοιμο",
        "checking": "Έλεγχος αρχείων...",
        "downloading": "Lήψη {version}...",
        "connecting": "Έναρξη παιχνιδιού...",
        "add_user_title": "Νέος Λογαριασμός",
        "add_user_prompt": "Εισάγετε όνομα χρήστη:",
        "del_confirm": "Θέλετε να διαγράψετε το λογαριασμό '{user}';",
        "missing_info": "Παρακαλώ επιλέξτε λογαριασμό και έκδοση!",
        "error": "Σφάλμα"
    }
}

class OxygenLauncherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Oxygen Launcher by m3talscull")
        self.root.geometry("480x560")
        self.root.resizable(False, False)
        
        # Light Mode & Açık Mavi Tema Renk Paleti
        self.bg_color = "#F0F4F8"       # Çok açık mavi-gri arka plan
        self.card_bg = "#FFFFFF"        # Beyaz kartlar
        self.card_border = "#D9E2EC"    # Yumuşak gri-mavi kenarlıklar
        self.accent_blue = "#0073E6"     # Ana vurgu rengi (Canlı Açık Mavi)
        self.accent_hover = "#005BB5"    # Buton üzerine gelince koyulaşan mavi
        self.text_dark = "#102A43"      # Koyu lacivert ana metin
        self.text_dim = "#486581"       # İkincil soluk metin
        
        self.root.configure(bg=self.bg_color)

        self.config = self.load_config()
        self.current_lang = self.config.get("language", "TR")

        self.setup_styles()

        top_bar = tk.Frame(root, bg=self.card_bg, highlightbackground=self.card_border, highlightthickness=1)
        top_bar.pack(fill="x", padx=0, pady=(0, 20), ipady=10)

        brand_frame = tk.Frame(top_bar, bg=self.card_bg)
        brand_frame.pack(side="left", padx=20)

        logo_symbol = tk.Label(
            brand_frame, text="O₂", font=("Segoe UI", 18, "bold"), 
            fg=self.accent_blue, bg=self.card_bg
        )
        logo_symbol.pack(side="left", padx=(0, 8))

        logo_text_frame = tk.Frame(brand_frame, bg=self.card_bg)
        logo_text_frame.pack(side="left")

        title_label = tk.Label(
            logo_text_frame, text="OXYGEN", font=("Segoe UI", 14, "bold"), 
            fg=self.text_dark, bg=self.card_bg
        )
        title_label.pack(anchor="w")

        sub_label = tk.Label(
            logo_text_frame, text="LAUNCHER", font=("Segoe UI", 7, "bold"), 
            fg=self.text_dim, bg=self.card_bg
        )
        sub_label.pack(anchor="w", pady=(0, 0))

        lang_frame = tk.Frame(top_bar, bg=self.card_bg)
        lang_frame.pack(side="right", padx=20)

        self.lang_cb = ttk.Combobox(
            lang_frame, values=list(LANGUAGES.keys()), state="readonly", width=12, font=("Segoe UI", 9)
        )
        for name, code in LANGUAGES.items():
            if code == self.current_lang:
                self.lang_cb.set(name)
                break
        self.lang_cb.pack()
        self.lang_cb.bind("<<ComboboxSelected>>", self.change_language)

        container = tk.Frame(root, bg=self.bg_color)
        container.pack(fill="both", expand=True, padx=25)

        self.acc_card = tk.Frame(container, bg=self.card_bg, highlightbackground=self.card_border, highlightthickness=1)
        self.acc_card.pack(fill="x", pady=(0, 15), ipady=8)

        self.lbl_acc_title = tk.Label(self.acc_card, text="", font=("Segoe UI", 8, "bold"), fg=self.accent_blue, bg=self.card_bg)
        self.lbl_acc_title.pack(anchor="w", padx=15, pady=(8, 4))

        acc_inner = tk.Frame(self.acc_card, bg=self.card_bg)
        acc_inner.pack(fill="x", padx=15, pady=(0, 8))

        self.acc_cb = ttk.Combobox(acc_inner, font=("Segoe UI", 10), state="readonly")
        self.acc_cb.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.update_account_list()

        self.btn_add = tk.Button(
            acc_inner, text="", font=("Segoe UI", 9, "bold"),
            bg=self.accent_blue, fg="#FFFFFF", activebackground=self.accent_hover, activeforeground="#FFFFFF",
            relief="flat", bd=0, cursor="hand2", command=self.add_account, padx=10, pady=4
        )
        self.btn_add.pack(side="left", padx=(0, 4))

        self.btn_del = tk.Button(
            acc_inner, text="", font=("Segoe UI", 9, "bold"),
            bg="#FFEBEE", fg="#E53935", activebackground="#FFCDD2", activeforeground="#D32F2F",
            relief="flat", bd=0, cursor="hand2", command=self.delete_account, padx=8, pady=4
        )
        self.btn_del.pack(side="left")

        self.ver_card = tk.Frame(container, bg=self.card_bg, highlightbackground=self.card_border, highlightthickness=1)
        self.ver_card.pack(fill="x", pady=(0, 15), ipady=8)

        self.lbl_ver_title = tk.Label(self.ver_card, text="", font=("Segoe UI", 8, "bold"), fg=self.accent_blue, bg=self.card_bg)
        self.lbl_ver_title.pack(anchor="w", padx=15, pady=(8, 4))

        ver_inner = tk.Frame(self.ver_card, bg=self.card_bg)
        ver_inner.pack(fill="x", padx=15, pady=(0, 8))

        self.version_cb = ttk.Combobox(ver_inner, font=("Segoe UI", 10))
        self.version_cb.pack(fill="x", expand=True)
        self.load_installed_versions()

        bottom_frame = tk.Frame(root, bg=self.bg_color)
        bottom_frame.pack(fill="x", side="bottom", padx=25, pady=(0, 25))

        self.status_label = tk.Label(
            bottom_frame, text="", font=("Segoe UI", 9), fg=self.text_dim, bg=self.bg_color
        )
        self.status_label.pack(pady=(0, 6))

        self.progress = ttk.Progressbar(bottom_frame, orient="horizontal", length=430, mode="determinate")
        self.progress.pack(pady=(0, 12))

        self.launch_btn = tk.Button(
            bottom_frame, text="", font=("Segoe UI", 12, "bold"),
            bg=self.accent_blue, fg="#FFFFFF", activebackground=self.accent_hover, activeforeground="#FFFFFF",
            relief="flat", bd=0, cursor="hand2", command=self.start_launch_thread
        )
        self.launch_btn.pack(fill="x", ipady=10)

        self.apply_translations()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure("TCombobox", 
                        fieldbackground=self.card_bg, 
                        background=self.bg_color, 
                        foreground=self.text_dark,
                        darkcolor=self.card_border,
                        lightcolor=self.card_border,
                        bordercolor=self.card_border,
                        arrowcolor=self.accent_blue,
                        padding=6)
        
        style.configure("TProgressbar", 
                        thickness=6, 
                        troughcolor=self.card_border, 
                        background=self.accent_blue,
                        bordercolor=self.card_bg)

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"last_used_user": "", "accounts": [], "language": "TR"}

    def save_config(self):
        self.config["language"] = self.current_lang
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.config, f, ensure_ascii=False, indent=4)

    def change_language(self, event=None):
        selected_name = self.lang_cb.get()
        self.current_lang = LANGUAGES.get(selected_name, "TR")
        self.save_config()
        self.apply_translations()

    def apply_translations(self):
        t = TRANSLATIONS[self.current_lang]
        self.lbl_acc_title.config(text=t["acc_title"])
        self.lbl_ver_title.config(text=t["ver_title"])
        self.btn_add.config(text=t["add_btn"])
        self.btn_del.config(text=t["del_btn"])
        self.launch_btn.config(text=t["play_btn"])
        self.status_label.config(text=t["ready"])

    def update_account_list(self):
        accounts = self.config.get("accounts", [])
        self.acc_cb['values'] = accounts
        last_user = self.config.get("last_used_user", "")
        if last_user in accounts:
            self.acc_cb.set(last_user)
        elif accounts:
            self.acc_cb.current(0)
        else:
            self.acc_cb.set("")

    def add_account(self):
        t = TRANSLATIONS[self.current_lang]
        new_user = simpledialog.askstring(t["add_user_title"], t["add_user_prompt"], parent=self.root)
        if new_user:
            new_user = new_user.strip()
            if new_user and new_user not in self.config["accounts"]:
                self.config["accounts"].append(new_user)
                self.config["last_used_user"] = new_user
                self.save_config()
                self.update_account_list()
            elif new_user in self.config["accounts"]:
                self.acc_cb.set(new_user)

    def delete_account(self):
        t = TRANSLATIONS[self.current_lang]
        selected = self.acc_cb.get()
        if selected and selected in self.config["accounts"]:
            if messagebox.askyesno("Oxygen Launcher", t["del_confirm"].format(user=selected)):
                self.config["accounts"].remove(selected)
                if self.config.get("last_used_user") == selected:
                    self.config["last_used_user"] = self.config["accounts"][0] if self.config["accounts"] else ""
                self.save_config()
                self.update_account_list()

    def load_installed_versions(self):
        installed_versions = minecraft_launcher_lib.utils.get_installed_versions(MINECRAFT_DIR)
        installed_ids = [v["id"] for v in installed_versions]
        self.version_cb['values'] = installed_ids
        if installed_ids:
            self.version_cb.current(0)
        else:
            self.version_cb.set("1.20.1")

    def update_progress(self, value, max_value):
        if max_value > 0:
            percent = (value / max_value) * 100
            self.progress['value'] = percent
            self.root.update_idletasks()

    def start_launch_thread(self):
        threading.Thread(target=self.launch_game, daemon=True).start()

    def launch_game(self):
        t = TRANSLATIONS[self.current_lang]
        username = self.acc_cb.get().strip()
        version = self.version_cb.get().strip()

        if not username or not version:
            messagebox.showwarning(t["error"], t["missing_info"])
            return

        self.config["last_used_user"] = username
        if username not in self.config["accounts"]:
            self.config["accounts"].append(username)
        self.save_config()

        self.launch_btn.config(state="disabled", bg="#B0BEC5")
        self.status_label.config(text=t["checking"], fg=self.text_dim)

        installed_versions = [v["id"] for v in minecraft_launcher_lib.utils.get_installed_versions(MINECRAFT_DIR)]

        if version not in installed_versions:
            self.status_label.config(text=t["downloading"].format(version=version), fg=self.accent_blue)
            callback = {"setProgress": self.update_progress}
            try:
                minecraft_launcher_lib.install.install_minecraft_version(
                    versionid=version,
                    minecraft_directory=MINECRAFT_DIR,
                    callback=callback
                )
            except Exception as e:
                messagebox.showerror(t["error"], f"Download error:\n{e}")
                self.reset_ui()
                return

        self.status_label.config(text=t["connecting"], fg=self.accent_blue)
        
        options = {"username": username, "uuid": "", "token": ""}

        try:
            minecraft_command = minecraft_launcher_lib.command.get_minecraft_command(
                version=version,
                minecraft_directory=MINECRAFT_DIR,
                options=options
            )
            
            self.root.withdraw()
            process = subprocess.Popen(minecraft_command)
            process.wait()
            
            self.root.deiconify()
            self.reset_ui()

        except Exception as e:
            messagebox.showerror(t["error"], f"Launch error:\n{e}")
            self.root.deiconify()
            self.reset_ui()

    def reset_ui(self):
        t = TRANSLATIONS[self.current_lang]
        self.launch_btn.config(state="normal", bg=self.accent_blue)
        self.status_label.config(text=t["ready"], fg=self.text_dim)
        self.progress['value'] = 0

if __name__ == "__main__":
    root = tk.Tk()
    app = OxygenLauncherGUI(root)
    root.mainloop()