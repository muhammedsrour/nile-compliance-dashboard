import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE SETUP ---
st.set_page_config(page_title="Nile Finance GRC Dashboard", layout="wide")

# Custom Styling to match the original "Nile Finance" blue/grey theme
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    .stMetric { background-color: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1); border: 1px solid #e2e8f0; }
    div[data-testid="stExpander"] { background-color: white; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- DATA LOADING FUNCTION ---
@st.cache_data
def load_all_data():
    try:
        assets = pd.read_excel("data/Asset_Inventory.xlsx")
        risks = pd.read_excel("data/Risk_Register.xlsx")
        controls = pd.read_excel("data/Control_Mapping.xlsx")
        gaps = pd.read_excel("data/Gap_Analysis.xlsx")
        return assets, risks, controls, gaps
    except Exception as e:
        st.error(f"Error loading Excel files: {e}")
        return [pd.DataFrame()] * 4

df_assets, df_risks, df_controls, df_gaps = load_all_data()

# --- HEADER ---
st.title("🛡️ Nile Finance Services")
st.caption("GRC Dashboard | ISMS & PCI DSS Integrated Data")
st.divider()

# --- TOP ROW: KPI METRICS ---
if not df_risks.empty:
    avg_risk = df_risks["Inherent Risk Score"].mean()
    total_assets = len(df_assets)
    open_risks = len(df_risks[df_risks["Risk Status"] == "Open"])
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall Risk Score", f"{avg_risk:.1f}", delta="-1.2", delta_color="inverse")
    m2.metric("Critical Assets", total_assets)
    m3.metric("Open Risk Items", open_risks)
    m4.metric("Audit Readiness", "74%", "12%")

# --- TABS FOR DIFFERENT MODULES ---
tab1, tab2, tab3, tab4 = st.tabs(["📊 Executive Dashboard", "🔎 Risk Heatmap", "🛡️ Controls & Gaps", "📋 Asset Inventory"])

# --- TAB 1: EXECUTIVE DASHBOARD ---
with tab1:
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("🎯 Compliance by Standard")
        # Feature: Gauge/Circular Progress (Aggregated from Gap Analysis)
        if not df_gaps.empty:
            comp_val = (len(df_gaps[df_gaps["Implementation Status"] == "Implemented"]) / len(df_gaps)) * 100
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number", value=comp_val,
                title={'text': "Total Compliance %"},
                gauge={'bar': {'color': "#1e3a8a"}, 'steps': [{'range': [0, 50], 'color': "#fee2e2"}, {'range': [50, 80], 'color': "#fef3c7"}, {'range': [80, 100], 'color': "#dcfce7"}]}
            ))
            fig_gauge.update_layout(height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)

    with col_b:
        st.subheader("📊 Asset CIA Criticality")
        # Feature: Stacked Bar Chart for Assets
        if not df_assets.empty:
            fig_cia = px.bar(df_assets, x="Asset Type", color="CIA Impact", 
                             title="CIA Impact Distribution", barmode="group",
                             color_discrete_sequence=px.colors.qualitative.Safe)
            st.plotly_chart(fig_cia, use_container_width=True)

# --- TAB 2: RISK HEATMAP ---
with tab2:
    st.subheader("🔥 Risk Assessment Matrix")
    if not df_risks.empty:
        # Create Heatmap data
        risk_matrix = df_risks.groupby(['Likelihood (1-5)', 'Impact (1-5)']).size().reset_index(name='Count')
        
        fig_heat = px.density_heatmap(risk_matrix, x="Impact (1-5)", y="Likelihood (1-5)", z="Count",
                                      color_continuous_scale="Reds", text_auto=True,
                                      labels={'Impact (1-5)': 'Impact', 'Likelihood (1-5)': 'Likelihood'})
        
        st.plotly_chart(fig_heat, use_container_width=True)
        
        st.subheader("📋 Detailed Risk Register")
        st.dataframe(df_risks, use_container_width=True)

# --- TAB 3: CONTROLS & GAPS ---
with tab3:
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("🍩 Control Status")
        # Feature: Donut Chart (Control Implementation)
        if not df_controls.empty:
            fig_donut = px.pie(df_controls, names="Implementation Status", hole=0.5,
                               color_discrete_map={'Implemented':'#22c55e', 'Partial':'#eab308', 'Not Implemented':'#ef4444'})
            st.plotly_chart(fig_donut, use_container_width=True)

    with c2:
        st.subheader("📉 Gap Analysis by Requirement")
        # Feature: Horizontal Bar Chart
        if not df_gaps.empty:
            fig_gap = px.bar(df_gaps, y="Domain / Requirement", x="Risk Level", orientation='h',
                             color="Implementation Status", barmode="stack")
            st.plotly_chart(fig_gap, use_container_width=True)

# --- TAB 4: ASSET INVENTORY ---
with tab4:
    st.subheader("📦 Critical Asset Registry")
    if not df_assets.empty:
        # Search functionality
        search = st.text_input("Search Assets by Name or Owner")
        filtered_df = df_assets[df_assets['Asset Name'].str.contains(search, case=False) | 
                                df_assets['Owner'].str.contains(search, case=False)]
        
        st.table(filtered_df)

        