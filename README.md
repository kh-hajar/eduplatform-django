# 🎓 EduPlatform — Gestion des Formations & Étudiants

Projet Django développé dans le cadre du cours **GINF2 — ENSA Tanger**  
Prof : M. GHAILANI | Année : 2025/2026

---

## 📁 Structure du projet

```
gestion_ecole/
│
├── gestion_ecole/          # Configuration globale Django
│   ├── settings.py         # Paramètres (BDD, apps, templates…)
│   ├── urls.py             # Routes principales (point d'entrée)
│   └── wsgi.py             # Déploiement serveur web
│
├── formations/             # Application : espace administrateur
│   ├── models.py           # Modèle Formation (titre, durée, prix)
│   ├── views.py            # Logique CRUD des formations
│   ├── urls.py             # Routes /formations/…
│   └── templates/
│       └── formations/
│           ├── liste.html      # Tableau de bord admin
│           ├── ajouter.html    # Formulaire ajout
│           └── modifier.html   # Formulaire modification
│
├── etudiants/              # Application : espace étudiant + auth
│   ├── models.py           # Modèle Etudiant (nom, prénom, email, formation)
│   ├── views.py            # Login, logout, inscription, désinscription
│   ├── urls.py             # Routes /login/, /espace/, /inscrire/…
│   └── templates/
│       └── etudiants/
│           ├── login.html      # Page de connexion
│           └── espace.html     # Dashboard étudiant
│
├── templates/              # Templates globaux (base.html partagé)
│   └── base.html           # Layout principal (nav, styles, structure)
│
└── manage.py               # Point d'entrée commandes Django
```

---

## 🌐 URLs — Tableau complet

### 🔐 Authentification

| URL | Méthode | Vue | Description |
|-----|---------|-----|-------------|
| `/login/` | GET | `login_view` | Affiche le formulaire de connexion |
| `/login/` | POST | `login_view` | Authentifie l'utilisateur → redirige selon le rôle |
| `/logout/` | GET | `logout_view` | Déconnecte l'utilisateur → redirige vers `/login/` |

> **Logique de redirection après login :**
> - `is_staff = True` (Admin) → `/formations/`
> - `is_staff = False` (Étudiant) → `/espace/`

---

### 🎓 Espace Étudiant

| URL | Méthode | Vue | Description |
|-----|---------|-----|-------------|
| `/espace/` | GET | `espace_etudiant` | Dashboard étudiant : liste formations + statut inscription |
| `/inscrire/<id>/` | GET | `inscrire` | Inscrit l'étudiant à la formation d'ID `<id>` |
| `/desinscrire/` | GET | `desinscrire` | Supprime l'inscription de l'étudiant (formation → NULL) |

> **Logique d'inscription :**
> - Pas inscrit → bouton **S'inscrire** (vert)
> - Inscrit à cette formation → bouton **Se désinscrire** (rouge)
> - Inscrit à une autre → bouton **Changer** (orange) avec confirmation JS

---

### 🛠 Espace Administrateur (formations)

| URL | Méthode | Vue | Description |
|-----|---------|-----|-------------|
| `/formations/` | GET | `liste_formations` | Tableau de bord : liste toutes les formations |
| `/formations/ajouter/` | GET | `ajouter_formation` | Affiche le formulaire d'ajout |
| `/formations/ajouter/` | POST | `ajouter_formation` | Crée une nouvelle formation |
| `/formations/modifier/<id>/` | GET | `modifier_formation` | Affiche le formulaire de modification |
| `/formations/modifier/<id>/` | POST | `modifier_formation` | Enregistre les modifications |
| `/formations/supprimer/<id>/` | GET | `supprimer_formation` | Supprime la formation d'ID `<id>` |

> ⚠️ Toutes ces URLs sont protégées par `@user_passes_test(est_admin)`.  
> Un étudiant qui tente d'y accéder est redirigé vers `/login/`.

---

### 🔧 Admin Django (intégré)

| URL | Description |
|-----|-------------|
| `/admin/` | Interface d'administration Django (superuser uniquement) |

---

## 👤 Rôles utilisateurs

| Rôle | is_staff | Accès |
|------|----------|-------|
| **Administrateur** | `True` | Gestion complète des formations (CRUD) |
| **Étudiant** | `False` | Consultation et inscription aux formations |

### Créer un administrateur
```bash
python manage.py createsuperuser
```

### Créer un étudiant
Via `/admin/` → Auth → Users → Add User  
⚠️ Laisser **Staff status** décoché.

---

## 🗄️ Modèles de données

### `Formation` (app `formations`)
```python
titre   → CharField(max_length=100)
duree   → IntegerField()          # en heures
prix    → DecimalField()          # en MAD
```

### `Etudiant` (app `etudiants`)
```python
user      → OneToOneField(User)           # lié au compte Django
nom       → CharField(max_length=60)
prenom    → CharField(max_length=60)
email     → EmailField(unique=True)
formation → ForeignKey(Formation, null=True, blank=True)
```

---

## ⚙️ Installation & Lancement

```bash
# 1. Installer les dépendances
pip install django psycopg2-binary

# 2. Créer la base de données PostgreSQL
psql -U postgres -c "CREATE DATABASE gestion_ecole;"

# 3. Configurer settings.py (DATABASES, TEMPLATES)

# 4. Appliquer les migrations
python manage.py makemigrations
python manage.py migrate

# 5. Créer un superutilisateur (administrateur)
python manage.py createsuperuser

# 6. Lancer le serveur
python manage.py runserver
```

Accès : [http://127.0.0.1:8000/login/](http://127.0.0.1:8000/login/)

---

## 🔒 Sécurité

- `@login_required` : toutes les vues métier exigent une connexion
- `@user_passes_test(est_admin)` : les vues formations sont réservées aux admins
- `{% csrf_token %}` : protection CSRF sur tous les formulaires POST
- Redirection automatique selon le rôle après login
- Un étudiant connecté qui tente `/formations/ajouter/` est bloqué

---

## 📌 Flux de fonctionnement MVT

```
Client (navigateur)
    ↓  Requête HTTP
urls.py  →  identifie la vue correspondante
    ↓
views.py  →  logique métier (auth, CRUD, inscription…)
    ↓              ↕
models.py  →  accès base de données (ORM Django)
    ↓
template .html  →  génère la page HTML
    ↓
Client reçoit la réponse HTTP (page rendue)
```