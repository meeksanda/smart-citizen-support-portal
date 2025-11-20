import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="Smart Citizen Support Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f4788;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f4788;
    }
    .high-need {
        color: #d32f2f;
        font-weight: bold;
    }
    .medium-need {
        color: #f57c00;
        font-weight: bold;
    }
    .low-need {
        color: #388e3c;
        font-weight: bold;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'audit_log' not in st.session_state:
    st.session_state.audit_log = []
if 'metric_weights' not in st.session_state:
    st.session_state.metric_weights = {
        'income': 1.0,
        'employment': 1.0,
        'disability': 0.8,
        'household_composition': 0.6,
        'population_density': 0.5,
        'public_access': 0.9,
        'education_access': 0.8,
        'transport': 0.7,
        'digital_connectivity': 0.7,
        'immigration': 0.6,
        'knn_similarity': 0.5,
        'economic_contribution': 0.4
    }

# Generate mock data for Spanish autonomous communities
@st.cache_data
def load_regional_data():
    regions = [
        'Andalucía', 'Aragón', 'Asturias', 'Baleares', 'Canarias',
        'Cantabria', 'Castilla y León', 'Castilla-La Mancha', 'Cataluña',
        'Comunidad Valenciana', 'Extremadura', 'Galicia', 'Madrid',
        'Murcia', 'Navarra', 'País Vasco', 'La Rioja'
    ]
    
    np.random.seed(42)
    data = {
        'region': regions,
        'income': np.random.uniform(18000, 35000, len(regions)),
        'employment_rate': np.random.uniform(55, 75, len(regions)),
        'unemployment_rate': np.random.uniform(8, 25, len(regions)),
        'disability_prevalence': np.random.uniform(5, 12, len(regions)),
        'household_size': np.random.uniform(2.2, 2.8, len(regions)),
        'population': np.random.uniform(500000, 8500000, len(regions)),
        'population_density': np.random.uniform(20, 850, len(regions)),
        'physicians_per_1000': np.random.uniform(3.2, 5.8, len(regions)),
        'schools_per_10000': np.random.uniform(8, 15, len(regions)),
        'transport_coverage': np.random.uniform(60, 95, len(regions)),
        'digital_connectivity': np.random.uniform(65, 98, len(regions)),
        'immigration_rate': np.random.uniform(2, 18, len(regions)),
        'knn_similarity': np.random.uniform(0.3, 0.8, len(regions)),
        'gdp_contribution': np.random.uniform(1.5, 19, len(regions)),
        'data_quality': np.random.uniform(0.7, 1.0, len(regions))
    }
    
    df = pd.DataFrame(data)
    
    # Add coordinates for map visualization
    coords = {
        'Andalucía': (37.5, -4.5), 'Aragón': (41.5, -1.0), 'Asturias': (43.3, -5.8),
        'Baleares': (39.6, 3.0), 'Canarias': (28.3, -16.5), 'Cantabria': (43.2, -4.0),
        'Castilla y León': (41.8, -4.5), 'Castilla-La Mancha': (39.5, -3.0),
        'Cataluña': (41.8, 1.5), 'Comunidad Valenciana': (39.5, -0.5),
        'Extremadura': (39.5, -6.0), 'Galicia': (42.8, -8.0), 'Madrid': (40.4, -3.7),
        'Murcia': (38.0, -1.2), 'Navarra': (42.8, -1.6), 'País Vasco': (43.0, -2.7),
        'La Rioja': (42.3, -2.5)
    }
    
    df['lat'] = df['region'].map(lambda x: coords[x][0])
    df['lon'] = df['region'].map(lambda x: coords[x][1])
    
    return df

# Calculate Need Index
def calculate_need_index(df, weights):
    # Normalize metrics (0-1 scale)
    normalized = df.copy()
    
    # Inverse normalization for positive metrics (higher is better)
    positive_metrics = ['income', 'employment_rate', 'physicians_per_1000', 
                        'schools_per_10000', 'transport_coverage', 'digital_connectivity']
    for metric in positive_metrics:
        if metric in ['income']:
            col = metric
        elif metric == 'employment_rate':
            col = 'employment_rate'
        else:
            col = metric
        if col in normalized.columns:
            normalized[f'{col}_norm'] = 1 - (normalized[col] - normalized[col].min()) / (normalized[col].max() - normalized[col].min())
    
    # Direct normalization for negative metrics (higher is worse/more need)
    negative_metrics = ['unemployment_rate', 'disability_prevalence', 'immigration_rate']
    for metric in negative_metrics:
        if metric in normalized.columns:
            normalized[f'{metric}_norm'] = (normalized[metric] - normalized[metric].min()) / (normalized[metric].max() - normalized[metric].min())
    
    # Calculate weighted Need Index
    need_components = {
        'income': normalized.get('income_norm', 0) * weights['income'],
        'employment': normalized.get('unemployment_rate_norm', 0) * weights['employment'],
        'disability': normalized.get('disability_prevalence_norm', 0) * weights['disability'],
        'household': (1 - (normalized['household_size'] - normalized['household_size'].min()) / 
                     (normalized['household_size'].max() - normalized['household_size'].min())) * weights['household_composition'],
        'density': (1 - (normalized['population_density'] - normalized['population_density'].min()) / 
                   (normalized['population_density'].max() - normalized['population_density'].min())) * weights['population_density'],
        'public_access': normalized.get('physicians_per_1000_norm', 0) * weights['public_access'],
        'education': normalized.get('schools_per_10000_norm', 0) * weights['education_access'],
        'transport': normalized.get('transport_coverage_norm', 0) * weights['transport'],
        'digital': normalized.get('digital_connectivity_norm', 0) * weights['digital_connectivity'],
        'immigration': normalized.get('immigration_rate_norm', 0) * weights['immigration'],
        'knn': (1 - normalized['knn_similarity']) * weights['knn_similarity'],
        'gdp': (1 - (normalized['gdp_contribution'] - normalized['gdp_contribution'].min()) / 
               (normalized['gdp_contribution'].max() - normalized['gdp_contribution'].min())) * weights['economic_contribution']
    }
    
    need_df = pd.DataFrame(need_components)
    normalized['need_index'] = need_df.sum(axis=1) / sum(weights.values())
    
    return normalized

# ML Model simulations
def get_fair_region_comparables(region_data):
    """Simulate KNN to Nordic countries"""
    nordics = ['Sweden', 'Denmark', 'Norway']
    similarities = np.random.uniform(0.6, 0.9, 3)
    return list(zip(nordics, similarities))

def get_feature_importance(region_data):
    """Simulate Random Forest feature importance"""
    features = {
        'Unemployment Rate': 0.18,
        'Income Level': 0.15,
        'Digital Connectivity': 0.12,
        'Public Access': 0.11,
        'Education Access': 0.10,
        'Immigration Rate': 0.09,
        'Transport Coverage': 0.08,
        'Disability Prevalence': 0.07,
        'Population Density': 0.06,
        'KNN Similarity': 0.04
    }
    return features

def get_funding_recommendation(need_index, population):
    """Simulate DNN funding recommendation with confidence interval"""
    base_funding = need_index * population * 150  # Base rate per capita
    p25 = base_funding * 0.85
    p50 = base_funding
    p75 = base_funding * 1.15
    return p25, p50, p75

def add_to_audit_log(action, user, details):
    """Add entry to audit log"""
    entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'user': user,
        'action': action,
        'details': details
    }
    st.session_state.audit_log.append(entry)

