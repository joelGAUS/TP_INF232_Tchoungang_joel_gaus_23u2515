# 🎓 GradeFlow — Application de collecte & analyse des notes étudiants

> TP INF232 — EC2 | Application Streamlit

## 📁 Structure du projet

```
gradeflow/
├── app.py                  ← Application principale
├── requirements.txt        ← Dépendances Python
├── .streamlit/
│   └── config.toml         ← Thème & configuration Streamlit
└── README.md
```

## 🚀 Déploiement sur Streamlit Community Cloud (GRATUIT)

### Étape 1 — Préparer le dépôt GitHub

1. Créez un compte sur [github.com](https://github.com) si vous n'en avez pas
2. Créez un **nouveau dépôt public** (ex: `gradeflow-notes`)
3. Uploadez tous les fichiers du projet :
   - `app.py`
   - `requirements.txt`
   - `.streamlit/config.toml`

### Étape 2 — Déployer sur Streamlit Cloud

1. Allez sur [share.streamlit.io](https://share.streamlit.io)
2. Connectez-vous avec votre compte GitHub
3. Cliquez sur **"New app"**
4. Sélectionnez votre dépôt GitHub
5. Fichier principal : `app.py`
6. Cliquez sur **"Deploy!"**

✅ Votre application sera disponible à l'adresse :
`https://[votre-username]-gradeflow-notes-app-[hash].streamlit.app`

---

## 💻 Lancement en local

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer l'application
streamlit run app.py
```

L'application s'ouvre automatiquement sur `http://localhost:8501`

---

## ✨ Fonctionnalités

| Module | Description |
|--------|-------------|
| ✏️ **Saisie** | Formulaire complet : matricule, nom, filière, niveau, matière, type d'évaluation, note, coefficient |
| 📋 **Base de données** | Tableau filtrable/triable, suppression, export CSV & JSON |
| 📊 **Analyse descriptive** | Moyenne, médiane, variance, écart-type, Q1/Q3, IQR, histogramme, boîte à moustaches, répartition par mention |
| ⬆️ **Import/Export** | Import CSV, données démo, export CSV/JSON |

## 📊 Analyses disponibles

- Indicateurs statistiques : moyenne, médiane, écart-type, variance, min, max, Q1, Q3, IQR
- Taux de réussite global et par groupe
- Distribution des notes (histogramme interactif)
- Répartition par mention (Excellent / Bien / Assez Bien / Passable / Insuffisant)
- Moyenne par matière (graphique en barres)
- Moyenne par filière
- Boîte à moustaches par filière
- Tableau de synthèse statistique par niveau

---

*Développé pour TP INF232 — EC2*
