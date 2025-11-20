# 🚀 Quick Start Guide - Smart Citizen Support Portal

## Get Up and Running in 3 Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Streamlit (web framework)
- Pandas (data manipulation)
- NumPy (numerical computing)
- Plotly (interactive visualizations)

### Step 2: Run the Application

```bash
streamlit run scsp_app.py
```

The dashboard will automatically open in your browser at `http://localhost:8501`

### Step 3: Explore the Dashboard

Navigate through the 6 main sections using the sidebar:

1. **📊 Dashboard** - Start here for national overview
2. **🗺️ Regional Analysis** - Deep dive into specific regions
3. **⚖️ Scenario Planning** - Test what-if scenarios
4. **📈 Model Insights** - Explore ML model performance
5. **📋 Audit Log** - Review all system actions
6. **⚙️ Settings** - Configure weights and preferences

## 🎯 Try These First

### View National Rankings
1. Start on the Dashboard page
2. Scroll to see the map and top 5 priority regions
3. Download the full dataset using the button at the bottom

### Analyze a Region
1. Go to "Regional Analysis"
2. Select "Andalucía" from the dropdown
3. Review the case card, funding recommendations, and feature importance
4. Try overriding a recommendation to see audit logging in action

### Run a Scenario
1. Navigate to "Scenario Planning"
2. Select "Unemployment Shock" scenario
3. Click "Run Scenario Analysis"
4. See how the Need Index changes across regions

### Adjust Metric Weights
1. Go to "Settings" → "Metric Weights" tab
2. Increase the "Digital Connectivity" weight to 1.5
3. Click "Save Weights"
4. Go back to Dashboard to see updated rankings

## 📊 Understanding the Need Index

The Need Index (0-1 scale) is calculated from 12 weighted indicators:

- **High Need (>0.6)**: Red - Priority for immediate support
- **Medium Need (0.4-0.6)**: Orange - Moderate support needed
- **Low Need (<0.4)**: Green - Relatively stable

## 🔍 Key Features to Explore

### Interactive Map
- Hover over regions to see details
- Bubble size = population
- Color = Need Index level

### Regional Case Cards
- Need Index with confidence intervals
- Funding recommendations (P25, P50, P75)
- Fair region comparables (Nordic countries)
- Data quality scores

### Scenario Analysis
- Pre-configured economic scenarios
- Custom parameter adjustment
- Side-by-side comparison visualizations
- Export results for reporting

### Model Explainability
- Feature importance rankings
- Performance metrics (MAE, RMSE, R²)
- Fairness and bias monitoring
- Sensitivity analysis

### Audit Trail
- Every action is logged
- Filter by type, date, user
- Export for compliance
- Transparent decision-making

## 💡 Pro Tips

1. **Use Caching**: The "Refresh Data" button clears the cache - only use when needed
2. **Export Everything**: All tables and charts can be exported for reports
3. **Document Overrides**: Always provide detailed notes when overriding algorithm recommendations
4. **Test Scenarios**: Use scenario planning before making policy decisions
5. **Monitor Fairness**: Regularly check the fairness metrics in Model Insights

## 🐛 Troubleshooting

### Port Already in Use
```bash
streamlit run scsp_app.py --server.port 8502
```

### Dependencies Not Installing
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Dashboard Not Loading
- Check that all files are in the same directory
- Ensure Python 3.8+ is installed
- Try clearing browser cache

## 📚 Next Steps

- Read the full README.md for detailed documentation
- Explore all 6 dashboard sections
- Test different scenarios and weight configurations
- Review the audit log after making changes
- Check Model Insights for methodology details

## 🎓 Learning Resources

### Understanding the Metrics
- **Income**: Lower income = higher need
- **Unemployment**: Higher unemployment = higher need
- **Digital Connectivity**: Lower connectivity = higher need
- **Population Density**: Lower density (rural) = higher need
- **Immigration Rate**: Higher as service demand indicator

### Model Types
- **KNN**: Finds similar Nordic welfare systems for benchmarking
- **Random Forest**: Identifies which factors matter most
- **DNN**: Predicts funding amounts with confidence intervals

### Compliance
- **EU AI Act**: High-risk AI requirements
- **AEPD**: Spanish data protection compliance
- **Human Oversight**: All decisions require human validation

## 🚀 Ready to Go!

You're all set! Start with the Dashboard to get familiar with the interface, then explore the other sections. The SCSP is designed to be intuitive - hover over elements for tooltips and additional information.

**Happy exploring! 🏛️**
