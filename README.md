# Smart Citizen Support Portal (SCSP)

## 🏛️ AI-Assisted Decision System for Fair and Transparent Social Aid Allocation

The Smart Citizen Support Portal is a comprehensive Streamlit dashboard designed to help Spanish authorities allocate social aid more equitably across autonomous communities using data-driven insights and machine learning.

## 📋 Features

### 1. **National Overview Dashboard**
- Interactive map visualization of Need Index across Spain's autonomous communities
- Key performance indicators (KPIs) including average Need Index, high-need regions, and data quality
- Complete regional rankings with detailed metrics
- Export functionality for data analysis

### 2. **Regional Deep Dive Analysis**
- Detailed case cards for each region with Need Index scores
- DNN-powered funding recommendations with confidence intervals (P25, P50, P75)
- Fair region comparables using KNN to Nordic welfare systems
- Feature importance analysis showing key drivers of need
- Comparison with national averages
- Human oversight and override capabilities with audit logging

### 3. **Scenario Planning & What-If Analysis**
- Pre-configured scenarios:
  - Unemployment Shock
  - Migration Surge
  - Economic Recovery
  - Digital Infrastructure Investment
- Custom scenario builder with adjustable parameters
- Real-time impact visualization
- Export scenario analysis results

### 4. **Model Insights & Explainability**
- **Feature Importance**: Random Forest-based analysis of key indicators
- **Model Performance**: MAE, RMSE, R² metrics with historical validation
- **Fairness Metrics**: 
  - Targeting efficiency
  - Rural-urban parity
  - Coverage rates
  - Bias detection and mitigation
  - Demographic parity analysis
  - Sensitivity analysis

### 5. **Audit Log & Transparency**
- Comprehensive logging of all system actions
- Filter by action type, date range, and user
- Audit statistics dashboard
- Export complete audit trail (JSON)
- EU AI Act and AEPD compliance features

### 6. **System Settings**
- **Metric Weights Configuration**: Adjust weights for 12 core indicators
  - Economic indicators (income, employment, GDP contribution)
  - Social indicators (disability, household composition, immigration)
  - Infrastructure indicators (health, education, transport, digital)
  - Comparative indicators (population density, Nordic similarity)
- **Data Source Management**: Monitor and sync external data sources
- **User Management**: Role-based access control (Full, Regional, Read-Only)

## 🎯 Core Metrics (12 KPIs)

1. Household income and earners per household
2. Employment and unemployment rates
3. Disability and dependency prevalence
4. Household composition
5. Population size and density
6. Public health access (facilities, physicians per capita)
7. Public education access
8. Public transport and mobility
9. Digital connectivity
10. Immigration (as service demand indicator)
11. KNN similarity to Nordic countries
12. Economic contribution by autonomous community

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or download the repository**

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
streamlit run scsp_app.py
```

4. **Access the dashboard**
   - The app will automatically open in your default browser
   - Or navigate to: `http://localhost:8501`

## 📖 Usage Guide

### Navigation

The dashboard features six main sections accessible via the sidebar:

1. **📊 Dashboard**: National overview with rankings and visualizations
2. **🗺️ Regional Analysis**: Deep dive into individual regions
3. **⚖️ Scenario Planning**: Test what-if scenarios
4. **📈 Model Insights**: Explore model performance and explainability
5. **📋 Audit Log**: Review system actions and changes
6. **⚙️ Settings**: Configure weights, data sources, and users

### Key Workflows

#### Analyzing a Region
1. Navigate to "Regional Analysis"
2. Select a region from the dropdown
3. Review the case card with Need Index and funding recommendations
4. Check fair region comparables and feature importance
5. Compare with national averages
6. Override recommendation if needed (with justification)

#### Running Scenarios
1. Navigate to "Scenario Planning"
2. Choose a pre-configured scenario or create custom parameters
3. Click "Run Scenario Analysis"
4. Review impact summary and affected regions
5. Export results for reporting

#### Adjusting Metric Weights
1. Navigate to "Settings" → "Metric Weights"
2. Adjust sliders for each indicator
3. Click "Save Weights" (action is logged)
4. Dashboard recalculates with new weights

