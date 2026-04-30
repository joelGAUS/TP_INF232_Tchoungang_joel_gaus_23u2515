import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import json
from datetime import datetime

# ─── CONFIGURATION PAGE ───────────────────────────────────────────
st.set_page_config(
    page_title="GradeFlow — Collecte & Analyse des Notes",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CSS PERSONNALISÉ ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'Syne', sans-serif !important; }

/* Header principal */
.main-header {
    background: linear-gradient(135deg, #0a0e1a 0%, #111827 50%, #1a2235 100%);
    border: 1px solid #1f2d45;
    border-radius: 20px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.main-header::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse 60% 80% at 10% 50%, rgba(0,229,255,0.07) 0%, transparent 60%),
                radial-gradient(ellipse 40% 60% at 90% 20%, rgba(124,58,237,0.08) 0%, transparent 60%);
    pointer-events: none;
}
.main-header h1 {
    font-family: 'Syne', sans-serif !important;
    font-size: 2.4rem; font-weight: 800;
    color: #e2e8f0; margin: 0 0 .3rem; letter-spacing: -0.02em;
    position: relative; z-index: 1;
}
.main-header h1 span { color: #00e5ff; }
.main-header p {
    color: #64748b; font-size: .95rem; margin: 0;
    position: relative; z-index: 1;
}
.header-tag {
    display: inline-block; font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem; letter-spacing: .1em; color: #00e5ff;
    border: 1px solid rgba(0,229,255,0.3); padding: 3px 10px;
    border-radius: 20px; margin-bottom: .75rem;
    text-transform: uppercase; position: relative; z-index: 1;
}

/* Cartes métriques */
.metric-card {
    background: #111827; border: 1px solid #1f2d45;
    border-radius: 14px; padding: 1.2rem 1.4rem;
    text-align: center;
}
.metric-card .m-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem; font-weight: 800; line-height: 1.1;
}
.metric-card .m-label {
    font-size: .7rem; text-transform: uppercase; letter-spacing: .08em;
    color: #64748b; margin-top: .2rem;
}

