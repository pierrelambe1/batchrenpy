#!/usr/bin/env python3
"""
Application de Renommage Avancé de Fichiers (CustomTkinter & Python Optimisé)
"""

import os
import sys
import re
import random
import string
import shutil
import unicodedata
import threading
from datetime import datetime

# Inclure le dossier local 'lib' s'il existe pour importer customtkinter sans dépendance externe globale
LOCAL_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib")
if os.path.exists(LOCAL_LIB) and LOCAL_LIB not in sys.path:
    sys.path.insert(0, LOCAL_LIB)

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk

# Configuration initiale de CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


# ==============================================================================
# SÉLECTEUR DE FICHIERS ET DOSSIERS CUSTOMTKINTER
# ==============================================================================
class CTkFileDialog(ctk.CTkToplevel):
    """Sélecteur de fichiers et dossiers 100% CustomTkinter assorti au thème."""

    def __init__(self, parent, title: str = "Sélectionner", mode: str = "files", initial_dir: str = None):
        super().__init__(parent)
        self.result = None
        self.mode = mode  # "files" ou "folder"

        self.title(title)
        self.geometry("840x540")
        self.minsize(720, 460)

        self.transient(parent)
        self.grab_set()

        # Initialisation du dossier courant
        if initial_dir and os.path.exists(initial_dir):
            self.current_dir = os.path.abspath(initial_dir)
        else:
            self.current_dir = os.path.expanduser("~")

        # Centrage par rapport au parent
        self.update_idletasks()
        try:
            p_x = parent.winfo_x()
            p_y = parent.winfo_y()
            p_w = parent.winfo_width()
            p_h = parent.winfo_height()
            w, h = 840, 540
            x = p_x + (p_w - w) // 2
            y = p_y + (p_h - h) // 2
            self.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")
        except Exception:
            pass

        self.setup_ui()
        self.load_directory(self.current_dir)

    def setup_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Barre supérieure (Navigation)
        nav_bar = ctk.CTkFrame(self, fg_color="transparent")
        nav_bar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")

        btn_up = ctk.CTkButton(
            nav_bar, text="▲ Dossier parent", width=120, height=32, fg_color="gray30", hover_color="gray25", command=self.go_up
        )
        btn_up.pack(side="left", padx=(0, 6))

        btn_home = ctk.CTkButton(
            nav_bar, text="⌂ Accueil", width=90, height=32, fg_color="gray30", hover_color="gray25", command=self.go_home
        )
        btn_home.pack(side="left", padx=(0, 10))

        self.path_entry = ctk.CTkEntry(nav_bar, height=32)
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.path_entry.bind("<Return>", lambda e: self.on_path_entered())

        btn_refresh = ctk.CTkButton(
            nav_bar, text="↻", width=36, height=32, fg_color="gray30", command=lambda: self.load_directory(self.current_dir)
        )
        btn_refresh.pack(side="right")

        # Panneau latéral (Raccourcis)
        bookmarks_frame = ctk.CTkFrame(self, width=170)
        bookmarks_frame.grid(row=1, column=0, padx=(15, 5), pady=5, sticky="nsew")

        ctk.CTkLabel(bookmarks_frame, text="Raccourcis", font=ctk.CTkFont(weight="bold")).pack(padx=10, pady=(10, 5), anchor="w")

        user_home = os.path.expanduser("~")
        shortcuts = [
            ("Maison", user_home),
            ("Documents", os.path.join(user_home, "Documents")),
            ("Téléchargements", os.path.join(user_home, "Downloads")),
            ("Bureau", os.path.join(user_home, "Desktop")),
            ("Images", os.path.join(user_home, "Pictures")),
            ("Racine (/)", "/")
        ]

        for label, path in shortcuts:
            if os.path.exists(path):
                btn = ctk.CTkButton(
                    bookmarks_frame,
                    text=f" {label}",
                    anchor="w",
                    fg_color="transparent",
                    text_color=("gray10", "gray90"),
                    hover_color=("gray80", "gray25"),
                    height=30,
                    command=lambda p=path: self.load_directory(p)
                )
                btn.pack(fill="x", padx=5, pady=2)

        # Zone centrale (Liste des fichiers & dossiers)
        table_container = ctk.CTkFrame(self)
        table_container.grid(row=1, column=1, padx=(5, 15), pady=5, sticky="nsew")
        table_container.grid_columnconfigure(0, weight=1)
        table_container.grid_rowconfigure(0, weight=1)

        columns = ("icon", "name", "type", "size", "mtime")
        select_mode = "extended" if self.mode == "files" else "browse"
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", selectmode=select_mode)

        self.tree.heading("icon", text="")
        self.tree.heading("name", text="Nom")
        self.tree.heading("type", text="Type")
        self.tree.heading("size", text="Taille")
        self.tree.heading("mtime", text="Modifié le")

        self.tree.column("icon", width=35, anchor="center")
        self.tree.column("name", width=320)
        self.tree.column("type", width=100)
        self.tree.column("size", width=90, anchor="e")
        self.tree.column("mtime", width=140, anchor="center")

        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=(5, 0), pady=5)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 5), pady=5)

        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.bind("<<TreeviewSelect>>", self.on_select_change)

        # Barre inférieure (Boutons d'action)
        bottom_bar = ctk.CTkFrame(self, fg_color="transparent")
        bottom_bar.grid(row=2, column=0, columnspan=2, padx=15, pady=(5, 15), sticky="ew")

        self.info_label = ctk.CTkLabel(bottom_bar, text="0 élément(s) sélectionné(s)", anchor="w")
        self.info_label.pack(side="left", padx=5)

        btn_cancel = ctk.CTkButton(bottom_bar, text="Annuler", fg_color="gray40", hover_color="gray30", command=self.on_cancel)
        btn_cancel.pack(side="right", padx=5)

        action_text = "Sélectionner ce dossier" if self.mode == "folder" else "Valider la sélection"
        self.btn_confirm = ctk.CTkButton(
            bottom_bar, text=action_text, fg_color="#2FA572", hover_color="#1E7B52", font=ctk.CTkFont(weight="bold"), command=self.on_confirm
        )
        self.btn_confirm.pack(side="right", padx=5)

    def load_directory(self, target_dir):
        if not os.path.exists(target_dir) or not os.path.isdir(target_dir):
            return

        self.current_dir = os.path.abspath(target_dir)
        self.path_entry.delete(0, tk.END)
        self.path_entry.insert(0, self.current_dir)

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            entries = os.listdir(self.current_dir)
        except PermissionError:
            self.info_label.configure(text="Accès refusé à ce dossier.")
            return

        folders = []
        files = []

        for e in sorted(entries):
            if e.startswith("."):
                continue  # Masquer les éléments cachés
            full_path = os.path.join(self.current_dir, e)
            try:
                st = os.stat(full_path)
                mtime_str = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
                if os.path.isdir(full_path):
                    folders.append((e, "Dossier", "", mtime_str, full_path))
                else:
                    ext = os.path.splitext(e)[1].lower() or "Fichier"
                    size_b = st.st_size
                    size_str = f"{size_b/1024:.1f} KB" if size_b < 1048576 else f"{size_b/1048576:.1f} MB"
                    files.append((e, ext, size_str, mtime_str, full_path))
            except Exception:
                continue

        for name, ftype, fsize, fmtime, fpath in folders:
            self.tree.insert("", "end", values=("📁", name, ftype, fsize, fmtime), tags=(fpath, "folder"))

        for name, ftype, fsize, fmtime, fpath in files:
            self.tree.insert("", "end", values=("📄", name, ftype, fsize, fmtime), tags=(fpath, "file"))

        self.info_label.configure(text=f"{len(folders)} dossier(s), {len(files)} fichier(s)")

    def go_up(self):
        parent = os.path.dirname(self.current_dir)
        if parent and parent != self.current_dir:
            self.load_directory(parent)

    def go_home(self):
        self.load_directory(os.path.expanduser("~"))

    def on_path_entered(self):
        entered = self.path_entry.get().strip()
        if os.path.exists(entered) and os.path.isdir(entered):
            self.load_directory(entered)

    def on_double_click(self, event):
        item = self.tree.focus()
        if not item:
            return
        item_tags = self.tree.item(item, "tags")
        if not item_tags:
            return
        fpath = item_tags[0]
        ftype = item_tags[1]

        if ftype == "folder":
            self.load_directory(fpath)
        elif ftype == "file" and self.mode == "files":
            self.result = [fpath]
            self.grab_release()
            self.destroy()

    def on_select_change(self, event):
        selected = self.tree.selection()
        if self.mode == "files":
            file_paths = []
            for item in selected:
                tags = self.tree.item(item, "tags")
                if tags and tags[1] == "file":
                    file_paths.append(tags[0])
            self.info_label.configure(text=f"{len(file_paths)} fichier(s) sélectionné(s)")

    def on_confirm(self):
        if self.mode == "folder":
            self.result = self.current_dir
        else:
            selected = self.tree.selection()
            file_paths = []
            for item in selected:
                tags = self.tree.item(item, "tags")
                if tags and tags[1] == "file":
                    file_paths.append(tags[0])
            self.result = file_paths if file_paths else None
        self.grab_release()
        self.destroy()

    def on_cancel(self):
        self.result = None
        self.grab_release()
        self.destroy()

    @classmethod
    def ask_open_files(cls, parent, title: str = "Sélectionner des fichiers") -> list:
        dlg = cls(parent, title=title, mode="files")
        parent.wait_window(dlg)
        return dlg.result or []

    @classmethod
    def ask_directory(cls, parent, title: str = "Sélectionner un dossier") -> str:
        dlg = cls(parent, title=title, mode="folder")
        parent.wait_window(dlg)
        return dlg.result