# Main app
def main():
    st.markdown('<p class="main-header">🏛️ Smart Citizen Support Portal</p>', unsafe_allow_html=True)
    st.markdown("### AI-Assisted Decision System for Fair and Transparent Social Aid Allocation")
    
    # Sidebar navigation
    with st.sidebar:
        st.image("https://via.placeholder.com/300x100/1f4788/ffffff?text=SCSP", use_container_width=True)
        st.markdown("---")
        
        page = st.radio(
            "Navigation",
            ["📊 Dashboard", "🗺️ Regional Analysis", "⚖️ Scenario Planning", 
             "📈 Model Insights", "📋 Audit Log", "⚙️ Settings"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        st.info("**Current User:** Policy Analyst\n\n**Role:** Ministry of Social Rights")
        
        if st.button("🔄 Refresh Data"):
            st.cache_data.clear()
            st.rerun()
    
    # Load data
    df = load_regional_data()
    df_with_need = calculate_need_index(df, st.session_state.metric_weights)
    
    # Page routing
    if page == "📊 Dashboard":
        show_dashboard(df_with_need)
    elif page == "🗺️ Regional Analysis":
        show_regional_analysis(df_with_need)
    elif page == "⚖️ Scenario Planning":
        show_scenario_planning(df_with_need)
    elif page == "📈 Model Insights":
        show_model_insights(df_with_need)
    elif page == "📋 Audit Log":
        show_audit_log()
    elif page == "⚙️ Settings":
        show_settings()

def show_dashboard(df):
    st.header("📊 National Overview Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_need = df['need_index'].mean()
        st.metric("Average Need Index", f"{avg_need:.3f}", 
                 delta=f"{(avg_need - 0.5):.3f} vs baseline")
    
    with col2:
        high_need_regions = len(df[df['need_index'] > 0.6])
        st.metric("High-Need Regions", high_need_regions,
                 delta=f"{high_need_regions/len(df)*100:.1f}% of total")
    
    with col3:
        total_pop = df['population'].sum()
        st.metric("Total Population", f"{total_pop/1e6:.1f}M")
    
    with col4:
        avg_quality = df['data_quality'].mean()
        st.metric("Avg Data Quality", f"{avg_quality*100:.1f}%",
                 delta="Good" if avg_quality > 0.85 else "Monitor")
    
    st.markdown("---")
    
    # Map visualization
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🗺️ Need Index by Region")
        
        # Create choropleth-style scatter map
        df_sorted = df.sort_values('need_index', ascending=False)
        
        fig = px.scatter_geo(
            df_sorted,
            lat='lat',
            lon='lon',
            hover_name='region',
            hover_data={
                'need_index': ':.3f',
                'population': ':,.0f',
                'unemployment_rate': ':.1f',
                'lat': False,
                'lon': False
            },
            size='population',
            color='need_index',
            color_continuous_scale='RdYlGn_r',
            size_max=40,
            title="Regional Need Index Distribution"
        )
        
        fig.update_geos(
            center=dict(lat=40, lon=-3.5),
            projection_scale=15,
            visible=False,
            showcountries=True,
            countrycolor="lightgray"
        )
        
        fig.update_layout(height=500, coloraxis_colorbar=dict(title="Need Index"))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🔝 Top 5 Priority Regions")
        
        top_5 = df.nlargest(5, 'need_index')[['region', 'need_index', 'population', 'data_quality']]
        
        for idx, row in top_5.iterrows():
            need_class = "high-need" if row['need_index'] > 0.6 else "medium-need" if row['need_index'] > 0.4 else "low-need"
            st.markdown(f"""
            <div class="metric-card">
                <strong>{row['region']}</strong><br>
                <span class="{need_class}">Need Index: {row['need_index']:.3f}</span><br>
                <small>Population: {row['population']:,.0f} | Data Quality: {row['data_quality']*100:.0f}%</small>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
    
    # Detailed rankings table
    st.markdown("---")
    st.subheader("📋 Complete Regional Rankings")
    
    display_df = df[['region', 'need_index', 'population', 'unemployment_rate', 
                     'income', 'digital_connectivity', 'data_quality']].copy()
    display_df['rank'] = display_df['need_index'].rank(ascending=False).astype(int)
    display_df = display_df.sort_values('rank')
    
    # Format columns
    display_df['need_index'] = display_df['need_index'].apply(lambda x: f"{x:.3f}")
    display_df['population'] = display_df['population'].apply(lambda x: f"{x:,.0f}")
    display_df['unemployment_rate'] = display_df['unemployment_rate'].apply(lambda x: f"{x:.1f}%")
    display_df['income'] = display_df['income'].apply(lambda x: f"€{x:,.0f}")
    display_df['digital_connectivity'] = display_df['digital_connectivity'].apply(lambda x: f"{x:.1f}%")
    display_df['data_quality'] = display_df['data_quality'].apply(lambda x: f"{x*100:.0f}%")
    
    display_df.columns = ['Region', 'Need Index', 'Population', 'Unemployment', 
                          'Avg Income', 'Digital Conn.', 'Data Quality', 'Rank']
    
    st.dataframe(
        display_df[['Rank', 'Region', 'Need Index', 'Population', 'Unemployment', 
                   'Avg Income', 'Digital Conn.', 'Data Quality']],
        use_container_width=True,
        hide_index=True
    )
    
    # Download button
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Full Dataset",
        data=csv,
        file_name="scsp_regional_data.csv",
        mime="text/csv"
    )

def show_regional_analysis(df):
    st.header("🗺️ Regional Deep Dive Analysis")
    
    # Region selector
    selected_region = st.selectbox("Select Region for Detailed Analysis", df['region'].tolist())
    
    region_data = df[df['region'] == selected_region].iloc[0]
    
    # Regional case card
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader(f"📋 Case Card: {selected_region}")
        
        # Need Index with confidence bands
        need_idx = region_data['need_index']
        p25, p50, p75 = get_funding_recommendation(need_idx, region_data['population'])
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>Need Index: <span class="{'high-need' if need_idx > 0.6 else 'medium-need' if need_idx > 0.4 else 'low-need'}">{need_idx:.3f}</span></h3>
            <p><strong>Funding Recommendation:</strong></p>
            <ul>
                <li>P25 (Lower Bound): €{p25:,.0f}</li>
                <li>P50 (Median): €{p50:,.0f}</li>
                <li>P75 (Upper Bound): €{p75:,.0f}</li>
            </ul>
            <p><strong>Data Quality Score:</strong> {region_data['data_quality']*100:.0f}%</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Key indicators
        st.markdown("#### 📊 Key Socioeconomic Indicators")
        
        indicators_col1, indicators_col2 = st.columns(2)
        
        with indicators_col1:
            st.metric("Average Income", f"€{region_data['income']:,.0f}")
            st.metric("Employment Rate", f"{region_data['employment_rate']:.1f}%")
            st.metric("Unemployment Rate", f"{region_data['unemployment_rate']:.1f}%")
            st.metric("Disability Prevalence", f"{region_data['disability_prevalence']:.1f}%")
            st.metric("Household Size", f"{region_data['household_size']:.2f}")
            st.metric("Immigration Rate", f"{region_data['immigration_rate']:.1f}%")
        
        with indicators_col2:
            st.metric("Population", f"{region_data['population']:,.0f}")
            st.metric("Population Density", f"{region_data['population_density']:.1f}/km²")
            st.metric("Physicians per 1000", f"{region_data['physicians_per_1000']:.2f}")
            st.metric("Schools per 10000", f"{region_data['schools_per_10000']:.1f}")
            st.metric("Transport Coverage", f"{region_data['transport_coverage']:.1f}%")
            st.metric("Digital Connectivity", f"{region_data['digital_connectivity']:.1f}%")
    
    with col2:
        st.subheader("🌍 Fair Region Comparables")
        st.markdown("**Top 3 Similar Nordic Welfare Systems:**")
        
        comparables = get_fair_region_comparables(region_data)
        for country, similarity in comparables:
            st.markdown(f"""
            <div class="metric-card">
                <strong>{country}</strong><br>
                <span style="color: #1f4788;">Similarity: {similarity:.2%}</span>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.subheader("🎯 Feature Importance")
        importance = get_feature_importance(region_data)
        
        fig = go.Figure(go.Bar(
            x=list(importance.values()),
            y=list(importance.keys()),
            orientation='h',
            marker=dict(color='#1f4788')
        ))
        fig.update_layout(
            title="Key Drivers of Need",
            xaxis_title="Importance",
            height=400,
            margin=dict(l=0, r=0, t=40, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Comparison with national average
    st.markdown("---")
    st.subheader("📊 Comparison with National Average")
    
    metrics_to_compare = ['income', 'unemployment_rate', 'digital_connectivity', 
                          'physicians_per_1000', 'transport_coverage']
    
    comparison_data = []
    for metric in metrics_to_compare:
        regional_value = region_data[metric]
        national_avg = df[metric].mean()
        comparison_data.append({
            'Metric': metric.replace('_', ' ').title(),
            'Regional': regional_value,
            'National Avg': national_avg,
            'Difference': ((regional_value - national_avg) / national_avg * 100)
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Regional',
        x=comparison_df['Metric'],
        y=comparison_df['Regional'],
        marker_color='#1f4788'
    ))
    
    fig.add_trace(go.Bar(
        name='National Avg',
        x=comparison_df['Metric'],
        y=comparison_df['National Avg'],
        marker_color='#7fb3d5'
    ))
    
    fig.update_layout(
        title=f"{selected_region} vs National Average",
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Human override option
    st.markdown("---")
    st.subheader("✍️ Human Oversight & Override")
    
    col1, col2 = st.columns(2)
    
    with col1:
        override = st.checkbox("Override Algorithm Recommendation")
        
        if override:
            reason = st.selectbox(
                "Override Reason",
                ["Recent Natural Disaster", "Factory Closure", "Migration Surge", 
                 "Data Quality Issues", "Local Emergency", "Other"]
            )
            
            custom_funding = st.number_input(
                "Custom Funding Amount (€)",
                min_value=0,
                value=int(p50),
                step=100000
            )
            
            notes = st.text_area("Additional Notes")
            
            if st.button("Submit Override"):
                add_to_audit_log(
                    action="Manual Override",
                    user="Policy Analyst",
                    details={
                        'region': selected_region,
                        'reason': reason,
                        'original_recommendation': f"€{p50:,.0f}",
                        'override_amount': f"€{custom_funding:,.0f}",
                        'notes': notes
                    }
                )
                st.success("Override recorded in audit log")
    
    with col2:
        st.info("""
        **Human Oversight Guidelines:**
        
        - Review algorithm recommendations carefully
        - Override only when necessary
        - Provide clear justification
        - All overrides are logged for transparency
        - Overrides subject to regulatory review
        """)

def show_scenario_planning(df):
    st.header("⚖️ Scenario Planning & What-If Analysis")
    
    st.info("Explore how changes in socioeconomic conditions affect Need Index and funding allocations")
    
    # Scenario selection
    scenario_type = st.selectbox(
        "Select Scenario Type",
        ["Custom Scenario", "Unemployment Shock", "Migration Surge", 
         "Economic Recovery", "Digital Infrastructure Investment"]
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Scenario Parameters")
        
        if scenario_type == "Custom Scenario":
            st.markdown("**Adjust Parameters:**")
            
            unemployment_change = st.slider(
                "Unemployment Rate Change (%)",
                min_value=-10.0,
                max_value=10.0,
                value=0.0,
                step=0.5
            )
            
            income_change = st.slider(
                "Average Income Change (%)",
                min_value=-20.0,
                max_value=20.0,
                value=0.0,
                step=1.0
            )
            
            digital_change = st.slider(
                "Digital Connectivity Change (%)",
                min_value=-10.0,
                max_value=30.0,
                value=0.0,
                step=1.0
            )
            
            immigration_change = st.slider(
                "Immigration Rate Change (%)",
                min_value=-5.0,
                max_value=15.0,
                value=0.0,
                step=0.5
            )
            
        elif scenario_type == "Unemployment Shock":
            st.info("**Scenario:** Economic downturn increases unemployment by 5%")
            unemployment_change = 5.0
            income_change = -10.0
            digital_change = 0.0
            immigration_change = -2.0
            
        elif scenario_type == "Migration Surge":
            st.info("**Scenario:** Significant immigration increases population pressure")
            unemployment_change = 2.0
            income_change = -5.0
            digital_change = 0.0
            immigration_change = 8.0
            
        elif scenario_type == "Economic Recovery":
            st.info("**Scenario:** Economic growth reduces unemployment and increases income")
            unemployment_change = -3.0
            income_change = 15.0
            digital_change = 5.0
            immigration_change = 0.0
            
        else:  # Digital Infrastructure Investment
            st.info("**Scenario:** Major investment in digital infrastructure")
            unemployment_change = -1.0
            income_change = 5.0
            digital_change = 25.0
            immigration_change = 0.0
        
        # Apply scenario button
        if st.button("🔍 Run Scenario Analysis", type="primary"):
            st.session_state.scenario_applied = True
            st.session_state.scenario_params = {
                'unemployment_change': unemployment_change,
                'income_change': income_change,
                'digital_change': digital_change,
                'immigration_change': immigration_change
            }
    
    with col2:
        st.subheader("📈 Impact Summary")
        
        if 'scenario_applied' in st.session_state and st.session_state.scenario_applied:
            params = st.session_state.scenario_params
            
            # Create scenario dataframe
            df_scenario = df.copy()
            df_scenario['unemployment_rate'] += params['unemployment_change']
            df_scenario['income'] *= (1 + params['income_change']/100)
            df_scenario['digital_connectivity'] += params['digital_change']
            df_scenario['immigration_rate'] += params['immigration_change']
            
            # Recalculate need index
            df_scenario = calculate_need_index(df_scenario, st.session_state.metric_weights)
            
            # Calculate changes
            need_change = (df_scenario['need_index'].mean() - df['need_index'].mean())
            affected_regions = len(df_scenario[df_scenario['need_index'] > 0.6]) - len(df[df['need_index'] > 0.6])
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.metric(
                    "Avg Need Index Change",
                    f"{need_change:+.3f}",
                    delta=f"{need_change/df['need_index'].mean()*100:+.1f}%"
                )
            
            with col_b:
                st.metric(
                    "Change in High-Need Regions",
                    f"{affected_regions:+d}",
                    delta="More regions need support" if affected_regions > 0 else "Fewer regions need support"
                )
            
            # Top affected regions
            st.markdown("**Most Affected Regions:**")
            
            impact_df = pd.DataFrame({
                'region': df['region'],
                'original_need': df['need_index'],
                'scenario_need': df_scenario['need_index'],
                'change': df_scenario['need_index'] - df['need_index']
            })
            
            top_affected = impact_df.nlargest(5, 'change')[['region', 'original_need', 'scenario_need', 'change']]
            
            for _, row in top_affected.iterrows():
                st.markdown(f"**{row['region']}**: {row['original_need']:.3f} → {row['scenario_need']:.3f} ({row['change']:+.3f})")
        
        else:
            st.info("Click 'Run Scenario Analysis' to see impact results")
    
    # Visualizations
    if 'scenario_applied' in st.session_state and st.session_state.scenario_applied:
        st.markdown("---")
        st.subheader("📊 Detailed Scenario Comparison")
        
        # Create comparison visualization
        df_scenario = df.copy()
        params = st.session_state.scenario_params
        df_scenario['unemployment_rate'] += params['unemployment_change']
        df_scenario['income'] *= (1 + params['income_change']/100)
        df_scenario['digital_connectivity'] += params['digital_change']
        df_scenario['immigration_rate'] += params['immigration_change']
        df_scenario = calculate_need_index(df_scenario, st.session_state.metric_weights)
        
        comparison_df = pd.DataFrame({
            'Region': df['region'],
            'Current Need Index': df['need_index'],
            'Scenario Need Index': df_scenario['need_index']
        })
        
        comparison_df = comparison_df.sort_values('Scenario Need Index', ascending=False)
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Current',
            x=comparison_df['Region'],
            y=comparison_df['Current Need Index'],
            marker_color='#7fb3d5'
        ))
        
        fig.add_trace(go.Bar(
            name='Scenario',
            x=comparison_df['Region'],
            y=comparison_df['Scenario Need Index'],
            marker_color='#1f4788'
        ))
        
        fig.update_layout(
            title="Need Index Comparison: Current vs Scenario",
            barmode='group',
            height=500,
            xaxis_tickangle=-45
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Export scenario results
        if st.button("📥 Export Scenario Results"):
            scenario_csv = comparison_df.to_csv(index=False)
            st.download_button(
                label="Download Scenario Analysis",
                data=scenario_csv,
                file_name=f"scenario_{scenario_type.lower().replace(' ', '_')}.csv",
                mime="text/csv"
            )

def show_model_insights(df):
    st.header("📈 Model Insights & Explainability")
    
    tab1, tab2, tab3 = st.tabs(["🎯 Feature Importance", "🤖 Model Performance", "🔍 Fairness Metrics"])
    
    with tab1:
        st.subheader("Feature Importance Analysis")
        st.markdown("Understanding which factors most influence the Need Index")
        
        # Global feature importance (simulated Random Forest)
        importance_data = {
            'Feature': [
                'Unemployment Rate', 'Average Income', 'Digital Connectivity',
                'Public Health Access', 'Education Access', 'Immigration Rate',
                'Transport Coverage', 'Disability Prevalence', 'Population Density',
                'KNN Similarity', 'Household Composition', 'Economic Contribution'
            ],
            'Importance': [0.18, 0.15, 0.12, 0.11, 0.10, 0.09, 0.08, 0.07, 0.06, 0.04, 0.03, 0.02]
        }
        
        importance_df = pd.DataFrame(importance_data)
        
        fig = px.bar(
            importance_df,
            x='Importance',
            y='Feature',
            orientation='h',
            title="Global Feature Importance (Random Forest)",
            color='Importance',
            color_continuous_scale='Blues'
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        # SHAP-style explanation
        st.markdown("#### 💡 Interpretability Notes")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **Top Contributing Factors:**
            
            1. **Unemployment Rate (18%)**: Strong indicator of economic distress and need for support
            2. **Average Income (15%)**: Lower income correlates with higher social aid requirements
            3. **Digital Connectivity (12%)**: Digital divide impacts access to services and opportunities
            """)
        
        with col2:
            st.markdown("""
            **Model Confidence:**
            
            - **High confidence**: Regions with complete data (>90% quality)
            - **Medium confidence**: Partial data availability (70-90% quality)
            - **Low confidence**: Significant data gaps (<70% quality)
            
            *Human review recommended for low-confidence regions*
            """)
    
    with tab2:
        st.subheader("Model Performance Metrics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Mean Absolute Error (MAE)", "€125K", delta="-5% vs baseline")
        
        with col2:
            st.metric("Root Mean Square Error (RMSE)", "€185K", delta="-3% vs baseline")
        
        with col3:
            st.metric("R² Score", "0.89", delta="+0.04 vs baseline")
        
        st.markdown("---")
        
        # Prediction accuracy visualization
        st.markdown("#### 📊 Prediction vs Actual Funding (Historical Validation)")
        
        # Simulate historical comparison
        historical_actual = np.random.uniform(50000, 500000, len(df))
        historical_predicted = historical_actual * np.random.uniform(0.85, 1.15, len(df))
        
        validation_df = pd.DataFrame({
            'Region': df['region'],
            'Actual': historical_actual,
            'Predicted': historical_predicted
        })
        
        fig = px.scatter(
            validation_df,
            x='Actual',
            y='Predicted',
            hover_data=['Region'],
            title="Model Prediction Accuracy",
            labels={'Actual': 'Actual Funding (€)', 'Predicted': 'Predicted Funding (€)'}
        )
        
        # Add perfect prediction line
        max_val = max(validation_df['Actual'].max(), validation_df['Predicted'].max())
        fig.add_trace(go.Scatter(
            x=[0, max_val],
            y=[0, max_val],
            mode='lines',
            name='Perfect Prediction',
            line=dict(color='red', dash='dash')
        ))
        
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        # Model versions and changelog
        st.markdown("#### 📝 Model Version History")
        
        versions_df = pd.DataFrame({
            'Version': ['v1.2.1', 'v1.2.0', 'v1.1.0', 'v1.0.0'],
            'Date': ['2024-11-15', '2024-10-01', '2024-08-15', '2024-06-01'],
            'Changes': [
                'Improved digital connectivity weighting',
                'Added immigration pressure factor',
                'Enhanced data quality scoring',
                'Initial production release'
            ],
            'Performance (R²)': [0.89, 0.87, 0.84, 0.81]
        })
        
        st.dataframe(versions_df, use_container_width=True, hide_index=True)
    
    with tab3:
        st.subheader("Fairness & Equity Metrics")
        
        # Calculate fairness metrics
        df_sorted = df.sort_values('need_index', ascending=False)
        top_30_percent = int(len(df) * 0.3)
        high_need_regions = df_sorted.head(top_30_percent)
        
        targeting_efficiency = high_need_regions['need_index'].sum() / df['need_index'].sum()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Targeting Efficiency",
                f"{targeting_efficiency*100:.1f}%",
                help="% of total need addressed by top 30% funded regions"
            )
        
        with col2:
            rural_regions = df[df['population_density'] < 50]
            urban_regions = df[df['population_density'] >= 50]
            rural_urban_gap = abs(rural_regions['need_index'].mean() - urban_regions['need_index'].mean())
            st.metric(
                "Rural-Urban Parity",
                f"{rural_urban_gap:.3f}",
                delta="Lower is better",
                help="Difference in need index between rural and urban regions"
            )
        
        with col3:
            coverage_rate = len(df[df['need_index'] > 0.4]) / len(df)
            st.metric(
                "Coverage Rate",
                f"{coverage_rate*100:.1f}%",
                help="% of regions receiving support"
            )
        
        st.markdown("---")
        
        # Bias detection
        st.markdown("#### 🔍 Bias Detection & Mitigation")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **Bias Monitoring:**
            
            - ✅ No correlation between immigration rate and funding penalties
            - ✅ Population size does not disproportionately affect per-capita allocation
            - ✅ Regional economic contribution balanced with need indicators
            - ⚠️ Slight urban bias detected - under monitoring
            """)
        
        with col2:
            st.markdown("""
            **Fairness Controls:**
            
            - Immigration treated as pressure indicator only
            - Disability prevalence positively weighted
            - Data quality weighting prevents incomplete data bias
            - Nordic benchmarking ensures international fairness standards
            """)
        
        # Demographic parity visualization
        st.markdown("#### 📊 Demographic Parity Analysis")
        
        # Simulate demographic groups
        demographic_groups = ['High Income', 'Medium Income', 'Low Income', 'High Immigration', 'Low Immigration']
        avg_need_by_group = np.random.uniform(0.3, 0.7, len(demographic_groups))
        
        fig = go.Figure(data=[
            go.Bar(
                x=demographic_groups,
                y=avg_need_by_group,
                marker_color='#1f4788'
            )
        ])
        
        fig.update_layout(
            title="Average Need Index by Demographic Category",
            yaxis_title="Average Need Index",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Sensitivity analysis
        st.markdown("#### 🔄 Sensitivity Analysis")
        st.info("Testing model stability under ±10% weight variations")
        
        sensitivity_data = {
            'Metric': ['Unemployment', 'Income', 'Digital', 'Immigration', 'Education'],
            'Baseline': [0.55, 0.52, 0.58, 0.51, 0.54],
            '-10% Weight': [0.53, 0.51, 0.56, 0.51, 0.53],
            '+10% Weight': [0.57, 0.53, 0.60, 0.52, 0.55]
        }
        
        sensitivity_df = pd.DataFrame(sensitivity_data)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=sensitivity_df['Metric'],
            y=sensitivity_df['Baseline'],
            mode='lines+markers',
            name='Baseline',
            line=dict(color='#1f4788', width=3)
        ))
        
        fig.add_trace(go.Scatter(
            x=sensitivity_df['Metric'],
            y=sensitivity_df['-10% Weight'],
            mode='lines+markers',
            name='-10% Weight',
            line=dict(color='#7fb3d5', dash='dash')
        ))
        
        fig.add_trace(go.Scatter(
            x=sensitivity_df['Metric'],
            y=sensitivity_df['+10% Weight'],
            mode='lines+markers',
            name='+10% Weight',
            line=dict(color='#7fb3d5', dash='dot')
        ))
        
        fig.update_layout(
            title="Model Stability Under Weight Variations",
            yaxis_title="Average Need Index",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_audit_log():
    st.header("📋 Audit Log & Transparency Report")
    
    st.info("All system actions, parameter changes, and human overrides are logged for regulatory compliance and public accountability")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_action = st.multiselect(
            "Filter by Action Type",
            ["All Actions", "Manual Override", "Weight Adjustment", "Data Refresh", "Export"],
            default=["All Actions"]
        )
    
    with col2:
        date_range = st.date_input(
            "Date Range",
            value=(datetime.now().date(), datetime.now().date())
        )
    
    with col3:
        filter_user = st.selectbox(
            "Filter by User",
            ["All Users", "Policy Analyst", "Regional Admin", "System Admin"]
        )
    
    # Display audit log
    if len(st.session_state.audit_log) > 0:
        st.markdown("### Recent Activity")
        
        for entry in reversed(st.session_state.audit_log[-20:]):  # Show last 20 entries
            with st.expander(f"🕐 {entry['timestamp']} - {entry['action']} by {entry['user']}"):
                st.json(entry['details'])
    else:
        st.info("No audit entries yet. Actions will be logged here as they occur.")
    
    # Sample audit entries for demonstration
    st.markdown("---")
    st.markdown("### 📊 Audit Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Actions", len(st.session_state.audit_log))
    
    with col2:
        st.metric("Manual Overrides", 
                 len([e for e in st.session_state.audit_log if e['action'] == 'Manual Override']))
    
    with col3:
        st.metric("Weight Adjustments", 
                 len([e for e in st.session_state.audit_log if e['action'] == 'Weight Adjustment']))
    
    with col4:
        st.metric("Data Refreshes", 
                 len([e for e in st.session_state.audit_log if e['action'] == 'Data Refresh']))
    
    # Export audit log
    st.markdown("---")
    if st.button("📥 Export Complete Audit Log"):
        if len(st.session_state.audit_log) > 0:
            audit_json = json.dumps(st.session_state.audit_log, indent=2)
            st.download_button(
                label="Download Audit Log (JSON)",
                data=audit_json,
                file_name=f"audit_log_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
        else:
            st.warning("No audit entries to export")
    
    # Transparency notice
    st.markdown("---")
    st.success("""
    **🔒 Transparency & Accountability Notice**
    
    This audit log is maintained in compliance with:
    - EU AI Act (High-Risk AI System Requirements)
    - Spanish Data Protection Agency (AEPD) Guidelines
    - Spain's Digital Strategy 2026
    
    All entries are immutable and available for regulatory review.
    Public summaries are published quarterly for citizen oversight.
    """)

def show_settings():
    st.header("⚙️ System Settings & Configuration")
    
    tab1, tab2, tab3 = st.tabs(["🎚️ Metric Weights", "📊 Data Sources", "👥 User Management"])
    
    with tab1:
        st.subheader("Adjust Metric Weights for Need Index Calculation")
        
        st.warning("⚠️ Changing weights will affect all regional rankings. Changes are logged in the audit trail.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Economic Indicators")
            
            income_weight = st.slider(
                "Income Level",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['income'],
                step=0.1,
                help="Weight for household income disparity"
            )
            
            employment_weight = st.slider(
                "Employment/Unemployment",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['employment'],
                step=0.1,
                help="Weight for employment rate and unemployment"
            )
            
            gdp_weight = st.slider(
                "Economic Contribution",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['economic_contribution'],
                step=0.1,
                help="Weight for regional GDP contribution"
            )
            
            st.markdown("#### Social Indicators")
            
            disability_weight = st.slider(
                "Disability Prevalence",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['disability'],
                step=0.1,
                help="Weight for disability and dependency rates"
            )
            
            household_weight = st.slider(
                "Household Composition",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['household_composition'],
                step=0.1,
                help="Weight for household size and structure"
            )
            
            immigration_weight = st.slider(
                "Immigration Pressure",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['immigration'],
                step=0.1,
                help="Weight for recent immigration (as service demand indicator)"
            )
        
        with col2:
            st.markdown("#### Infrastructure & Access")
            
            public_access_weight = st.slider(
                "Public Health Access",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['public_access'],
                step=0.1,
                help="Weight for healthcare facility access"
            )
            
            education_weight = st.slider(
                "Education Access",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['education_access'],
                step=0.1,
                help="Weight for school availability"
            )
            
            transport_weight = st.slider(
                "Transport Coverage",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['transport'],
                step=0.1,
                help="Weight for public transport availability"
            )
            
            digital_weight = st.slider(
                "Digital Connectivity",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['digital_connectivity'],
                step=0.1,
                help="Weight for internet and digital infrastructure"
            )
            
            st.markdown("#### Comparative Indicators")
            
            density_weight = st.slider(
                "Population Density",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['population_density'],
                step=0.1,
                help="Weight for rural vs urban considerations"
            )
            
            knn_weight = st.slider(
                "Nordic Similarity Index",
                min_value=0.0,
                max_value=2.0,
                value=st.session_state.metric_weights['knn_similarity'],
                step=0.1,
                help="Weight for similarity to Nordic welfare benchmarks"
            )
        
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Save Weights", type="primary"):
                old_weights = st.session_state.metric_weights.copy()
                
                st.session_state.metric_weights = {
                    'income': income_weight,
                    'employment': employment_weight,
                    'disability': disability_weight,
                    'household_composition': household_weight,
                    'population_density': density_weight,
                    'public_access': public_access_weight,
                    'education_access': education_weight,
                    'transport': transport_weight,
                    'digital_connectivity': digital_weight,
                    'immigration': immigration_weight,
                    'knn_similarity': knn_weight,
                    'economic_contribution': gdp_weight
                }
                
                add_to_audit_log(
                    action="Weight Adjustment",
                    user="Policy Analyst",
                    details={
                        'old_weights': old_weights,
                        'new_weights': st.session_state.metric_weights
                    }
                )
                
                st.success("✅ Weights saved successfully! Rankings will be recalculated.")
                st.rerun()
        
        with col2:
            if st.button("🔄 Reset to Defaults"):
                st.session_state.metric_weights = {
                    'income': 1.0,
                    'employment': 1.0,
                    'disability': 0.8,
                    'household_composition': 0.6,
                    'population_density': 0.5,
                    'public_access': 0.9,
                    'education_access': 0.8,
                    'transport': 0.7,
                    'digital_connectivity': 0.7,
                    'immigration': 0.6,
                    'knn_similarity': 0.5,
                    'economic_contribution': 0.4
                }
                st.success("Weights reset to defaults")
                st.rerun()
        
        with col3:
            current_weights_json = json.dumps(st.session_state.metric_weights, indent=2)
            st.download_button(
                label="📥 Export Weights",
                data=current_weights_json,
                file_name="metric_weights.json",
                mime="application/json"
            )
    
    with tab2:
        st.subheader("Data Source Configuration")
        
        st.markdown("#### 📚 Connected Data Sources")
        
        sources = [
            {
                'name': 'Instituto Nacional de Estadística (INE)',
                'status': 'Active',
                'last_sync': '2024-11-15 09:30',
                'quality': '98%',
                'url': 'https://www.ine.es'
            },
            {
                'name': 'SEPE (Employment Services)',
                'status': 'Active',
                'last_sync': '2024-11-15 08:45',
                'quality': '95%',
                'url': 'https://www.sepe.es'
            },
            {
                'name': 'Ministerio de Inclusión',
                'status': 'Active',
                'last_sync': '2024-11-14 16:20',
                'quality': '92%',
                'url': 'https://www.inclusion.gob.es'
            },
            {
                'name': 'Regional Open Data Portals',
                'status': 'Partial',
                'last_sync': '2024-11-13 11:15',
                'quality': '78%',
                'url': 'Multiple sources'
            }
        ]
        
        for source in sources:
            status_color = "🟢" if source['status'] == 'Active' else "🟡"
            st.markdown(f"""
            <div class="metric-card">
                <strong>{status_color} {source['name']}</strong><br>
                <small>
                Status: {source['status']} | 
                Last Sync: {source['last_sync']} | 
                Quality: {source['quality']}
                </small>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Sync All Data Sources"):
                with st.spinner("Synchronizing data sources..."):
                    add_to_audit_log(
                        action="Data Refresh",
                        user="System Admin",
                        details={'sources': 'all', 'timestamp': datetime.now().isoformat()}
                    )
                    st.success("All data sources synchronized successfully")
        
        with col2:
            st.info("**Next Scheduled Sync:** 2024-11-18 00:00")
    
    with tab3:
        st.subheader("User Access & Permissions")
        
        st.markdown("#### 👥 Active Users")
        
        users = [
            {'name': 'Policy Analyst', 'role': 'Ministry of Social Rights', 'access': 'Full', 'last_login': '2024-11-15 10:30'},
            {'name': 'Regional Admin (Andalucía)', 'role': 'Regional Welfare Department', 'access': 'Regional', 'last_login': '2024-11-15 09:15'},
            {'name': 'Regional Admin (País Vasco)', 'role': 'Regional Welfare Department', 'access': 'Regional', 'last_login': '2024-11-14 15:45'},
            {'name': 'Audit Inspector', 'role': 'AEPD', 'access': 'Read-Only', 'last_login': '2024-11-13 14:20'},
            {'name': 'System Admin', 'role': 'Technical Operations', 'access': 'Full', 'last_login': '2024-11-15 08:00'}
        ]
        
        users_df = pd.DataFrame(users)
        st.dataframe(users_df, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        st.markdown("#### 🔐 Access Level Definitions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **Full Access:**
            - View all data
            - Adjust weights
            - Override recommendations
            - Export data
            """)
        
        with col2:
            st.markdown("""
            **Regional Access:**
            - View regional data
            - Submit data updates
            - Request overrides
            - View audit log
            """)
        
        with col3:
            st.markdown("""
            **Read-Only:**
            - View dashboards
            - View audit log
            - Export reports
            - No modifications
            """)

if __name__ == "__main__":
    main()
