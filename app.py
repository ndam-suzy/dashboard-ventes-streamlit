import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------
# Configuration de la page
# --------------------------
st.set_page_config(page_title="Dashboard Suzy", layout="wide")
st.title(" Dashboard ")
st.markdown("---")

# --------------------------
# Charger les données
# --------------------------
df = pd.read_excel("data_dashboard_large.xlsx")
df['Montant'] = pd.to_numeric(df['Montant'], errors='coerce').fillna(0)
df['Date_Transaction'] = pd.to_datetime(df['Date_Transaction'], errors='coerce')
df = df.dropna(subset=['Date_Transaction'])

# --------------------------
# Barre latérale : Filtres interactifs
# --------------------------
st.sidebar.header("Filtres  (sélectionnez pour filtrer)")

# Magasin
magasins = df['Magasin'].unique().tolist()
selected_magasin = st.sidebar.multiselect("Sélectionnez le(s) magasin(s)", magasins)

# Catégorie
categories = df['Categorie_Produit'].unique().tolist()
selected_categorie = st.sidebar.multiselect("Sélectionnez la/les catégorie(s)", categories)

# Mode de paiement
modes = df['Mode_Paiement'].unique().tolist()
selected_mode = st.sidebar.multiselect("Sélectionnez le(s) mode(s) de paiement", modes)

# Période
min_date = df['Date_Transaction'].min()
max_date = df['Date_Transaction'].max()
selected_date = st.sidebar.date_input("Sélectionnez la période", [min_date, max_date], min_value=min_date, max_value=max_date)

# --------------------------
# Filtrer les données seulement si des filtres sont sélectionnés
# --------------------------
df_filtered = df.copy()

if selected_magasin:
    df_filtered = df_filtered[df_filtered['Magasin'].isin(selected_magasin)]

if selected_categorie:
    df_filtered = df_filtered[df_filtered['Categorie_Produit'].isin(selected_categorie)]

if selected_mode:
    df_filtered = df_filtered[df_filtered['Mode_Paiement'].isin(selected_mode)]

if selected_date:
    df_filtered = df_filtered[
        (df_filtered['Date_Transaction'] >= pd.to_datetime(selected_date[0])) &
        (df_filtered['Date_Transaction'] <= pd.to_datetime(selected_date[1]))
    ]

# --------------------------
# Vérifier si le dataframe filtré est vide
# --------------------------
if df_filtered.empty:
    st.warning("⚠️ Aucun résultat pour ces filtres. Veuillez modifier vos sélections.")