# ==============================================================================
# BOÎTE DE DIALOGUE DE MESSAGE CUSTOMTKINTER
# ==============================================================================
class CTkMessageDialog(ctk.CTkToplevel):
    """Boîte de dialogue modale moderne stylisée avec CustomTkinter."""

    def __init__(self, parent, title: str, message: str, dialog_type: str = "info", buttons: list = None):
        super().__init__(parent)
        self.result = None

        self.title(title)
        self.geometry("440x220")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        self.update_idletasks()
        try:
            p_x = parent.winfo_x()
            p_y = parent.winfo_y()
            p_w = parent.winfo_width()
            p_h = parent.winfo_height()
            w, h = 440, 220
            x = p_x + (p_w - w) // 2
            y = p_y + (p_h - h) // 2
            self.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")
        except Exception:
            pass

        styles = {
            "info": {"color": "#1F6AA5", "badge": "ℹ", "btn_color": "#1F6AA5"},
            "success": {"color": "#2FA572", "badge": "✓", "btn_color": "#2FA572"},
            "warning": {"color": "#D97706", "badge": "⚠", "btn_color": "#D97706"},
            "error": {"color": "#D32F2F", "badge": "✕", "btn_color": "#D32F2F"},
            "question": {"color": "#6366F1", "badge": "?", "btn_color": "#6366F1"},
        }
        st = styles.get(dialog_type, styles["info"])

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header_frame = ctk.CTkFrame(self, fg_color=st["color"], height=42, corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew")

        badge_label = ctk.CTkLabel(
            header_frame,
            text=f"  {st['badge']}   {title}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white",
            anchor="w"
        )
        badge_label.pack(side="left", padx=15, pady=8)

        body_frame = ctk.CTkFrame(self, fg_color="transparent")
        body_frame.grid(row=1, column=0, padx=20, pady=15, sticky="nsew")

        msg_label = ctk.CTkLabel(
            body_frame,
            text=message,
            font=ctk.CTkFont(size=13),
            wraplength=390,
            justify="center"
        )
        msg_label.pack(expand=True, fill="both")

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, padx=20, pady=(0, 15), sticky="ew")

        if not buttons:
            buttons = [("OK", True, st["btn_color"])]

        for btn_text, btn_val, btn_color in buttons:
            btn = ctk.CTkButton(
                btn_frame,
                text=btn_text,
                fg_color=btn_color,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=110,
                height=32,
                corner_radius=8,
                command=lambda val=btn_val: self._on_click(val)
            )
            btn.pack(side="right", padx=6)

        self.protocol("WM_DELETE_WINDOW", lambda: self._on_click(False))

    def _on_click(self, value):
        self.result = value
        self.grab_release()
        self.destroy()

    @classmethod
    def show_info(cls, parent, title, message):
        dlg = cls(parent, title, message, dialog_type="info", buttons=[("OK", True, "#1F6AA5")])
        parent.wait_window(dlg)
        return dlg.result

    @classmethod
    def show_success(cls, parent, title, message):
        dlg = cls(parent, title, message, dialog_type="success", buttons=[("OK", True, "#2FA572")])
        parent.wait_window(dlg)
        return dlg.result

    @classmethod
    def show_warning(cls, parent, title, message):
        dlg = cls(parent, title, message, dialog_type="warning", buttons=[("OK", True, "#D97706")])
        parent.wait_window(dlg)
        return dlg.result

    @classmethod
    def show_error(cls, parent, title, message):
        dlg = cls(parent, title, message, dialog_type="error", buttons=[("OK", True, "#D32F2F")])
        parent.wait_window(dlg)
        return dlg.result

    @classmethod
    def ask_yes_no(cls, parent, title, message) -> bool:
        dlg = cls(
            parent,
            title,
            message,
            dialog_type="question",
            buttons=[
                ("Non", False, "gray40"),
                ("Oui", True, "#2FA572")
            ]
        )
        parent.wait_window(dlg)
        return bool(dlg.result)


