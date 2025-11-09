#!/usr/bin/env python3
"""
Application de renommage avec multiples méthodes de conversion
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import random
import string
import shutil
import sys
import re
from datetime import datetime
import unicodedata

class AdvancedFileRenamer:
    def __init__(self, root):
        self.root = root
        self.root.title("Renommage Avancé de Fichiers - Python 3")
        self.root.geometry("900x700")
        
        self.files = []
        self.setup_ui()
        
    def setup_ui(self):
        # Frame principal avec notebook (onglets)
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Onglet Sélection
        self.setup_selection_tab(notebook)
        
        # Onglet Conversion
        self.setup_conversion_tab(notebook)
        
        # Onglet Aperçu
        self.setup_preview_tab(notebook)
        
    def setup_selection_tab(self, notebook):
        # Onglet de sélection
        select_frame = ttk.Frame(notebook)
        notebook.add(select_frame, text="📁 Sélection")
        
        # Titre
        title_label = ttk.Label(
            select_frame, 
            text="Sélectionnez vos fichiers", 
            font=('Arial', 14, 'bold')
        )
        title_label.pack(pady=20)
        
        # Boutons de sélection
        btn_frame = ttk.Frame(select_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame, 
            text="📄 Sélectionner des fichiers", 
            command=self.select_files,
            width=25
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="📁 Sélectionner un dossier", 
            command=self.select_folder,
            width=25
        ).pack(side=tk.LEFT, padx=5)
        
        # Liste des fichiers
        list_frame = ttk.LabelFrame(select_frame, text="Fichiers sélectionnés", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Treeview
        columns = ('original', 'new')
        self.file_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.file_tree.heading('original', text='Nom original')
        self.file_tree.heading('new', text='Nouveau nom')
        
        self.file_tree.column('original', width=400)
        self.file_tree.column('new', width=400)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.file_tree.yview)
        self.file_tree.configure(yscrollcommand=scrollbar.set)
        
        self.file_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Compteur
        self.file_count_label = ttk.Label(
            select_frame, 
            text="0 fichier(s) sélectionné(s)",
            foreground='green',
            font=('Arial', 10, 'bold')
        )
        self.file_count_label.pack(pady=10)
        
    def setup_conversion_tab(self, notebook):
        # Onglet de conversion
        convert_frame = ttk.Frame(notebook)
        notebook.add(convert_frame, text="⚙️ Conversion")
        
        # Méthode de conversion
        method_frame = ttk.LabelFrame(convert_frame, text="Méthode de conversion", padding="15")
        method_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.conversion_method = tk.StringVar(value="aleatoire")
        
        # Radio buttons pour les méthodes
        methods = [
            ("Aléatoire", "aleatoire"),
            ("Séquentiel", "sequentiel"),
            ("Minuscules", "minuscules"),
            ("Majuscules", "majuscules"),
            ("Camel Case", "camelcase"),
            ("Snake Case", "snakecase"),
            ("Sans accents", "sans_accents"),
            ("Sans espaces", "sans_espaces"),
            ("Avec date", "avec_date"),
            ("Personnalisé", "personnalise")
        ]
        
        for i, (text, value) in enumerate(methods):
            row = i // 3
            col = i % 3
            ttk.Radiobutton(
                method_frame, 
                text=text, 
                variable=self.conversion_method, 
                value=value,
                command=self.on_method_change
            ).grid(row=row, column=col, sticky='w', padx=10, pady=5)
        
        # Options spécifiques
        self.setup_conversion_options(convert_frame)
        
        # Bouton de prévisualisation
        ttk.Button(
            convert_frame,
            text="👁️ Générer l'aperçu",
            command=self.generate_preview
        ).pack(pady=20)
        
    def setup_conversion_options(self, parent):
        # Frame pour les options spécifiques
        self.options_frame = ttk.LabelFrame(parent, text="Options de conversion", padding="15")
        self.options_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Options pour méthode aléatoire
        self.setup_random_options()
        
    def setup_random_options(self):
        # Nettoyer le frame
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        # Longueur
        length_frame = ttk.Frame(self.options_frame)
        length_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(length_frame, text="Longueur:").pack(side=tk.LEFT)
        self.name_length = tk.StringVar(value="8")
        ttk.Spinbox(length_frame, from_=4, to=32, width=5, textvariable=self.name_length).pack(side=tk.LEFT, padx=10)
        
        # Caractères
        chars_frame = ttk.Frame(self.options_frame)
        chars_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(chars_frame, text="Caractères:").pack(side=tk.LEFT)
        
        self.use_letters = tk.BooleanVar(value=True)
        ttk.Checkbutton(chars_frame, text="Lettres (a-z)", variable=self.use_letters).pack(side=tk.LEFT, padx=10)
        
        self.use_numbers = tk.BooleanVar(value=True)
        ttk.Checkbutton(chars_frame, text="Chiffres (0-9)", variable=self.use_numbers).pack(side=tk.LEFT, padx=10)
        
        self.use_uppercase = tk.BooleanVar(value=False)
        ttk.Checkbutton(chars_frame, text="Majuscules (A-Z)", variable=self.use_uppercase).pack(side=tk.LEFT, padx=10)
        
        # Préfixe et suffixe
        prefix_frame = ttk.Frame(self.options_frame)
        prefix_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(prefix_frame, text="Préfixe:").pack(side=tk.LEFT)
        self.prefix = tk.StringVar()
        ttk.Entry(prefix_frame, textvariable=self.prefix, width=15).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(prefix_frame, text="Suffixe:").pack(side=tk.LEFT, padx=(20,0))
        self.suffix = tk.StringVar()
        ttk.Entry(prefix_frame, textvariable=self.suffix, width=15).pack(side=tk.LEFT, padx=10)
        
        # Extension
        ext_frame = ttk.Frame(self.options_frame)
        ext_frame.pack(fill=tk.X, pady=5)
        
        self.keep_extension = tk.BooleanVar(value=True)
        ttk.Checkbutton(ext_frame, text="Conserver l'extension", variable=self.keep_extension).pack(side=tk.LEFT)
        
    def on_method_change(self):
        # Changer les options selon la méthode sélectionnée
        method = self.conversion_method.get()
        if method == "aleatoire":
            self.setup_random_options()
        elif method == "sequentiel":
            self.setup_sequential_options()
        elif method == "personnalise":
            self.setup_custom_options()
        # Ajouter d'autres méthodes au besoin
        
    def setup_sequential_options(self):
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        ttk.Label(self.options_frame, text="Préfixe:").pack(side=tk.LEFT)
        self.seq_prefix = tk.StringVar(value="fichier_")
        ttk.Entry(self.options_frame, textvariable=self.seq_prefix, width=15).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(self.options_frame, text="Début:").pack(side=tk.LEFT, padx=(20,0))
        self.start_number = tk.StringVar(value="1")
        ttk.Spinbox(self.options_frame, from_=1, to=10000, width=5, textvariable=self.start_number).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(self.options_frame, text="Chiffres:").pack(side=tk.LEFT, padx=(20,0))
        self.digits = tk.StringVar(value="3")
        ttk.Spinbox(self.options_frame, from_=1, to=6, width=5, textvariable=self.digits).pack(side=tk.LEFT, padx=10)
        
        self.keep_ext_seq = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.options_frame, text="Conserver l'extension", variable=self.keep_ext_seq).pack(side=tk.LEFT, padx=20)
        
    def setup_custom_options(self):
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        ttk.Label(self.options_frame, text="Modèle (utilisez {n} pour le numéro, {orig} pour nom original):").pack(anchor='w')
        self.custom_pattern = tk.StringVar(value="{n}_{orig}")
        ttk.Entry(self.options_frame, textvariable=self.custom_pattern, width=50).pack(fill=tk.X, pady=5)
        
        ttk.Label(self.options_frame, text="Début:").pack(side=tk.LEFT)
        self.custom_start = tk.StringVar(value="1")
        ttk.Spinbox(self.options_frame, from_=1, to=10000, width=5, textvariable=self.custom_start).pack(side=tk.LEFT, padx=10)
        
        self.keep_ext_custom = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.options_frame, text="Conserver l'extension", variable=self.keep_ext_custom).pack(side=tk.LEFT, padx=20)
        
    def setup_preview_tab(self, notebook):
        # Onglet d'aperçu
        preview_frame = ttk.Frame(notebook)
        notebook.add(preview_frame, text="👀 Aperçu")
        
        # Zone d'aperçu
        preview_text_frame = ttk.LabelFrame(preview_frame, text="Aperçu du renommage", padding="10")
        preview_text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.preview_text = tk.Text(preview_text_frame, height=20, wrap=tk.WORD, font=('Consolas', 9))
        
        scrollbar = ttk.Scrollbar(preview_text_frame, orient=tk.VERTICAL, command=self.preview_text.yview)
        self.preview_text.configure(yscrollcommand=scrollbar.set)
        
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Boutons d'action
        action_frame = ttk.Frame(preview_frame)
        action_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Button(
            action_frame,
            text="💾 Renommer les fichiers",
            command=self.rename_files,
            style='Accent.TButton'
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            action_frame,
            text="🔄 Réinitialiser",
            command=self.clear_all
        ).pack(side=tk.LEFT, padx=5)
        
    # Méthodes de conversion
    def generate_random_name(self, original_name):
        """Génère un nom aléatoire"""
        keep_ext = self.keep_extension.get()
        try:
            name_len = int(self.name_length.get())
        except ValueError:
            name_len = 8
            
        use_letters = self.use_letters.get()
        use_numbers = self.use_numbers.get()
        use_uppercase = self.use_uppercase.get()
        prefix = self.prefix.get()
        suffix = self.suffix.get()
        
        # Caractères disponibles
        chars = ''
        if use_letters:
            chars += string.ascii_lowercase
        if use_uppercase:
            chars += string.ascii_uppercase
        if use_numbers:
            chars += string.digits
            
        if not chars:
            chars = string.ascii_lowercase + string.digits
            
        # Générer le nom aléatoire
        random_name = ''.join(random.choice(chars) for _ in range(name_len))
        random_name = prefix + random_name + suffix
        
        # Conserver l'extension
        if keep_ext:
            _, ext = os.path.splitext(original_name)
            if ext:
                random_name += ext
                
        return random_name
    
    def generate_sequential_name(self, original_name, index):
        """Génère un nom séquentiel"""
        prefix = self.seq_prefix.get()
        start = int(self.start_number.get())
        digits = int(self.digits.get())
        keep_ext = self.keep_ext_seq.get()
        
        number = start + index
        new_name = f"{prefix}{number:0{digits}d}"
        
        if keep_ext:
            _, ext = os.path.splitext(original_name)
            if ext:
                new_name += ext
                
        return new_name
    
    def to_lowercase(self, original_name):
        """Convertit en minuscules"""
        name, ext = os.path.splitext(original_name)
        new_name = name.lower()
        if self.keep_extension.get() and ext:
            new_name += ext
        return new_name
    
    def to_uppercase(self, original_name):
        """Convertit en majuscules"""
        name, ext = os.path.splitext(original_name)
        new_name = name.upper()
        if self.keep_extension.get() and ext:
            new_name += ext
        return new_name
    
    def to_camel_case(self, original_name):
        """Convertit en CamelCase"""
        name, ext = os.path.splitext(original_name)
        # Supprimer les caractères spéciaux et split
        words = re.findall(r'[a-zA-Z0-9]+', name)
        camel_name = ''.join(word.capitalize() for word in words)
        if self.keep_extension.get() and ext:
            camel_name += ext
        return camel_name
    
    def to_snake_case(self, original_name):
        """Convertit en snake_case"""
        name, ext = os.path.splitext(original_name)
        # Insérer des underscores avant les majuscules et convertir en minuscule
        snake_name = re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()
        # Remplacer les espaces et caractères spéciaux
        snake_name = re.sub(r'[^a-z0-9_]', '_', snake_name)
        snake_name = re.sub(r'_+', '_', snake_name)
        if self.keep_extension.get() and ext:
            snake_name += ext
        return snake_name
    
    def remove_accents(self, original_name):
        """Supprime les accents"""
        name, ext = os.path.splitext(original_name)
        # Normaliser et supprimer les accents
        normalized = unicodedata.normalize('NFD', name)
        no_accents = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
        # Remplacer les caractères spéciaux
        no_accents = re.sub(r'[^a-zA-Z0-9._-]', '_', no_accents)
        if self.keep_extension.get() and ext:
            no_accents += ext
        return no_accents
    
    def remove_spaces(self, original_name):
        """Supprime les espaces"""
        name, ext = os.path.splitext(original_name)
        no_spaces = name.replace(' ', '_').replace('-', '_')
        if self.keep_extension.get() and ext:
            no_spaces += ext
        return no_spaces
    
    def add_date(self, original_name):
        """Ajoute la date actuelle"""
        name, ext = os.path.splitext(original_name)
        date_str = datetime.now().strftime("%Y%m%d")
        new_name = f"{date_str}_{name}"
        if self.keep_extension.get() and ext:
            new_name += ext
        return new_name
    
    def custom_pattern_name(self, original_name, index):
        """Génère un nom selon un modèle personnalisé"""
        pattern = self.custom_pattern.get()
        start = int(self.custom_start.get())
        keep_ext = self.keep_ext_custom.get()
        
        name_only, ext = os.path.splitext(original_name)
        
        # Remplacer les motifs
        new_name = pattern.replace('{n}', str(start + index))
        new_name = new_name.replace('{orig}', name_only)
        new_name = new_name.replace('{date}', datetime.now().strftime("%Y%m%d"))
        
        if keep_ext and ext:
            new_name += ext
            
        return new_name
    
    def generate_new_name(self, original_name, index):
        """Génère le nouveau nom selon la méthode sélectionnée"""
        method = self.conversion_method.get()
        
        if method == "aleatoire":
            return self.generate_random_name(original_name)
        elif method == "sequentiel":
            return self.generate_sequential_name(original_name, index)
        elif method == "minuscules":
            return self.to_lowercase(original_name)
        elif method == "majuscules":
            return self.to_uppercase(original_name)
        elif method == "camelcase":
            return self.to_camel_case(original_name)
        elif method == "snakecase":
            return self.to_snake_case(original_name)
        elif method == "sans_accents":
            return self.remove_accents(original_name)
        elif method == "sans_espaces":
            return self.remove_spaces(original_name)
        elif method == "avec_date":
            return self.add_date(original_name)
        elif method == "personnalise":
            return self.custom_pattern_name(original_name, index)
        else:
            return original_name  # Fallback
    
    # Méthodes d'interface (à compléter avec les mêmes que précédemment)
    def select_files(self):
        files = filedialog.askopenfilenames(title="Sélectionner des fichiers")
        if files:
            self.add_files(files)
            
    def select_folder(self):
        folder = filedialog.askdirectory(title="Sélectionner un dossier")
        if folder:
            self.add_folder_files(folder)
    
    def add_files(self, file_paths):
        new_files = []
        for file_path in file_paths:
            if os.path.isfile(file_path) and file_path not in self.files:
                new_files.append(file_path)
        
        self.files.extend(new_files)
        self.update_file_list()
        
    def add_folder_files(self, folder_path):
        new_files = []
        try:
            for root_dir, _, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root_dir, file)
                    if file_path not in self.files:
                        new_files.append(file_path)
            
            self.files.extend(new_files)
            self.update_file_list()
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lire le dossier: {str(e)}")
    
    def update_file_list(self):
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        for file_path in self.files:
            file_name = os.path.basename(file_path)
            self.file_tree.insert('', tk.END, values=(file_name, ""), tags=(file_path,))
            
        self.file_count_label.config(text=f"{len(self.files)} fichier(s) sélectionné(s)")
    
    def generate_preview(self):
        if not self.files:
            messagebox.showwarning("Aucun fichier", "Veuillez sélectionner des fichiers d'abord.")
            return
            
        self.preview_text.delete(1.0, tk.END)
        
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        preview_text = "=== APERÇU DU RENOMMAGE ===\n\n"
        self.new_names = {}
        
        for i, file_path in enumerate(self.files):
            original_name = os.path.basename(file_path)
            new_name = self.generate_new_name(original_name, i)
            self.new_names[file_path] = new_name
            
            self.file_tree.insert('', tk.END, values=(original_name, new_name))
            preview_text += f"📄 {original_name}\n   → {new_name}\n\n"
            
        self.preview_text.insert(1.0, preview_text)
    
    def rename_files(self):
        if not hasattr(self, 'new_names') or not self.new_names:
            messagebox.showwarning("Aucun aperçu", "Veuillez générer un aperçu d'abord.")
            return
            
        result = messagebox.askyesno(
            "Confirmation", 
            f"Êtes-vous sûr de vouloir renommer {len(self.new_names)} fichiers?"
        )
        if not result:
            return
            
        dest_folder = filedialog.askdirectory(title="Dossier de destination")
        if not dest_folder:
            return
            
        try:
            success_count = 0
            for original_path, new_name in self.new_names.items():
                try:
                    dest_path = os.path.join(dest_folder, new_name)
                    
                    # Éviter les doublons
                    counter = 1
                    base_dest_path = dest_path
                    while os.path.exists(dest_path):
                        name, ext = os.path.splitext(base_dest_path)
                        dest_path = f"{name}_{counter}{ext}"
                        counter += 1
                    
                    shutil.copy2(original_path, dest_path)
                    success_count += 1
                    
                except Exception as e:
                    print(f"Erreur avec {original_path}: {e}")
                    
            messagebox.showinfo("Succès", f"🎉 {success_count} fichiers renommés avec succès!")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"💥 Une erreur est survenue: {str(e)}")
    
    def clear_all(self):
        if self.files:
            result = messagebox.askyesno("Confirmation", "Voulez-vous vraiment tout supprimer?")
            if result:
                self.files.clear()
                self.update_file_list()
                self.preview_text.delete(1.0, tk.END)

def main():
    root = tk.Tk()
    app = AdvancedFileRenamer(root)
    root.mainloop()

if __name__ == "__main__":
    main()