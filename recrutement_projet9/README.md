# RecrutePlus — Application de Recrutement en Ligne

Application web développée en **Python / Django** permettant :
- aux **candidats** de créer un profil et de postuler à des offres d'emploi ;
- aux **recruteurs** de publier des offres et de gérer les candidatures reçues.

---

## 1. Installation

```bash
# Se placer dans le dossier du projet
cd recrutement_projet9

# Créer et activer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate        # Linux / Mac
venv\Scripts\activate           # Windows

# Installer les dépendances
pip install -r requirements.txt
```

## 2. Configuration initiale

```bash
# Appliquer les migrations (créer les tables en base)
python manage.py migrate

# Créer un compte administrateur (accès à /admin/)
python manage.py createsuperuser
```

## 3. Lancer le serveur

```bash
python manage.py runserver
```

Ouvrir ensuite : http://127.0.0.1:8000/

---

## 4. Structure du projet

```
recrutement-projet/
├── manage.py
├── requirements.txt
├── recrutement/          # Configuration principale (settings, urls)
├── comptes/              # Utilisateurs, authentification, profil candidat
│   ├── models.py         # Utilisateur (rôle candidat/recruteur), ProfilCandidat
│   ├── forms.py          # Formulaires d'inscription et de profil
│   ├── views.py          # Connexion, inscription, gestion du profil
│   └── templates/comptes/
├── offres/                # Offres d'emploi et candidatures
│   ├── models.py         # Offre, Candidature
│   ├── forms.py          # Formulaires d'offre, de candidature, de recherche
│   ├── views.py          # Vues candidat + recruteur
│   └── templates/offres/
├── templates/
│   └── base.html          # Template de base (navbar, Bootstrap)
├── static/                 # Fichiers CSS/JS additionnels
└── media/                  # Fichiers uploadés (CV)
```

## 5. Rôles et parcours

### Candidat
1. S'inscrire via `/comptes/inscription/candidat/`
2. Compléter son profil (`/comptes/mon-profil/`) : formation, expériences, compétences, CV
3. Consulter les offres (`/offres/`) avec recherche et filtres
4. Postuler à une offre (CV + lettre de motivation)
5. Suivre l'état de ses candidatures (`/mes-candidatures/`)

### Recruteur
1. S'inscrire via `/comptes/inscription/recruteur/`
2. Accéder au tableau de bord (`/recruteur/tableau-de-bord/`)
3. Publier une offre (`/recruteur/offres/creer/`)
4. Consulter les candidatures reçues par offre
5. Changer le statut d'une candidature (en attente / vue / acceptée / refusée)

### Administrateur
- Accès à `/admin/` avec le compte superutilisateur
- Gestion globale des comptes, des offres et des candidatures

---

## 6. Prochaines étapes (voir cahier des charges)

- [x] Phase 5 — Notifications par email lors d'un changement de statut
- [ ] Phase 7 — Tests automatisés (`python manage.py test`)
- [ ] Phase 8 — Déploiement (PostgreSQL, variables d'environnement, hébergement)

---

## 7. Stack technique

| Composant | Technologie |
|---|---|
| Backend | Python 3.12 + Django 6.0 |
| Base de données | SQLite (développement) — PostgreSQL recommandé en production |
| Frontend | Bootstrap 5 (CDN) + templates Django |
| Authentification | Système d'authentification Django (modèle utilisateur personnalisé) |
| Fichiers (CV) | Stockage local (`media/`) |