# ==============================================================================
# MOTEUR DE RENOMMAGE (Logique Métier Isolée et Optimisée)
# ==============================================================================
class RenamerEngine:
    """Contient les règles de transformation et la logique de renommage."""

    @staticmethod
    def remove_accents_text(text: str) -> str:
        normalized = unicodedata.normalize('NFD', text)
        return ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')

    @classmethod
    def generate_name(cls, original_name: str, index: int, method: str, options: dict) -> str:
        name_only, ext = os.path.splitext(original_name)
        keep_ext = options.get("keep_extension", True)
        
        prefix = options.get("prefix", "")
        suffix = options.get("suffix", "")

        new_base = name_only

        if method == "aleatoire":
            length = options.get("random_length", 8)
            chars = ""
            if options.get("use_letters", True):
                chars += string.ascii_lowercase
            if options.get("use_uppercase", False):
                chars += string.ascii_uppercase
            if options.get("use_numbers", True):
                chars += string.digits
            if not chars:
                chars = string.ascii_lowercase + string.digits
            new_base = ''.join(random.choice(chars) for _ in range(length))

        elif method == "sequentiel":
            seq_prefix = options.get("seq_prefix", "fichier_")
            start = options.get("start_number", 1)
            digits = options.get("digits", 3)
            num_val = start + index
            new_base = f"{seq_prefix}{num_val:0{digits}d}"

        elif method == "minuscules":
            new_base = name_only.lower()

        elif method == "majuscules":
            new_base = name_only.upper()

        elif method == "titlecase":
            new_base = name_only.title()

        elif method == "camelcase":
            words = re.findall(r'[a-zA-Z0-9]+', cls.remove_accents_text(name_only))
            new_base = ''.join(word.capitalize() for word in words) or name_only

        elif method == "snakecase":
            cleaned = cls.remove_accents_text(name_only)
            s1 = re.sub(r'(?<!^)(?=[A-Z])', '_', cleaned).lower()
            s2 = re.sub(r'[^a-z0-9_]', '_', s1)
            new_base = re.sub(r'_+', '_', s2).strip('_') or "file"

        elif method == "kebabcase":
            cleaned = cls.remove_accents_text(name_only)
            s1 = re.sub(r'(?<!^)(?=[A-Z])', '-', cleaned).lower()
            s2 = re.sub(r'[^a-z0-9-]', '-', s1)
            new_base = re.sub(r'-+', '-', s2).strip('-') or "file"

        elif method == "sans_accents":
            new_base = cls.remove_accents_text(name_only)
            new_base = re.sub(r'[^a-zA-Z0-9._-]', '_', new_base)

        elif method == "sans_espaces":
            new_base = name_only.replace(' ', '_').replace('-', '_')
            new_base = re.sub(r'_+', '_', new_base)

        elif method == "avec_date":
            date_fmt = options.get("date_format", "%Y%m%d")
            date_str = datetime.now().strftime(date_fmt)
            new_base = f"{date_str}_{name_only}"

        elif method == "personnalise":
            pattern = options.get("custom_pattern", "{n}_{orig}")
            start = options.get("start_number", 1)
            date_str = datetime.now().strftime("%Y%m%d")
            
            res = pattern.replace("{n}", str(start + index))
            res = res.replace("{orig}", name_only)
            res = res.replace("{date}", date_str)
            res = res.replace("{ext}", ext.lstrip('.'))
            new_base = res

        if method not in ["sequentiel", "personnalise"]:
            new_base = f"{prefix}{new_base}{suffix}"

        final_name = new_base + ext if keep_ext and ext else new_base
        return final_name

    @staticmethod
    def get_unique_path(target_path: str) -> str:
        """Génère un nom unique si le fichier existe déjà (ex: fichier_1.txt)."""
        if not os.path.exists(target_path):
            return target_path

        base_dir, filename = os.path.split(target_path)
        name, ext = os.path.splitext(filename)
        counter = 1

        while True:
            new_name = f"{name}_{counter}{ext}"
            candidate = os.path.join(base_dir, new_name)
            if not os.path.exists(candidate):
                return candidate
            counter += 1