else:
    # --------------------------
    # Section 1 : Vue d'ensemble
    # --------------------------
    st.markdown("##  Vue d'ensemble")
    total_ventes = df_filtered['Montant'].sum()
    nb_transactions = df_filtered.shape[0]
    montant_moyen = df_filtered['Montant'].mean()
    satisfaction_moyenne = df_filtered['Satisfaction_Client'].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(" Total des ventes (€)", f"{total_ventes:,.2f}")
    col2.metric(" Nombre de transactions", f"{nb_transactions}")
    col3.metric(" Montant moyen par transaction (€)", f"{montant_moyen:,.2f}")
    col4.metric(" Satisfaction client moyenne", f"{satisfaction_moyenne:.2f}")

    df_ventes_jour = df_filtered.groupby('Date_Transaction')['Montant'].sum().reset_index()
    fig_ventes = px.line(df_ventes_jour, x='Date_Transaction', y='Montant', markers=True,
                         title="Ventes quotidiennes (€)", color_discrete_sequence=['deeppink'])
    fig_ventes.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(255,240,245,0.3)', font=dict(color='darkred'))
    st.plotly_chart(fig_ventes, use_container_width=True, key="ventes_quotidiennes")

    # --------------------------
    # Section 2 : Analyse par magasin
    # --------------------------
    st.markdown("---")
    st.markdown("##  Analyse par magasin")
    df_magasin = df_filtered.groupby('Magasin').agg({'Montant': ['sum', 'mean'], 'ID_Client': 'count'}).reset_index()
    df_magasin.columns = ['Magasin', 'Ventes_totales', 'Montant_moyen', 'Nb_transactions']

    if not df_magasin.empty:
        fig_pie_mag = px.pie(df_magasin, names='Magasin', values='Ventes_totales',
                             title="Répartition des ventes par magasin", color_discrete_sequence=px.colors.sequential.Pinkyl)
        st.plotly_chart(fig_pie_mag, use_container_width=True, key="pie_magasin")

        fig_bar_mag = px.bar(df_magasin, x='Magasin', y='Montant_moyen', text='Montant_moyen',
                             title="Montant moyen par transaction par magasin (€)",
                             color_discrete_sequence=px.colors.sequential.Pinkyl)
        fig_bar_mag.update_traces(texttemplate='%{text:.2f}€', textposition='outside')
        fig_bar_mag.update_layout(yaxis_title='Montant moyen (€)', xaxis_title='Magasin')
        st.plotly_chart(fig_bar_mag, use_container_width=True, key="bar_magasin")
        st.dataframe(df_magasin)
    else:
        st.info("Aucun magasin à afficher.")

    # --------------------------
    # Section 3 : Analyse par catégories de produits
    # --------------------------
    st.markdown("---")
    st.markdown("##  Analyse par catégories de produits")
    df_categorie_qt = df_filtered.groupby('Categorie_Produit')['Quantite'].sum().reset_index()
    if not df_categorie_qt.empty:
        fig_hist = px.bar(df_categorie_qt, x='Categorie_Produit', y='Quantite', text='Quantite',
                          title="Quantité totale vendue par catégorie", color_discrete_sequence=['hotpink'])
        fig_hist.update_traces(textposition='outside')
        st.plotly_chart(fig_hist, use_container_width=True, key="hist_quantite")

    df_categorie_magasin = df_filtered.groupby(['Magasin','Categorie_Produit'])['Montant'].sum().reset_index()
    if not df_categorie_magasin.empty:
        fig_stack = px.bar(df_categorie_magasin, x='Magasin', y='Montant', color='Categorie_Produit',
                           title="Montant des ventes par catégorie et magasin", text='Montant',
                           color_discrete_sequence=px.colors.sequential.Pinkyl)
        fig_stack.update_traces(texttemplate='%{text:.2f}€', textposition='inside')
        st.plotly_chart(fig_stack, use_container_width=True, key="stack_ventes")

    # --------------------------
    # Section 4 : Modes de paiement
    # --------------------------
    st.markdown("---")
    st.markdown("##  Analyse des modes de paiement")
    df_paiement = df_filtered['Mode_Paiement'].value_counts().reset_index()
    df_paiement.columns = ['Mode_Paiement', 'Nombre_Transactions']
    if not df_paiement.empty:
        fig_pie_paiement = px.pie(df_paiement, names='Mode_Paiement', values='Nombre_Transactions',
                                  title="Répartition des transactions par mode de paiement",
                                  color_discrete_sequence=px.colors.sequential.Pinkyl)
        st.plotly_chart(fig_pie_paiement, use_container_width=True, key="pie_paiement")
        mode_plus_utilise = df_filtered['Mode_Paiement'].mode()[0]
        st.metric("Mode de paiement le plus utilisé", mode_plus_utilise)

    # --------------------------
    # Section 5 : Satisfaction client
    # --------------------------
    st.markdown("---")
    st.markdown("##  Analyse de la satisfaction client")
    df_satisf_combined = df_filtered.groupby(['Magasin','Categorie_Produit'])['Satisfaction_Client'].mean().reset_index()
    if not df_satisf_combined.empty:
        fig_satisf_combined = px.bar(df_satisf_combined, x='Magasin', y='Satisfaction_Client', color='Categorie_Produit',
                                     barmode='group', text='Satisfaction_Client',
                                     title="Satisfaction client moyenne par magasin et par catégorie",
                                     color_discrete_sequence=px.colors.sequential.Pinkyl)
        fig_satisf_combined.update_traces(texttemplate='%{text:.2f}', textposition='outside')
        st.plotly_chart(fig_satisf_combined, use_container_width=True, key="satisf_combined")

    df_satisf_dist = df_filtered['Satisfaction_Client'].value_counts().sort_index().reset_index()
    df_satisf_dist.columns = ['Score', 'Nombre']
    st.dataframe(df_satisf_dist)