#### Reviewing Audit Trail
1. Navigate to "Audit Log"
2. Filter by action type, date, or user
3. Expand entries to see detailed information
4. Export complete log for compliance reporting

## 🔒 Compliance & Governance

The SCSP is designed to comply with:
- **EU AI Act**: High-risk AI system requirements
- **Spanish Data Protection Agency (AEPD)**: GDPR compliance
- **Spain's Digital Strategy 2026**: Digital transformation goals

### Key Features for Compliance

- ✅ Full audit logging with immutable records
- ✅ Human oversight checkpoints with override capabilities
- ✅ Explainability through feature importance and SHAP values
- ✅ Fairness testing and bias monitoring
- ✅ Data quality scoring and uncertainty quantification
- ✅ Privacy by design (no individual-level data)
- ✅ Transparency reports for public accountability

## 👥 User Roles

### Full Access (Ministry of Social Rights)
- View all data and dashboards
- Adjust metric weights
- Override algorithm recommendations
- Export all data and reports
- Access complete audit log

### Regional Access (Autonomous Community Admins)
- View regional data and rankings
- Submit data updates
- Request recommendation overrides
- Access regional audit logs

### Read-Only Access (Regulatory Bodies)
- View all dashboards and visualizations
- Access audit logs
- Export reports
- No modification capabilities

## 📊 Data Sources (Simulated)

The prototype uses mock data for demonstration. In production, data would be integrated from:

- **Instituto Nacional de Estadística (INE)**: Official statistics
- **SEPE**: Employment services data
- **Ministerio de Inclusión**: Social welfare data
- **Regional Open Data Portals**: Community-specific metrics

## 🛠️ Technical Architecture

### Frontend
- **Streamlit**: Interactive web application framework
- **Plotly**: Advanced visualizations and charts
- **Pandas**: Data manipulation and analysis

### ML Models (Simulated in Prototype)
- **K-Nearest Neighbors (KNN)**: Fair region comparison to Nordic countries
- **Random Forest**: Feature importance for explainability
- **Deep Neural Network (DNN)**: Funding recommendation with confidence intervals

### Data Flow
1. Load regional data (cached for performance)
2. Calculate Need Index using weighted metrics
3. Generate ML model insights
4. Render interactive visualizations
5. Log all user actions for audit trail

## 📈 Future Enhancements

### Phase II - Production Deployment
- Integration with real data sources (INE, SEPE, etc.)
- Automated quarterly data updates
- Real ML model implementation (KNN, Random Forest, DNN)
- Advanced authentication and role management
- API for programmatic access

### Phase III - Domain Expansion
- Housing aid module
- Family subsidies calculator
- Disability support planning
- Regional economic development tracking

### Phase IV - Continuous Monitoring
- Model drift detection
- Automated retraining protocols
- Advanced bias audits
- Real-time data quality monitoring
- Public transparency portal

## 🤝 Contributors

**Group G - ESADE Public Administration Project**

- **Chief Data Officers (CDOs)**: Adam Aqasbi, Carolina Kogan
- **Legal & Compliance Leads (CCOs)**: Lucas Escayola, Lucía Tortajada
- **Chief Innovation Officers (CIBIOs)**: Samad Ahuja, Sander Rannik

## 📄 License

This project is developed for academic purposes as part of the ESADE Public Administration coursework.

## 📞 Support

For questions or issues:
- Review the in-app help tooltips
- Check the Model Insights section for methodology details
- Consult the Audit Log for historical actions
- Contact project team for additional support

## 🎯 Project Goals

The SCSP aims to:
1. **Transform welfare distribution** from politically contested to evidence-driven
2. **Promote transparency** through explainable AI and public accountability
3. **Ensure fairness** via bias monitoring and demographic parity checks
4. **Enable participation** by providing policymakers with interactive tools
5. **Maintain oversight** through comprehensive audit trails and human checkpoints

---

**Version**: 1.0.0 (Prototype)  
**Last Updated**: November 2024  
**Status**: Concept/Pilot Stage
