# Renommer Pro - Studio Avancé de Renommage de Fichiers

**Renommer Pro** est une application desktop moderne, rapide et intuitive développée en **Python** avec **CustomTkinter**. Elle permet de traiter, transformer et renommer facilement des lots de fichiers ou de dossiers complets grâce à de nombreuses règles avancées.

---

## Fonctionnalités Principales

- **Interface Utilisateur Moderne (CustomTkinter)**
  - Modes d'apparence au choix : **Sombre (Dark)**, **Clair (Light)** ou **Système**.
  - Personnalisation des couleurs d'accentuation (Bleu, Bleu Foncé, Vert).
  - Disposition moderne avec barre latérale (Sidebar) et navigation par onglets.

- **12 Méthodes de Conversion et de Transformation**
  1. **Séquentiel** : Numérotation incrémentée avec préfixe et nombre de chiffres (*padding*) configurables (ex: `fichier_001.png`).
  2. **Minuscules** : Conversion complète du nom en minuscules.
  3. **Majuscules** : Conversion complète du nom en majuscules.
  4. **Titre (Title Case)** : Capitalisation de la première lettre de chaque mot.
  5. **CamelCase** : Formatage automatique en `MonFichierFormate`.
  6. **snake_case** : Conversion au format `mon_fichier_formate`.
  7. **kebab-case** : Conversion au format `mon-fichier-formate`.
  8. **Aléatoire (Hash/ID)** : Génération de chaînes aléatoires (longueur, majuscules/minuscules, chiffres).
  9. **Sans Accents** : Suppression et nettoyage complet des caractères accentués.
  10. **Sans Espaces** : Remplacement automatique des espaces et tirets par des underscores.
  11. **Horodatage / Date** : Préfixage avec la date courante (ex: `YYYYMMDD_nom.txt`).
  12. **Modèle Personnalisé** : Utilisation de modèles flexibles avec variables :
      - `{n}` : Numéro de séquence
      - `{orig}` : Nom d'origine sans extension
      - `{date}` : Date du jour
      - `{ext}` : Extension du fichier

- **Aperçu Comparatif en Temps Réel**
  - Tableau d'aperçu dynamique (*Nom Actuel* -> *Nouveau Nom Proposé*).
  - Statuts visuels pour chaque fichier (*Ready*, *Inchangé*, *Conflit*).

- **Sécurité et Gestion des Conflits**
  - Protection contre l'écrasement involontaire : résolution automatique des doublons (ex: `fichier_1.txt`, `fichier_2.txt`).
  - Conservation optionnelle de l'extension d'origine.

- **Modes d'Exécution Souples**
  - **Renommer sur place (In-place)** : Applique directement les changements aux fichiers.
  - **Copier vers un dossier** : Conserve les fichiers originaux intacts et crée des copies renommées dans le dossier cible de votre choix.

- **Traitement Multithreadé**
  - L'exécution s'effectue dans un fil d'exécution séparé (*Thread*) pour que l'interface reste 100% réactive.
  - Console de journalisation et barre de progression en temps réel.

---

## Structure du Projet

```text
ren/
├── renno.py            # Application principale (Moteur Python & UI CustomTkinter)
├── lib/                # Bibliothèques locales (contient CustomTkinter & dépendances)
└── README.md           # Documentation du projet
```

---

## Prérequis et Installation

### Prérequis
- **Python 3.8** ou version ultérieure.

### Lancement Direct
L'application inclut ses dépendances dans le dossier local `./lib`. Vous pouvez donc la lancer directement :

```bash
python3 renno.py
```

### (Optionnel) Installation Globale des Dépendances
Si vous préférez installer `customtkinter` dans votre environnement Python global :

```bash
pip install customtkinter
```

---

## Guide d'Utilisation

1. **Onglet "Sélection Fichiers"** :
   - Cliquez sur **Ajouter Fichiers** ou **Ajouter Dossier**.
   - Utilisez la barre de recherche **Filtrer** pour rechercher un fichier spécifique dans votre liste.

2. **Onglet "Règles & Conversion"** :
   - Choisissez votre méthode de renommage dans le menu déroulant.
   - Ajustez les règles spécifiques (préfixe, suffixe, chiffres, longueur, modèle personnalisé).
   - Cliquez sur **Générer / Actualiser l'Aperçu**.

3. **Onglet "Aperçu & Exécution"** :
   - Vérifiez le tableau comparatif des noms.
   - Choisissez votre mode d'action (**Renommer sur place** ou **Copier vers un dossier**).
   - Cliquez sur **Lancer le Renommage** dans la barre latérale pour démarrer !

---

## Licence

Ce projet est sous licence libre d'utilisation et de modification pour vos besoins personnels et professionnels.
