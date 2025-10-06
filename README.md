# 🌍 Global Climate Events and Economic Impact

A comprehensive data science project analyzing global climate events from 2020-2025, featuring exploratory data analysis, interactive visualizations, and an enterprise-grade climate intelligence dashboard.

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Dataset](#-dataset)
- [Getting Started](#-getting-started)
- [Climate Intelligence Platform](#-climate-intelligence-platform)
- [Data Analysis](#-data-analysis)
- [Visualizations](#-visualizations)
- [Contributing](#-contributing)
- [License](#-license)

## 🌟 Overview

This project provides a comprehensive analysis of global climate events and their economic and humanitarian impacts. It combines rigorous data analysis with an interactive web dashboard to help researchers, policymakers, and stakeholders understand climate event patterns and their consequences.

**Key Focus Areas:**
- 🌪️ Climate event patterns and distribution
- 👥 Human impact analysis (casualties, affected populations)
- 💰 Economic damage assessment
- 🏗️ Infrastructure vulnerability
- 🌐 International aid and response effectiveness
- 📊 Geographic and temporal trend analysis

## ✨ Features

### 📊 Data Analysis & Notebooks
- **Exploratory Data Analysis (EDA)**: Comprehensive statistical analysis and correlation studies
- **Data Preparation**: Data cleaning, feature engineering, and preprocessing pipelines
- **Jupyter Notebooks**: Interactive analysis with rich visualizations

### 🎯 Climate Intelligence Platform
- **Executive Dashboard**: Real-time KPIs and strategic insights
- **Advanced Analytics**: Country risk analysis, temporal patterns, and regional comparisons
- **Geographic Maps**: Interactive geospatial analysis with clustering
- **Cluster Analysis**: Machine learning-powered pattern recognition
- **Data Explorer**: Interactive filtering and visualization tools
- **Reports & Export**: Automated report generation in multiple formats

### 📈 Insights & Analytics
- Event type distribution and frequency analysis
- Severity-casualty correlation patterns
- Economic impact drivers and non-linear relationships
- Infrastructure damage assessment
- Response time effectiveness analysis
- International aid patterns

## 🏗️ Project Structure

```
global-climate-events-and-economic-impact/
├── data/                                    # Climate event datasets
│   ├── climate_events_prepared.csv         # Processed dataset
│   └── global_climate_events_economic_impact_2020_2025.csv
├── notebooks/                               # Jupyter notebooks
│   ├── eda.ipynb                           # Exploratory Data Analysis
│   └── prep.ipynb                          # Data preparation
├── panel/                                   # Climate Intelligence Platform
│   ├── src/                                # Source code
│   │   ├── core/                           # Core components
│   │   ├── models/                         # Data models
│   │   ├── services/                       # Business logic
│   │   ├── ui/                             # User interface
│   │   └── utils/                          # Utilities
│   ├── config/                             # Configuration files
│   ├── app.py                              # Streamlit application
│   ├── main.py                             # Main application class
│   ├── requirements.txt                    # Dependencies
│   └── README.md                           # Platform documentation
├── img/                                     # Visualizations and plots
└── README.md                                # This file
```

## 📊 Dataset

The project analyzes **3,000 climate events** across **51 countries** from **2020-2025**.

### Event Types Covered:
- 🌊 Floods
- 🌪️ Hurricanes/Cyclones
- 🌡️ Heatwaves
- ❄️ Cold Waves
- 🌾 Droughts
- 🔥 Wildfires
- ⚡ Storms
- 🌋 Volcanic activity
- 🌊 Tsunamis
- 🌍 Earthquakes

### Data Features:
- **Temporal**: Date, year, month, duration
- **Geographic**: Country, latitude, longitude
- **Impact Metrics**: 
  - Affected population
  - Deaths and injuries
  - Economic impact (millions USD)
  - Infrastructure damage scores
- **Response Metrics**:
  - Response time (hours)
  - International aid (millions USD)
- **Risk Indicators**:
  - Severity levels (1-10)
  - Total casualties
  - Impact per capita
  - Aid percentage

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/demstalferez/global-climate-events-and-economic-impact.git
   cd global-climate-events-and-economic-impact
   ```

2. **Install dependencies**:
   ```bash
   cd panel
   pip install -r requirements.txt
   ```

3. **Run the Climate Intelligence Platform**:
   ```bash
   streamlit run app.py
   ```

   The dashboard will be available at `http://localhost:8501`

### Exploring the Notebooks

1. Navigate to the notebooks directory:
   ```bash
   cd notebooks
   ```

2. Launch Jupyter:
   ```bash
   jupyter notebook
   ```

3. Open `eda.ipynb` for exploratory data analysis or `prep.ipynb` for data preparation

## 🎨 Climate Intelligence Platform

The Climate Intelligence Platform is a professional-grade Streamlit application that provides:

### Pages & Features

1. **🏠 Executive Dashboard**
   - Global overview with key metrics
   - Real-time KPIs (events, casualties, economic impact)
   - Event distribution visualizations
   - Temporal trends

2. **📊 Advanced Analytics**
   - Country risk analysis
   - Regional comparisons
   - Temporal patterns (monthly, seasonal, yearly)
   - High-risk identification

3. **🗺️ Geographic Maps**
   - Interactive global event mapping
   - Geographic density analysis
   - Cluster identification
   - OpenStreetMap integration

4. **🔬 Cluster Analysis**
   - Machine learning-powered clustering
   - Pattern recognition
   - PCA visualization
   - Strategic insights

5. **🔍 Data Explorer**
   - Interactive filtering
   - Statistical summaries
   - Data quality metrics
   - Quick visualizations

6. **📄 Reports & Export**
   - Executive summaries
   - Country analysis reports
   - Risk assessments
   - Multiple export formats (CSV, JSON, Excel)

### Configuration

The platform uses YAML-based configuration (`panel/config/app_config.yaml`):

```yaml
app:
  name: "Climate Intelligence Platform"
  version: "3.0.0"
  page_title: "Climate Intelligence Platform"
  page_icon: "🌍"
  layout: "wide"

data:
  source_file: "../data/climate_events_prepared.csv"
  cache_enabled: true
  cache_ttl: 3600

logging:
  level: "INFO"
  file: "logs/app.log"
```

For detailed platform documentation, see [panel/README.md](panel/README.md)

## 📈 Data Analysis

The project includes comprehensive exploratory data analysis covering:

### Correlation Analysis
- **Strong Positive Correlations**:
  - Severity ↔ Casualties (0.94 Spearman)
  - Injuries ↔ Total Casualties (0.99)
  - Infrastructure Damage ↔ Severity (0.71)
  
- **Non-Linear Relationships**:
  - Duration ↔ Economic Impact (0.62 Spearman, 0.17 Pearson)
  - Severity ↔ Impact per Capita (0.79 Spearman, 0.32 Pearson)

### Key Insights
1. **Human Impact Cascade**: Severity → Injuries → Total Casualties
2. **Economic Impact Drivers**: Event duration has non-linear relationship with costs
3. **Infrastructure Vulnerability**: Strong predictor of both casualties and economic damage
4. **Response Effectiveness**: Response time shows minimal correlation with outcomes
5. **Geographic Distribution**: Events affect all regions similarly

### Statistical Methods
- Pearson and Spearman correlation analysis
- Distribution analysis (boxplots, histograms)
- Temporal trend analysis
- Categorical analysis by event type and country
- Risk stratification

## 📊 Visualizations

The project includes rich visualizations:

- 📈 **Time Series**: Temporal trends and patterns
- 🗺️ **Geographic Maps**: Global event distribution
- 📊 **Box Plots**: Distribution and outlier analysis
- 🔥 **Heatmaps**: Correlation matrices
- 📉 **Scatter Plots**: Relationship analysis
- 🥧 **Pie Charts**: Category distributions
- 📊 **Bar Charts**: Comparative analysis
- 🎯 **3D Plots**: Cluster visualization

Sample visualizations are available in the `img/` directory.

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes**: Follow the existing code style and structure
4. **Test your changes**: Ensure all tests pass
5. **Commit your changes**: `git commit -m 'Add some feature'`
6. **Push to the branch**: `git push origin feature/your-feature-name`
7. **Open a Pull Request**

### Areas for Contribution
- 📊 Additional analysis notebooks
- 🎨 New visualizations
- 🔍 Enhanced analytics features
- 🌐 Additional data sources
- 📝 Documentation improvements
- 🐛 Bug fixes

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Data sources: Climate event databases and international disaster reporting agencies
- Built with: Python, Pandas, Plotly, Streamlit, scikit-learn
- Visualization tools: Matplotlib, Seaborn, Plotly

## 📞 Contact & Support

For questions, suggestions, or support:
- Open an issue on GitHub
- Check the [panel/README.md](panel/README.md) for platform-specific documentation
- Review the analysis notebooks for methodology details

---

**Global Climate Events and Economic Impact Analysis**  
*Data-driven insights for climate resilience and disaster preparedness*

🌍 Understanding the past to prepare for the future