# ==============================================================================
# INTERFACE GRAPHIQUE CUSTOMTKINTER
# ==============================================================================
class AdvancedFileRenamerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Renommer Pro - Studio Avancé")
        self.geometry("1100x740")
        self.minsize(950, 650)

        # Définir l'icône de l'application
        icon_path = "/usr/share/pixmaps/renommer-pro.png"
        if not os.path.exists(icon_path):
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renommer-pro.png")
        if os.path.exists(icon_path):
            try:
                from PIL import ImageTk
                img_icon = ImageTk.PhotoImage(file=icon_path)
                self.wm_iconphoto(True, img_icon)
            except Exception:
                pass

        self.files = []  # Liste de chemins complets
        self.new_names_map = {}  # {chemin_original: nouveau_nom}
        self.options = {}

        self.setup_layout()
        self.on_method_change("Séquentiel")

    def setup_layout(self):
        # Configuration des grilles principales
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ----------------------------------------------------------------------
        # BARRE LATÉRALE (Sidebar)
        # ----------------------------------------------------------------------
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.sidebar.grid_rowconfigure(6, weight=1)

        # Titre App
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="Renommer Pro",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.subtitle_label = ctk.CTkLabel(
            self.sidebar,
            text="Optimisé avec CustomTkinter",
            font=ctk.CTkFont(size=11, slant="italic"),
            text_color="gray"
        )
        self.subtitle_label.grid(row=1, column=0, padx=20, pady=(0, 20))

        # Carte Statistiques
        self.stats_card = ctk.CTkFrame(self.sidebar, fg_color=("gray85", "gray17"))
        self.stats_card.grid(row=2, column=0, padx=15, pady=10, sticky="ew")

        self.stats_files_label = ctk.CTkLabel(
            self.stats_card,
            text="Fichiers: 0",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.stats_files_label.pack(padx=10, pady=8)

        # Boutons d'action rapide
        self.btn_execute = ctk.CTkButton(
            self.sidebar,
            text="Lancer le Renommage",
            fg_color="#2FA572",
            hover_color="#1E7B52",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.run_rename_process
        )
        self.btn_execute.grid(row=3, column=0, padx=15, pady=(15, 5), sticky="ew")

        self.btn_clear = ctk.CTkButton(
            self.sidebar,
            text="Réinitialiser Tout",
            fg_color="#D32F2F",
            hover_color="#9A0007",
            command=self.clear_all
        )
        self.btn_clear.grid(row=4, column=0, padx=15, pady=5, sticky="ew")

        # Thème & Apparence (Bottom Sidebar)
        self.appearance_label = ctk.CTkLabel(self.sidebar, text="Thème Visuel:", anchor="w")
        self.appearance_label.grid(row=7, column=0, padx=20, pady=(10, 0), sticky="w")

        self.appearance_option = ctk.CTkOptionMenu(
            self.sidebar,
            values=["Dark", "Light", "System"],
            command=self.change_appearance_mode
        )
        self.appearance_option.grid(row=8, column=0, padx=20, pady=(5, 10), sticky="ew")

        self.color_label = ctk.CTkLabel(self.sidebar, text="Couleur d'accent:", anchor="w")
        self.color_label.grid(row=9, column=0, padx=20, pady=(5, 0), sticky="w")

        self.color_option = ctk.CTkOptionMenu(
            self.sidebar,
            values=["blue", "dark-blue", "green"],
            command=self.change_color_theme
        )
        self.color_option.grid(row=10, column=0, padx=20, pady=(5, 20), sticky="ew")

        # ----------------------------------------------------------------------
        # ZONE PRINCIPALE (Tabview)
        # ----------------------------------------------------------------------
        self.tabview = ctk.CTkTabview(self, corner_radius=10)
        self.tabview.grid(row=0, column=1, padx=15, pady=10, sticky="nsew")

        self.tab_files = self.tabview.add("Sélection Fichiers")
        self.tab_rules = self.tabview.add("Règles & Conversion")
        self.tab_preview = self.tabview.add("Aperçu & Exécution")

        self.setup_files_tab()
        self.setup_rules_tab()
        self.setup_preview_tab()

    # --------------------------------------------------------------------------
    # ONGLET 1: SÉLECTION DES FICHIERS
    # --------------------------------------------------------------------------
    def setup_files_tab(self):
        self.tab_files.grid_columnconfigure(0, weight=1)
        self.tab_files.grid_rowconfigure(1, weight=1)

        # Barre d'outils
        toolbar = ctk.CTkFrame(self.tab_files, fg_color="transparent")
        toolbar.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        btn_add_files = ctk.CTkButton(
            toolbar, text="Ajouter Fichiers", command=self.select_files
        )
        btn_add_files.pack(side="left", padx=5)

        btn_add_folder = ctk.CTkButton(
            toolbar, text="Ajouter Dossier", command=self.select_folder
        )
        btn_add_folder.pack(side="left", padx=5)

        btn_remove_selected = ctk.CTkButton(
            toolbar, text="Retirer sélection", fg_color="gray40", command=self.remove_selected_files
        )
        btn_remove_selected.pack(side="left", padx=5)

        # Filtre de recherche
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.filter_file_list())
        search_entry = ctk.CTkEntry(
            toolbar, placeholder_text="Filtrer les fichiers...", textvariable=self.search_var, width=200
        )
        search_entry.pack(side="right", padx=5)

        # Container Treeview personnalisé
        list_container = ctk.CTkFrame(self.tab_files)
        list_container.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        list_container.grid_columnconfigure(0, weight=1)
        list_container.grid_rowconfigure(0, weight=1)

        columns = ("name", "folder", "size")
        self.file_tree = ttk.Treeview(list_container, columns=columns, show="headings", selectmode="extended")
        self.file_tree.heading("name", text="Nom de Fichier")
        self.file_tree.heading("folder", text="Dossier")
        self.file_tree.heading("size", text="Taille")

        self.file_tree.column("name", width=350)
        self.file_tree.column("folder", width=400)
        self.file_tree.column("size", width=100, anchor="e")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2A2D2E", foreground="white", fieldbackground="#2A2D2E", rowheight=28)
        style.map("Treeview", background=[("selected", "#1F6AA5")])
        style.configure("Treeview.Heading", background="#1F1F1F", foreground="white", relief="flat")

        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.file_tree.yview)
        self.file_tree.configure(yscrollcommand=scrollbar.set)

        self.file_tree.grid(row=0, column=0, sticky="nsew", padx=(5, 0), pady=5)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 5), pady=5)

    # --------------------------------------------------------------------------
    # ONGLET 2: RÈGLES DE RENOMMAGE
    # --------------------------------------------------------------------------
    def setup_rules_tab(self):
        self.tab_rules.grid_columnconfigure(0, weight=1)

        # Sélecteur de méthode
        method_frame = ctk.CTkFrame(self.tab_rules)
        method_frame.grid(row=0, column=0, padx=15, pady=10, sticky="ew")

        ctk.CTkLabel(
            method_frame, text="Méthode de Conversion :", font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=15, pady=15)

        self.methods_map = {
            "Séquentiel": "sequentiel",
            "Minuscules (lower)": "minuscules",
            "Majuscules (UPPER)": "majuscules",
            "Titre (Title Case)": "titlecase",
            "CamelCase": "camelcase",
            "snake_case": "snakecase",
            "kebab-case": "kebabcase",
            "Aléatoire (Hash/ID)": "aleatoire",
            "Sans Accents": "sans_accents",
            "Sans Espaces": "sans_espaces",
            "Horodatage Date": "avec_date",
            "Modèle Personnalisé": "personnalise"
        }

        self.method_menu = ctk.CTkOptionMenu(
            method_frame,
            values=list(self.methods_map.keys()),
            command=self.on_method_change,
            width=220
        )
        self.method_menu.pack(side="left", padx=10, pady=15)

        # Frame Dynamique d'Options
        self.options_container = ctk.CTkFrame(self.tab_rules)
        self.options_container.grid(row=1, column=0, padx=15, pady=10, sticky="ew")

        # Globales (Préfixe / Suffixe / Extension)
        global_frame = ctk.CTkFrame(self.tab_rules)
        global_frame.grid(row=2, column=0, padx=15, pady=10, sticky="ew")

        ctk.CTkLabel(global_frame, text="Options Globales :", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=15, pady=(10, 5))

        sub_global = ctk.CTkFrame(global_frame, fg_color="transparent")
        sub_global.pack(fill="x", padx=15, pady=(0, 10))

        ctk.CTkLabel(sub_global, text="Préfixe:").pack(side="left", padx=(0, 5))
        self.entry_prefix = ctk.CTkEntry(sub_global, width=120)
        self.entry_prefix.pack(side="left", padx=(0, 15))

        ctk.CTkLabel(sub_global, text="Suffixe:").pack(side="left", padx=(0, 5))
        self.entry_suffix = ctk.CTkEntry(sub_global, width=120)
        self.entry_suffix.pack(side="left", padx=(0, 15))

        self.var_keep_ext = ctk.CTkCheckBox(sub_global, text="Conserver l'extension", onvalue=True, offvalue=False)
        self.var_keep_ext.select()
        self.var_keep_ext.pack(side="left", padx=10)

        # Bouton Actualiser Aperçu
        btn_gen_preview = ctk.CTkButton(
            self.tab_rules,
            text="Générer / Actualiser l'Aperçu",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.switch_to_preview_tab
        )
        btn_gen_preview.grid(row=3, column=0, padx=15, pady=20)

    def on_method_change(self, selected_label):
        for widget in self.options_container.winfo_children():
            widget.destroy()

        method_key = self.methods_map[selected_label]

        if method_key == "sequentiel":
            ctk.CTkLabel(self.options_container, text="Préfixe séquence:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
            self.opt_seq_prefix = ctk.CTkEntry(self.options_container, width=140)
            self.opt_seq_prefix.insert(0, "fichier_")
            self.opt_seq_prefix.grid(row=0, column=1, padx=10, pady=10)

            ctk.CTkLabel(self.options_container, text="Début:").grid(row=0, column=2, padx=10, pady=10, sticky="w")
            self.opt_start_num = ctk.CTkEntry(self.options_container, width=70)
            self.opt_start_num.insert(0, "1")
            self.opt_start_num.grid(row=0, column=3, padx=10, pady=10)

            ctk.CTkLabel(self.options_container, text="Chiffres padding:").grid(row=0, column=4, padx=10, pady=10, sticky="w")
            self.opt_digits = ctk.CTkEntry(self.options_container, width=70)
            self.opt_digits.insert(0, "3")
            self.opt_digits.grid(row=0, column=5, padx=10, pady=10)

        elif method_key == "aleatoire":
            ctk.CTkLabel(self.options_container, text="Longueur:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
            self.opt_rand_len = ctk.CTkEntry(self.options_container, width=70)
            self.opt_rand_len.insert(0, "8")
            self.opt_rand_len.grid(row=0, column=1, padx=10, pady=10)

            self.var_letters = ctk.CTkCheckBox(self.options_container, text="Lettres (a-z)")
            self.var_letters.select()
            self.var_letters.grid(row=0, column=2, padx=10, pady=10)

            self.var_numbers = ctk.CTkCheckBox(self.options_container, text="Chiffres (0-9)")
            self.var_numbers.select()
            self.var_numbers.grid(row=0, column=3, padx=10, pady=10)

            self.var_uppercase = ctk.CTkCheckBox(self.options_container, text="Majuscules (A-Z)")
            self.var_uppercase.grid(row=0, column=4, padx=10, pady=10)

        elif method_key == "personnalise":
            ctk.CTkLabel(
                self.options_container,
                text="Modèle (Variables: {n} = index, {orig} = nom d'origine, {date} = date, {ext} = ext):"
            ).grid(row=0, column=0, columnspan=4, padx=10, pady=(10, 5), sticky="w")

            self.opt_custom_pattern = ctk.CTkEntry(self.options_container, width=450)
            self.opt_custom_pattern.insert(0, "{date}_{n}_{orig}")
            self.opt_custom_pattern.grid(row=1, column=0, columnspan=3, padx=10, pady=(0, 10), sticky="ew")

            ctk.CTkLabel(self.options_container, text="Index de départ:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
            self.opt_custom_start = ctk.CTkEntry(self.options_container, width=70)
            self.opt_custom_start.insert(0, "1")
            self.opt_custom_start.grid(row=2, column=1, padx=10, pady=5, sticky="w")

        else:
            ctk.CTkLabel(
                self.options_container,
                text="Aucune option spécifique requise pour cette méthode.",
                text_color="gray"
            ).pack(padx=20, pady=15)

    # --------------------------------------------------------------------------
    # ONGLET 3: APERÇU ET EXÉCUTION
    # --------------------------------------------------------------------------
    def setup_preview_tab(self):
        self.tab_preview.grid_columnconfigure(0, weight=1)
        self.tab_preview.grid_rowconfigure(1, weight=1)

        # Mode d'action (Renommer sur place VS Copier)
        mode_frame = ctk.CTkFrame(self.tab_preview)
        mode_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(mode_frame, text="Mode d'Exécution :", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=15, pady=10)

        self.mode_var = tk.StringVar(value="inplace")
        r_inplace = ctk.CTkRadioButton(mode_frame, text="Renommer sur place (In-Place)", variable=self.mode_var, value="inplace")
        r_inplace.pack(side="left", padx=15)

        r_copy = ctk.CTkRadioButton(mode_frame, text="Copier vers dossier destination", variable=self.mode_var, value="copy")
        r_copy.pack(side="left", padx=15)

        # Zone d'aperçu comparative
        preview_container = ctk.CTkFrame(self.tab_preview)
        preview_container.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        preview_container.grid_columnconfigure(0, weight=1)
        preview_container.grid_rowconfigure(0, weight=1)

        prev_columns = ("original", "new_name", "status")
        self.preview_tree = ttk.Treeview(preview_container, columns=prev_columns, show="headings")
        self.preview_tree.heading("original", text="Nom Original")
        self.preview_tree.heading("new_name", text="Nouveau Nom Proposé")
        self.preview_tree.heading("status", text="Statut")

        self.preview_tree.column("original", width=380)
        self.preview_tree.column("new_name", width=380)
        self.preview_tree.column("status", width=120, anchor="center")

        prev_scrollbar = ttk.Scrollbar(preview_container, orient="vertical", command=self.preview_tree.yview)
        self.preview_tree.configure(yscrollcommand=prev_scrollbar.set)

        self.preview_tree.grid(row=0, column=0, sticky="nsew", padx=(5, 0), pady=5)
        prev_scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 5), pady=5)

        # Progression & Console de Log
        bottom_frame = ctk.CTkFrame(self.tab_preview)
        bottom_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        bottom_frame.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(bottom_frame)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=0, column=0, padx=15, pady=(10, 5), sticky="ew")

        self.log_textbox = ctk.CTkTextbox(bottom_frame, height=80, font=ctk.CTkFont(family="Consolas", size=11))
        self.log_textbox.grid(row=1, column=0, padx=15, pady=(5, 10), sticky="ew")

    # --------------------------------------------------------------------------
    # LOGIQUE D'INTERFACE ET GESTION DES ÉVÉNEMENTS
    # --------------------------------------------------------------------------
    def select_files(self):
        files = CTkFileDialog.ask_open_files(self, title="Sélectionner des fichiers")
        if files:
            self.add_files(files)

    def select_folder(self):
        folder = CTkFileDialog.ask_directory(self, title="Sélectionner un dossier")
        if folder:
            new_files = []
            for root_dir, _, filenames in os.walk(folder):
                for f in filenames:
                    new_files.append(os.path.join(root_dir, f))
            self.add_files(new_files)

    def add_files(self, file_paths):
        for path in file_paths:
            if os.path.isfile(path) and path not in self.files:
                self.files.append(path)
        self.update_file_list()

    def remove_selected_files(self):
        selected_items = self.file_tree.selection()
        if not selected_items:
            return
        
        paths_to_remove = [self.file_tree.item(item)['values'][1] + "/" + self.file_tree.item(item)['values'][0] for item in selected_items]
        self.files = [f for f in self.files if f not in paths_to_remove]
        self.update_file_list()

    def update_file_list(self):
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)

        search_query = self.search_var.get().lower() if hasattr(self, 'search_var') else ""

        for fpath in self.files:
            fname = os.path.basename(fpath)
            folder = os.path.dirname(fpath)
            
            if search_query and search_query not in fname.lower():
                continue

            try:
                size_bytes = os.path.getsize(fpath)
                size_str = f"{size_bytes / 1024:.1f} KB" if size_bytes < 1048576 else f"{size_bytes / 1048576:.1f} MB"
            except Exception:
                size_str = "N/A"

            self.file_tree.insert("", "end", values=(fname, folder, size_str))

        self.stats_files_label.configure(text=f"Fichiers: {len(self.files)}")

    def filter_file_list(self):
        self.update_file_list()

    def collect_options(self) -> dict:
        selected_label = self.method_menu.get()
        method_key = self.methods_map[selected_label]

        opts = {
            "method": method_key,
            "prefix": self.entry_prefix.get(),
            "suffix": self.entry_suffix.get(),
            "keep_extension": self.var_keep_ext.get()
        }

        if method_key == "sequentiel":
            opts["seq_prefix"] = getattr(self, "opt_seq_prefix", None).get() if hasattr(self, "opt_seq_prefix") else "fichier_"
            try:
                opts["start_number"] = int(self.opt_start_num.get())
            except ValueError:
                opts["start_number"] = 1
            try:
                opts["digits"] = int(self.opt_digits.get())
            except ValueError:
                opts["digits"] = 3

        elif method_key == "aleatoire":
            try:
                opts["random_length"] = int(self.opt_rand_len.get())
            except ValueError:
                opts["random_length"] = 8
            opts["use_letters"] = self.var_letters.get()
            opts["use_numbers"] = self.var_numbers.get()
            opts["use_uppercase"] = self.var_uppercase.get()

        elif method_key == "personnalise":
            opts["custom_pattern"] = self.opt_custom_pattern.get() if hasattr(self, "opt_custom_pattern") else "{orig}"
            try:
                opts["start_number"] = int(self.opt_custom_start.get())
            except ValueError:
                opts["start_number"] = 1

        return opts

    def generate_preview(self):
        if not self.files:
            return

        opts = self.collect_options()
        self.new_names_map.clear()

        for item in self.preview_tree.get_children():
            self.preview_tree.delete(item)

        for i, fpath in enumerate(self.files):
            orig_name = os.path.basename(fpath)
            new_name = RenamerEngine.generate_name(orig_name, i, opts["method"], opts)
            self.new_names_map[fpath] = new_name

            status = "Ready" if orig_name != new_name else "Inchangé"
            self.preview_tree.insert("", "end", values=(orig_name, new_name, status))

    def switch_to_preview_tab(self):
        if not self.files:
            CTkMessageDialog.show_warning(self, "Fichiers manquants", "Veuillez sélectionner au moins un fichier.")
            return
        self.generate_preview()
        self.tabview.set("Aperçu & Exécution")

    def run_rename_process(self):
        if not self.files:
            CTkMessageDialog.show_warning(self, "Aucun fichier", "Veuillez sélectionner des fichiers d'abord.")
            return

        self.generate_preview()
        mode = self.mode_var.get()

        dest_dir = None
        if mode == "copy":
            dest_dir = CTkFileDialog.ask_directory(self, title="Dossier de destination pour la copie")
            if not dest_dir:
                return

        action_name = "Renommage sur place" if mode == "inplace" else "Copie"
        confirm = CTkMessageDialog.ask_yes_no(
            self,
            "Confirmation de l'action",
            f"Voulez-vous lancer l'opération ({action_name}) pour les {len(self.new_names_map)} fichiers ?"
        )
        if not confirm:
            return

        threading.Thread(target=self._execute_worker, args=(mode, dest_dir), daemon=True).start()

    def _execute_worker(self, mode: str, dest_dir: str):
        total = len(self.new_names_map)
        success_count = 0
        self.log_textbox.delete("1.0", tk.END)

        for i, (orig_path, new_name) in enumerate(self.new_names_map.items()):
            orig_dir, orig_file = os.path.split(orig_path)
            target_dir = dest_dir if mode == "copy" else orig_dir
            target_path = os.path.join(target_dir, new_name)

            try:
                if mode == "copy":
                    final_target = RenamerEngine.get_unique_path(target_path)
                    shutil.copy2(orig_path, final_target)
                    msg = f"✓ Copié: {orig_file} -> {os.path.basename(final_target)}\n"
                else:
                    if orig_path != target_path:
                        final_target = RenamerEngine.get_unique_path(target_path)
                        os.rename(orig_path, final_target)
                        msg = f"✓ Renommé: {orig_file} -> {os.path.basename(final_target)}\n"
                    else:
                        msg = f"• Ignoré (nom identique): {orig_file}\n"

                success_count += 1
            except Exception as e:
                msg = f"❌ Erreur sur {orig_file}: {str(e)}\n"

            self.log_textbox.insert(tk.END, msg)
            self.log_textbox.see(tk.END)
            self.progress_bar.set((i + 1) / total)

        self.after(0, lambda: self._on_finish_process(success_count, total, mode))

    def _on_finish_process(self, success_count: int, total: int, mode: str):
        CTkMessageDialog.show_success(
            self,
            "Opération Terminée",
            f"Opération terminée avec succès !\n\n{success_count}/{total} fichiers ont été traités."
        )
        if mode == "inplace":
            self.files.clear()
            self.update_file_list()
            self.generate_preview()

    def clear_all(self):
        if self.files:
            confirm = CTkMessageDialog.ask_yes_no(
                self,
                "Confirmation de réinitialisation",
                "Voulez-vous vraiment effacer toute la liste des fichiers ?"
            )
            if confirm:
                self.files.clear()
                self.new_names_map.clear()
                self.update_file_list()
                for item in self.preview_tree.get_children():
                    self.preview_tree.delete(item)
                self.progress_bar.set(0)
                self.log_textbox.delete("1.0", tk.END)

    def change_appearance_mode(self, new_mode: str):
        ctk.set_appearance_mode(new_mode)

    def change_color_theme(self, new_color: str):
        ctk.set_default_color_theme(new_color)


# ==============================================================================
# POINT D'ENTRÉE DU PROGRAMME
# ==============================================================================
def main():
    app = AdvancedFileRenamerApp()
    app.mainloop()


if __name__ == "__main__":
    main()