/* Badges mention */
.badge-excellent { background: rgba(16,185,129,.15); color: #10b981; border: 1px solid rgba(16,185,129,.3); padding: 2px 10px; border-radius: 20px; font-size:.75rem; font-weight:700; }
.badge-bien      { background: rgba(0,229,255,.12);  color: #00e5ff; border: 1px solid rgba(0,229,255,.3);  padding: 2px 10px; border-radius: 20px; font-size:.75rem; font-weight:700; }
.badge-assez     { background: rgba(124,58,237,.15); color: #a78bfa; border: 1px solid rgba(124,58,237,.3); padding: 2px 10px; border-radius: 20px; font-size:.75rem; font-weight:700; }
.badge-passable  { background: rgba(245,158,11,.12); color: #f59e0b; border: 1px solid rgba(245,158,11,.3); padding: 2px 10px; border-radius: 20px; font-size:.75rem; font-weight:700; }
.badge-insuff    { background: rgba(239,68,68,.12);  color: #ef4444; border: 1px solid rgba(239,68,68,.3);  padding: 2px 10px; border-radius: 20px; font-size:.75rem; font-weight:700; }

/* Section title */
.sec-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: .85rem; color: #00e5ff; font-weight: 600;
    letter-spacing: .05em; padding-bottom: .5rem;
    border-bottom: 1px solid #1f2d45; margin-bottom: 1rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0a0e1a !important;
    border-right: 1px solid #1f2d45;
}
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

/* Boutons */
.stButton > button {
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important; letter-spacing: .03em !important;
    border-radius: 10px !important;
    transition: all .2s !important;
}

/* Inputs */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div { border-radius: 10px !important; }

/* Supprime watermark */
footer { visibility: hidden; }
#MainMenu { visibility: hidden; }
header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─── SESSION STATE ────────────────────────────────────────────────
if 'data' not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=[
        'matricule','nom','prenom','filiere','niveau',
        'matiere','type_eval','note','coefficient',
        'semestre','annee','observations','date_saisie','mention'
    ])

# ─── HELPERS ─────────────────────────────────────────────────────
def get_mention(note):
    if note >= 16: return "Excellent"
    if note >= 14: return "Bien"
    if note >= 12: return "Assez Bien"
    if note >= 10: return "Passable"
    return "Insuffisant"

def mention_badge(mention):
    cls = {
        "Excellent": "badge-excellent",
        "Bien": "badge-bien",
        "Assez Bien": "badge-assez",
        "Passable": "badge-passable",
        "Insuffisant": "badge-insuff"
    }.get(mention, "badge-insuff")
    return f'<span class="{cls}">{mention}</span>'

def note_color(note):
    if note >= 16: return "#10b981"
    if note >= 14: return "#00e5ff"
    if note >= 12: return "#a78bfa"
    if note >= 10: return "#f59e0b"
    return "#ef4444"

def load_demo():
    filieres = ['Informatique','Mathématiques','Physique','Génie Civil','Économie']
    niveaux = ['L1','L2','L3','M1','M2']
    matieres = ['Algorithmique','Bases de Données','Réseaux','Mathématiques','Statistiques',
                'POO','Systèmes d\'exploitation','Analyse','Algèbre','Thermodynamique']
    types_eval = ['CC (Contrôle Continu)','TP (Travaux Pratiques)','Examen Final','Projet','Oral']
    noms = [
        ('Dupont','Marie'),('Martin','Jean'),('Bernard','Sophie'),('Thomas','Pierre'),
        ('Petit','Emma'),('Durand','Lucas'),('Leblanc','Chloé'),('Moreau','Hugo'),
        ('Simon','Léa'),('Laurent','Alexis'),('Michel','Inès'),('Fontaine','Romain'),
        ('Lefevre','Camille'),('Girard','Baptiste'),('Bonnet','Zoé'),('Clement','Théo'),
        ('Morin','Manon'),('Rousseau','Antoine'),('Blanc','Julie'),('Perez','Maxime'),
        ('Garnier','Sarah'),('Faure','Louis'),('Mathieu','Clara'),('Chevalier','Ethan'),
        ('Muller','Lisa'),('Perrin','Nathan'),('Roux','Elise'),('Marchand','Julien'),
        ('Bertrand','Noémie'),('Aubert','Kevin')
    ]
    np.random.seed(42)
    rows = []
    for i, (nom, prenom) in enumerate(noms):
        note = round(float(np.clip(np.random.normal(12, 3.5), 0, 20)), 2)
        rows.append({
            'matricule': f'2024INF{str(i+1).zfill(3)}',
            'nom': nom, 'prenom': prenom,
            'filiere': filieres[i % len(filieres)],
            'niveau': niveaux[i % len(niveaux)],
            'matiere': matieres[i % len(matieres)],
            'type_eval': types_eval[i % len(types_eval)],
            'note': note,
            'coefficient': [1.0, 1.5, 2.0][i % 3],
            'semestre': 'S1' if i % 2 == 0 else 'S2',
            'annee': '2024-2025',
            'observations': '',
            'date_saisie': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'mention': get_mention(note)
        })
    return pd.DataFrame(rows)

PLOTLY_THEME = {
    'paper_bgcolor': '#111827',
    'plot_bgcolor': '#111827',
    'font': {'color': '#e2e8f0', 'family': 'Syne'},
    'gridcolor': '#1f2d45',
}

# ─── SIDEBAR ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1.5rem 0 1rem;">
        <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:#e2e8f0">
            Grade<span style="color:#00e5ff">Flow</span>
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:.65rem;color:#00e5ff;
             letter-spacing:.1em;border:1px solid rgba(0,229,255,.3);display:inline-block;
             padding:2px 10px;border-radius:20px;margin-top:.5rem;">
            TP INF232 — EC2
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    page = st.radio(
        "Navigation",
        ["✏️ Saisie des notes", "📋 Base de données", "📊 Analyse descriptive", "⬆️ Import / Export"],
        label_visibility="collapsed"
    )
    st.markdown("---")

    df = st.session_state.data
    n = len(df)
    st.markdown(f"""
    <div style="background:#1a2235;border:1px solid #1f2d45;border-radius:12px;padding:1rem;margin-bottom:.75rem;">
        <div style="font-family:'JetBrains Mono',monospace;font-size:.65rem;color:#64748b;text-transform:uppercase;letter-spacing:.08em;margin-bottom:.5rem;">Statistiques rapides</div>
        <div style="display:flex;justify-content:space-between;margin-bottom:.3rem;">
            <span style="font-size:.8rem;color:#94a3b8">Total entrées</span>
            <span style="font-family:'JetBrains Mono',monospace;font-weight:700;color:#00e5ff">{n}</span>
        </div>
        <div style="display:flex;justify-content:space-between;margin-bottom:.3rem;">
            <span style="font-size:.8rem;color:#94a3b8">Moyenne générale</span>
            <span style="font-family:'JetBrains Mono',monospace;font-weight:700;color:#00e5ff">{df['note'].mean():.2f}/20 if n > 0 else "—"</span>
        </div>
        <div style="display:flex;justify-content:space-between;">
            <span style="font-size:.8rem;color:#94a3b8">Taux de réussite</span>
            <span style="font-family:'JetBrains Mono',monospace;font-weight:700;color:{'#10b981' if n > 0 and (df['note'] >= 10).mean() >= .5 else '#ef4444'}">{(df['note'] >= 10).mean()*100:.0f}% if n > 0 else "—"</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🎲 Charger données démo", use_container_width=True):
        st.session_state.data = load_demo()
        st.success("✅ 30 étudiants fictifs chargés !")
        st.rerun()

    if n > 0:
        if st.button("🗑 Effacer toutes les données", use_container_width=True, type="secondary"):
            st.session_state.data = pd.DataFrame(columns=st.session_state.data.columns)
            st.rerun()


# ═══════════════════════════════════════════════════════
# PAGE 1 — SAISIE
# ═══════════════════════════════════════════════════════
if page == "✏️ Saisie des notes":

    st.markdown("""
    <div class="main-header">
        <div class="header-tag">Collecte & Analyse</div>
        <h1>Notes <span>Étudiants</span></h1>
        <p>Saisissez les résultats académiques. Les données sont analysées en temps réel.</p>
    </div>
    """, unsafe_allow_html=True)

    df = st.session_state.data
    n = len(df)

    # Métriques rapides
    c1, c2, c3, c4, c5 = st.columns(5)
    metrics = [
        ("Total", str(n), "#00e5ff"),
        ("Moyenne", f"{df['note'].mean():.2f}" if n else "—", "#00e5ff"),
        ("Médiane", f"{df['note'].median():.2f}" if n else "—", "#a78bfa"),
        ("Taux réussite", f"{(df['note']>=10).mean()*100:.0f}%" if n else "—", "#10b981" if n and (df['note']>=10).mean()>=.5 else "#ef4444"),
        ("Matières", str(df['matiere'].nunique()) if n else "0", "#f59e0b"),
    ]
    for col, (label, val, color) in zip([c1,c2,c3,c4,c5], metrics):
        col.markdown(f"""
        <div class="metric-card">
            <div class="m-val" style="color:{color}">{val}</div>
            <div class="m-label">{label}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="sec-title">// Nouvelle entrée</div>', unsafe_allow_html=True)

    with st.form("form_saisie", clear_on_submit=True):
        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        with r1c1: matricule = st.text_input("Matricule *", placeholder="ex: 2024INF001")
        with r1c2: nom = st.text_input("Nom *", placeholder="ex: Dupont")
        with r1c3: prenom = st.text_input("Prénom", placeholder="ex: Marie")
        with r1c4:
            filiere = st.selectbox("Filière", ["","Informatique","Mathématiques","Physique",
                                               "Génie Civil","Économie","Droit","Médecine","Autre"])

        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        with r2c1:
            niveau = st.selectbox("Niveau", ["","L1","L2","L3","M1","M2","Doctorat"])
        with r2c2:
            existing = sorted(df['matiere'].dropna().unique().tolist()) if n else []
            matiere_opts = [""] + existing + (["+ Autre matière"] if existing else [])
            matiere_sel = st.selectbox("Matière *", matiere_opts)
        with r2c3:
            if matiere_sel == "+ Autre matière" or not existing:
                matiere = st.text_input("Nom de la matière", placeholder="ex: Algorithmique")
            else:
                matiere = matiere_sel
        with r2c4:
            type_eval = st.selectbox("Type d'évaluation", [
                "CC (Contrôle Continu)","TP (Travaux Pratiques)",
                "Examen Final","Rattrapage","Projet","Oral"
            ])

        r3c1, r3c2, r3c3, r3c4 = st.columns(4)
        with r3c1: note = st.number_input("Note (/20) *", min_value=0.0, max_value=20.0, step=0.25, value=0.0)
        with r3c2: coef = st.number_input("Coefficient", min_value=0.5, max_value=10.0, step=0.5, value=1.0)
        with r3c3: semestre = st.selectbox("Semestre", ["S1","S2","S3","S4","S5","S6"])
        with r3c4: annee = st.text_input("Année académique", value="2024-2025")

        obs = st.text_input("Observations (optionnel)", placeholder="Remarques éventuelles...")

        submitted = st.form_submit_button("➕ Ajouter la note", use_container_width=True, type="primary")

        if submitted:
            mat_final = matiere if (matiere_sel in ["+ Autre matière", ""] or not existing) else matiere_sel
            errors = []
            if not matricule.strip(): errors.append("Matricule requis")
            if not nom.strip(): errors.append("Nom requis")
            if not mat_final.strip(): errors.append("Matière requise")
            if note < 0 or note > 20: errors.append("Note entre 0 et 20")

            if errors:
                st.error("❌ " + " | ".join(errors))
            else:
                new_row = pd.DataFrame([{
                    'matricule': matricule.strip(),
                    'nom': nom.strip(), 'prenom': prenom.strip(),
                    'filiere': filiere, 'niveau': niveau,
                    'matiere': mat_final.strip(), 'type_eval': type_eval,
                    'note': note, 'coefficient': coef,
                    'semestre': semestre, 'annee': annee,
                    'observations': obs,
                    'date_saisie': datetime.now().strftime('%Y-%m-%d %H:%M'),
                    'mention': get_mention(note)
                }])
                st.session_state.data = pd.concat([st.session_state.data, new_row], ignore_index=True)
                m = get_mention(note)
                st.success(f"✅ Note ajoutée — {nom} {prenom} | {mat_final} | **{note}/20** | Mention : {m}")
                st.rerun()


# ═══════════════════════════════════════════════════════
# PAGE 2 — BASE DE DONNÉES
# ═══════════════════════════════════════════════════════
elif page == "📋 Base de données":

    st.markdown("""
    <div class="main-header">
        <div class="header-tag">Base de données</div>
        <h1>Toutes les <span>Entrées</span></h1>
        <p>Consultez, filtrez et gérez l'ensemble des notes saisies.</p>
    </div>
    """, unsafe_allow_html=True)

    df = st.session_state.data.copy()

    if len(df) == 0:
        st.info("📭 Aucune donnée. Commencez par saisir des notes ou chargez les données démo.")
        st.stop()

    # ── Filtres ──
    st.markdown('<div class="sec-title">// Filtres & Recherche</div>', unsafe_allow_html=True)
    fc1, fc2, fc3, fc4, fc5 = st.columns(5)
    with fc1: q = st.text_input("🔍 Recherche", placeholder="Nom, matricule, matière...")
    with fc2:
        filieres = ["Toutes"] + sorted(df['filiere'].replace('', 'N/A').dropna().unique().tolist())
        sel_fil = st.selectbox("Filière", filieres)
    with fc3:
        niveaux = ["Tous"] + sorted(df['niveau'].replace('', 'N/A').dropna().unique().tolist())
        sel_niv = st.selectbox("Niveau", niveaux)
    with fc4:
        mentions = ["Toutes"] + ["Excellent","Bien","Assez Bien","Passable","Insuffisant"]
        sel_men = st.selectbox("Mention", mentions)
    with fc5:
        sort_by = st.selectbox("Trier par", ["Date ↓","Note ↓","Note ↑","Nom A-Z"])

    # Appliquer filtres
    mask = pd.Series([True] * len(df), index=df.index)
    if q:
        mask &= (
            df['matricule'].str.contains(q, case=False, na=False) |
            df['nom'].str.contains(q, case=False, na=False) |
            df['prenom'].str.contains(q, case=False, na=False) |
            df['matiere'].str.contains(q, case=False, na=False)
        )
    if sel_fil != "Toutes":
        mask &= (df['filiere'].replace('', 'N/A') == sel_fil)
    if sel_niv != "Tous":
        mask &= (df['niveau'].replace('', 'N/A') == sel_niv)
    if sel_men != "Toutes":
        mask &= (df['mention'] == sel_men)

    dff = df[mask].copy()
    if sort_by == "Note ↓":   dff = dff.sort_values('note', ascending=False)
    elif sort_by == "Note ↑": dff = dff.sort_values('note', ascending=True)
    elif sort_by == "Nom A-Z": dff = dff.sort_values('nom')
    else: dff = dff.iloc[::-1]

    st.markdown(f"**{len(dff)}** résultat(s) sur **{len(df)}** entrée(s)")

    # ── Export ──
    ec1, ec2, ec3 = st.columns([1,1,4])
    csv_data = dff.to_csv(index=False, encoding='utf-8-sig')
    ec1.download_button("⬇️ Export CSV", data=csv_data.encode('utf-8-sig'),
                        file_name=f"notes_export_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv", use_container_width=True)
    json_data = dff.to_json(orient='records', force_ascii=False, indent=2)
    ec2.download_button("⬇️ Export JSON", data=json_data.encode('utf-8'),
                        file_name=f"notes_export_{datetime.now().strftime('%Y%m%d')}.json",
                        mime="application/json", use_container_width=True)

    # ── Tableau ──
    st.markdown("<br>", unsafe_allow_html=True)
    display_df = dff[['matricule','nom','prenom','filiere','niveau','matiere','type_eval',
                       'note','coefficient','mention','semestre','annee']].copy()
    display_df.columns = ['Matricule','Nom','Prénom','Filière','Niveau','Matière',
                          'Type','Note /20','Coef.','Mention','Semestre','Année']

    # Coloration de la colonne Note
    def color_note(val):
        if val >= 16: color = '#10b981'
        elif val >= 14: color = '#00e5ff'
        elif val >= 12: color = '#a78bfa'
        elif val >= 10: color = '#f59e0b'
        else: color = '#ef4444'
        return f'color: {color}; font-weight: 800; font-family: JetBrains Mono'

    def color_mention(val):
        colors = {'Excellent':'#10b981','Bien':'#00e5ff','Assez Bien':'#a78bfa',
                  'Passable':'#f59e0b','Insuffisant':'#ef4444'}
        c = colors.get(val, '#64748b')
        return f'color: {c}; font-weight: 700'

    styled = display_df.style\
        .applymap(color_note, subset=['Note /20'])\
        .applymap(color_mention, subset=['Mention'])\
        .set_properties(**{'font-size': '13px'})\
        .format({'Note /20': '{:.2f}', 'Coef.': '{:.1f}'})

    st.dataframe(styled, use_container_width=True, height=500, hide_index=True)

    # ── Supprimer une entrée ──
    st.markdown("---")
    st.markdown('<div class="sec-title">// Supprimer une entrée</div>', unsafe_allow_html=True)
    if len(dff) > 0:
        mats_list = [f"{r['matricule']} — {r['nom']} {r['prenom']} — {r['matiere']} ({r['note']}/20)"
                     for _, r in dff.iterrows()]
        del_sel = st.selectbox("Sélectionner l'entrée à supprimer", ["— choisir —"] + mats_list)
        if del_sel != "— choisir —" and st.button("🗑 Supprimer cette entrée", type="secondary"):
            idx_str = del_sel.split(" — ")[0]
            mask2 = ~((st.session_state.data['matricule'] == idx_str) &
                      (st.session_state.data['matiere'] == del_sel.split(" — ")[2].split(" (")[0]))
            st.session_state.data = st.session_state.data[mask2].reset_index(drop=True)
            st.success("✅ Entrée supprimée")
            st.rerun()


# ═══════════════════════════════════════════════════════
# PAGE 3 — ANALYSE DESCRIPTIVE
# ═══════════════════════════════════════════════════════
elif page == "📊 Analyse descriptive":

    st.markdown("""
    <div class="main-header">
        <div class="header-tag">Statistiques</div>
        <h1>Analyse <span>Descriptive</span></h1>
        <p>Vue d'ensemble des performances académiques — indicateurs statistiques complets.</p>
    </div>
    """, unsafe_allow_html=True)

    df = st.session_state.data.copy()
    if len(df) == 0:
        st.info("📈 Ajoutez des données pour visualiser les statistiques.")
        st.stop()

    notes = df['note'].values
    n = len(notes)
    mean = np.mean(notes)
    median = np.median(notes)
    std = np.std(notes)
    variance = np.var(notes)
    mn, mx = np.min(notes), np.max(notes)
    q1, q3 = np.percentile(notes, 25), np.percentile(notes, 75)
    iqr = q3 - q1
    pass_rate = (notes >= 10).mean() * 100
    fail_rate = 100 - pass_rate

    # ── KPIs ──
    st.markdown('<div class="sec-title">// Indicateurs clés</div>', unsafe_allow_html=True)
    kpi_cols = st.columns(5)
    kpis = [
        ("Effectif total", str(n), "#00e5ff"),
        ("Moyenne", f"{mean:.2f}/20", "#00e5ff"),
        ("Médiane", f"{median:.2f}/20", "#a78bfa"),
        ("Écart-type", f"{std:.2f}", "#f59e0b"),
        ("Taux réussite", f"{pass_rate:.1f}%", "#10b981" if pass_rate >= 50 else "#ef4444"),
    ]
    for col, (lbl, val, clr) in zip(kpi_cols, kpis):
        col.markdown(f"""
        <div class="metric-card">
            <div class="m-val" style="color:{clr}">{val}</div>
            <div class="m-label">{lbl}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    kpi2 = st.columns(5)
    kpis2 = [
        ("Note min", f"{mn:.2f}", "#ef4444"),
        ("Note max", f"{mx:.2f}", "#10b981"),
        ("Q1 (25%)", f"{q1:.2f}", "#a78bfa"),
        ("Q3 (75%)", f"{q3:.2f}", "#a78bfa"),
        ("IQR", f"{iqr:.2f}", "#f59e0b"),
    ]
    for col, (lbl, val, clr) in zip(kpi2, kpis2):
        col.markdown(f"""
        <div class="metric-card">
            <div class="m-val" style="color:{clr}">{val}</div>
            <div class="m-label">{lbl}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Graphiques Ligne 1 ──
    g1c1, g1c2 = st.columns(2)

    with g1c1:
        st.markdown('<div class="sec-title">// Distribution des notes</div>', unsafe_allow_html=True)
        fig_hist = go.Figure()
        fig_hist.add_trace(go.Histogram(
            x=notes, nbinsx=20,
            marker=dict(
                color=notes,
                colorscale=[[0,'#ef4444'],[0.5,'#f59e0b'],[0.7,'#a78bfa'],[1,'#10b981']],
                line=dict(color='#0a0e1a', width=1)
            ),
            opacity=0.9, name='Notes'
        ))
        fig_hist.add_vline(x=mean, line_dash="dash", line_color="#00e5ff",
                           annotation_text=f"Moy. {mean:.1f}", annotation_font_color="#00e5ff")
        fig_hist.add_vline(x=10, line_dash="dot", line_color="#ef4444",
                           annotation_text="Seuil 10", annotation_font_color="#ef4444")
        fig_hist.update_layout(
            **PLOTLY_THEME, height=320, margin=dict(t=10,b=20,l=0,r=0),
            xaxis=dict(title='Note /20', gridcolor='#1f2d45', range=[0,20]),
            yaxis=dict(title='Effectif', gridcolor='#1f2d45'),
            showlegend=False,
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with g1c2:
        st.markdown('<div class="sec-title">// Répartition par mention</div>', unsafe_allow_html=True)
        mention_counts = df['mention'].value_counts()
        mention_order = ['Excellent','Bien','Assez Bien','Passable','Insuffisant']
        mention_colors = ['#10b981','#00e5ff','#a78bfa','#f59e0b','#ef4444']
        vals = [mention_counts.get(m, 0) for m in mention_order]
        fig_men = go.Figure(go.Pie(
            labels=mention_order, values=vals,
            marker=dict(colors=mention_colors, line=dict(color='#0a0e1a', width=2)),
            textinfo='percent+label', textfont=dict(size=11),
            hole=0.45,
        ))
        fig_men.update_layout(
            **PLOTLY_THEME, height=320, margin=dict(t=10,b=10,l=0,r=0),
            showlegend=True,
            legend=dict(font=dict(size=10), bgcolor='rgba(0,0,0,0)')
        )
        st.plotly_chart(fig_men, use_container_width=True)

    # ── Graphiques Ligne 2 ──
    g2c1, g2c2 = st.columns(2)

    with g2c1:
        st.markdown('<div class="sec-title">// Moyenne par matière</div>', unsafe_allow_html=True)
        by_mat = df.groupby('matiere')['note'].agg(['mean','count']).reset_index()
        by_mat.columns = ['matiere','moyenne','effectif']
        by_mat = by_mat.sort_values('moyenne', ascending=True)
        colors_mat = [note_color(v) for v in by_mat['moyenne']]
        fig_mat = go.Figure(go.Bar(
            x=by_mat['moyenne'], y=by_mat['matiere'], orientation='h',
            marker=dict(color=colors_mat, line=dict(color='#0a0e1a', width=1)),
            text=[f"{v:.1f}" for v in by_mat['moyenne']], textposition='outside',
            textfont=dict(size=11),
        ))
        fig_mat.add_vline(x=10, line_dash="dot", line_color="#ef4444")
        fig_mat.update_layout(
            **PLOTLY_THEME, height=max(250, len(by_mat)*35+60),
            margin=dict(t=10,b=20,l=0,r=60),
            xaxis=dict(title='Moyenne /20', gridcolor='#1f2d45', range=[0,22]),
            yaxis=dict(title='', gridcolor='#1f2d45'),
            showlegend=False,
        )
        st.plotly_chart(fig_mat, use_container_width=True)

    with g2c2:
        st.markdown('<div class="sec-title">// Moyenne par filière</div>', unsafe_allow_html=True)
        df_fil = df.copy()
        df_fil['filiere'] = df_fil['filiere'].replace('', 'Non spécifiée')
        by_fil = df_fil.groupby('filiere')['note'].agg(['mean','count']).reset_index()
        by_fil.columns = ['filiere','moyenne','effectif']
        by_fil = by_fil.sort_values('moyenne', ascending=False)
        colors_fil = [note_color(v) for v in by_fil['moyenne']]
        fig_fil = go.Figure(go.Bar(
            x=by_fil['filiere'], y=by_fil['moyenne'],
            marker=dict(color=colors_fil, line=dict(color='#0a0e1a', width=1)),
            text=[f"{v:.1f}<br>({int(c)} étudiants)" for v, c in zip(by_fil['moyenne'], by_fil['effectif'])],
            textposition='outside', textfont=dict(size=10),
        ))
        fig_fil.add_hline(y=10, line_dash="dot", line_color="#ef4444")
        fig_fil.update_layout(
            **PLOTLY_THEME, height=320,
            margin=dict(t=10,b=20,l=0,r=0),
            xaxis=dict(title='', gridcolor='#1f2d45'),
            yaxis=dict(title='Moyenne /20', gridcolor='#1f2d45', range=[0, 24]),
            showlegend=False,
        )
        st.plotly_chart(fig_fil, use_container_width=True)

    # ── Boîte à moustaches ──
    st.markdown('<div class="sec-title">// Boîte à moustaches — Distribution par filière</div>', unsafe_allow_html=True)
    df_box = df.copy()
    df_box['filiere'] = df_box['filiere'].replace('', 'Non spécifiée')
    fig_box = go.Figure()
    for i, fil in enumerate(sorted(df_box['filiere'].unique())):
        sub = df_box[df_box['filiere'] == fil]['note']
        clr = ['#00e5ff','#a78bfa','#10b981','#f59e0b','#ef4444'][i % 5]
        fig_box.add_trace(go.Box(
            y=sub, name=fil,
            marker_color=clr, line_color=clr,
            fillcolor=clr.replace('ff','33') if len(clr)==7 else clr+'33',
            boxmean='sd'
        ))
    fig_box.add_hline(y=10, line_dash="dot", line_color="#ef4444",
                      annotation_text="Seuil 10", annotation_font_color="#ef4444")
    fig_box.update_layout(
        **PLOTLY_THEME, height=350,
        margin=dict(t=10,b=20,l=0,r=0),
        yaxis=dict(title='Note /20', gridcolor='#1f2d45'),
        showlegend=False,
    )
    st.plotly_chart(fig_box, use_container_width=True)

    # ── Tableau de synthèse statistique ──
    st.markdown('<div class="sec-title">// Tableau de synthèse complète</div>', unsafe_allow_html=True)
    groups = {'Global': df['note']}
    for niv in sorted(df['niveau'].replace('','N/A').unique()):
        sub = df[df['niveau'].replace('','N/A') == niv]['note']
        if len(sub) > 0:
            groups[f'Niveau {niv}'] = sub

    summary_rows = []
    for gname, gnotes in groups.items():
        gn = gnotes.values
        p = (gn >= 10).mean() * 100
        summary_rows.append({
            'Groupe': gname,
            'Effectif': len(gn),
            'Moyenne': round(float(np.mean(gn)), 2),
            'Médiane': round(float(np.median(gn)), 2),
            'Écart-type': round(float(np.std(gn)), 2),
            'Variance': round(float(np.var(gn)), 2),
            'Min': round(float(np.min(gn)), 2),
            'Max': round(float(np.max(gn)), 2),
            'Q1': round(float(np.percentile(gn,25)), 2),
            'Q3': round(float(np.percentile(gn,75)), 2),
            '% Réussite': round(p, 1),
        })

    sum_df = pd.DataFrame(summary_rows)

    def highlight_group(row):
        styles = [''] * len(row)
        if row['Groupe'] == 'Global':
            styles = ['font-weight: bold; color: #00e5ff'] * len(row)
        return styles

    def color_pass(val):
        if isinstance(val, (int, float)):
            return f'color: {"#10b981" if val >= 50 else "#ef4444"}; font-weight: 700'
        return ''

    styled_sum = sum_df.style\
        .apply(highlight_group, axis=1)\
        .applymap(color_pass, subset=['% Réussite'])

    st.dataframe(styled_sum, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════
# PAGE 4 — IMPORT / EXPORT
# ═══════════════════════════════════════════════════════
elif page == "⬆️ Import / Export":

    st.markdown("""
    <div class="main-header">
        <div class="header-tag">Import / Export</div>
        <h1>Gestion des <span>Données</span></h1>
        <p>Importez un fichier CSV ou exportez vos données dans différents formats.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Import CSV ──
    st.markdown('<div class="sec-title">// Importer un fichier CSV</div>', unsafe_allow_html=True)
    st.info("""
    **Format attendu :** `matricule, nom, prenom, filiere, niveau, matiere, type_eval, note, coefficient, semestre, annee`
    - Séparateur : virgule `,`
    - Encodage : UTF-8
    - La première ligne peut être un en-tête (automatiquement détecté)
    - La colonne `note` doit être entre 0 et 20
    """)

    uploaded = st.file_uploader("Choisir un fichier CSV", type=["csv", "txt"])
    if uploaded:
        try:
            raw = uploaded.read().decode('utf-8-sig')
            df_imp = pd.read_csv(io.StringIO(raw))

            # Normaliser les colonnes
            col_map = {
                'matricule':'matricule','nom':'nom','prenom':'prenom',
                'filiere':'filiere','niveau':'niveau','matiere':'matiere',
                'type':'type_eval','type_eval':'type_eval',
                'note':'note','coefficient':'coefficient','coef':'coefficient',
                'semestre':'semestre','annee':'annee','observations':'observations','obs':'observations'
            }
            df_imp.columns = [col_map.get(c.strip().lower(), c.strip().lower()) for c in df_imp.columns]

            required = ['matricule','nom','matiere','note']
            missing = [c for c in required if c not in df_imp.columns]
            if missing:
                st.error(f"❌ Colonnes manquantes : {', '.join(missing)}")
            else:
                df_imp['note'] = pd.to_numeric(df_imp['note'], errors='coerce')
                valid = df_imp.dropna(subset=['note'])
                valid = valid[(valid['note'] >= 0) & (valid['note'] <= 20)]
                skipped = len(df_imp) - len(valid)

                for col, default in [('prenom',''),('filiere',''),('niveau',''),
                                     ('type_eval','CC'),('coefficient',1.0),
                                     ('semestre','S1'),('annee','2024-2025'),('observations','')]:
                    if col not in valid.columns: valid[col] = default

                valid['mention'] = valid['note'].apply(get_mention)
                valid['date_saisie'] = datetime.now().strftime('%Y-%m-%d %H:%M')
                valid['coefficient'] = pd.to_numeric(valid['coefficient'], errors='coerce').fillna(1.0)

                st.success(f"✅ **{len(valid)}** lignes valides détectées ({skipped} ignorées)")
                st.dataframe(valid[['matricule','nom','prenom','matiere','note','mention']].head(10),
                             hide_index=True, use_container_width=True)

                mode = st.radio("Mode d'import", ["Ajouter aux données existantes", "Remplacer les données existantes"])
                if st.button("⬆️ Confirmer l'import", type="primary"):
                    if mode == "Remplacer les données existantes":
                        st.session_state.data = valid[st.session_state.data.columns.tolist()
                                                       if set(st.session_state.data.columns) <= set(valid.columns)
                                                       else valid.columns].copy()
                    else:
                        st.session_state.data = pd.concat([st.session_state.data, valid], ignore_index=True)
                    st.success(f"✅ Import terminé ! {len(valid)} entrées ajoutées.")
                    st.rerun()
        except Exception as e:
            st.error(f"❌ Erreur lors de la lecture du fichier : {e}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Télécharger modèle ──
    st.markdown('<div class="sec-title">// Modèle CSV à télécharger</div>', unsafe_allow_html=True)
    template_csv = """matricule,nom,prenom,filiere,niveau,matiere,type_eval,note,coefficient,semestre,annee
2024INF001,Dupont,Marie,Informatique,L3,Algorithmique,Examen Final,14.5,2,S1,2024-2025
2024INF002,Martin,Jean,Informatique,L3,Bases de Données,CC,12.0,1,S1,2024-2025
2024MAT001,Bernard,Sophie,Mathématiques,L2,Analyse,Examen Final,16.0,2,S1,2024-2025
"""
    st.download_button(
        "⬇️ Télécharger le modèle CSV",
        data=template_csv.encode('utf-8-sig'),
        file_name="modele_notes.csv",
        mime="text/csv"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Export ──
    df = st.session_state.data
    if len(df) > 0:
        st.markdown('<div class="sec-title">// Exporter les données</div>', unsafe_allow_html=True)
        ec1, ec2 = st.columns(2)
        with ec1:
            csv_out = df.to_csv(index=False, encoding='utf-8-sig')
            st.download_button("⬇️ Export CSV complet", data=csv_out.encode('utf-8-sig'),
                               file_name=f"notes_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                               mime="text/csv", use_container_width=True)
        with ec2:
            json_out = df.to_json(orient='records', force_ascii=False, indent=2)
            st.download_button("⬇️ Export JSON complet", data=json_out.encode('utf-8'),
                               file_name=f"notes_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                               mime="application/json", use_container_width=True)
