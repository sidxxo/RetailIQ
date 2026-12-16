# RetailIQ — AI-Powered Retail Business Intelligence

An end-to-end retail analytics and machine learning platform that transforms transactional data into actionable business insights through predictive analytics, customer intelligence and automated executive reporting.

## Business Overview

RetailIQ helps businesses understand sales performance, identify valuable customers, forecast revenue, discover cross-selling opportunities and detect unusual transactions.

## Project Highlights

| Business Metric | Result |
|---|---:|
| Transaction Records | 524,878 |
| Unique Orders | 19,960 |
| Customers | 4,338 |
| Products | 3,922 |
| Total Revenue | £10,642,110.80 |
| Flagged Orders | 400 |
| Anomaly Rate | 2.00% |
| Best Forecasting Model | Random Forest |
| Forecasting R² | 0.60 |
| Baseline Improvement | 4.79% |
| Dataset Compression | 86.7% |

## Core Features

## Dashboard Preview

### Executive Overview
![Executive Overview](assets/screenshots/executive_overview.png)

### Sales Analytics
![Sales Analytics](assets/screenshots/sales_analytics.png)

### Customer Intelligence
![Customer Intelligence](assets/screenshots/customer_intelligence.png)

### Sales Forecasting
![Sales Forecasting](assets/screenshots/sales_forecasting.png)

### Product Recommendations
![Product Recommendations](assets/screenshots/product_recommendations.png)

### Anomaly Detection
![Anomaly Detection](assets/screenshots/anomaly_detection.png)

### Model Performance
![Model Performance](assets/screenshots/model_performance.png)

### 1. Executive Overview
- Business KPI monitoring
- Automated business insights
- Strategic business recommendations
- Downloadable executive PDF reports

### 2. Sales Analytics
- Daily revenue trends
- Geographic revenue analysis
- Product performance analysis
- Interactive dashboard filters

### 3. Customer Intelligence
- RFM analysis
- K-Means clustering
- Principal Component Analysis
- Customer segmentation and retention insights

### 4. Sales Forecasting
- Random Forest
- XGBoost
- Artificial Neural Networks
- LSTM
- GRU
- Model performance comparison

### 5. Product Recommendations
- Market basket analysis
- Association rules
- Cross-selling opportunities
- Support, confidence and lift analysis

### 6. Anomaly Detection
- Isolation Forest
- Order-level anomaly detection
- Revenue exposure monitoring
- Unusual transaction identification

Flagged transactions represent statistical anomalies requiring investigation, not confirmed fraud.

## Technology Stack

- **Programming:** Python, SQL
- **Data Analysis:** Pandas, NumPy
- **Machine Learning:** Scikit-learn, XGBoost
- **Deep Learning:** TensorFlow / Keras
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Dashboard:** Streamlit
- **Model Serialization:** Joblib
- **PDF Reporting:** ReportLab
- **Development:** Jupyter Notebook, VS Code, Git

## System Architecture

```text
Raw Retail Dataset
        |
Data Cleaning and Preprocessing
        |
Exploratory Data Analysis and SQL
        |
Feature Engineering
        |
Machine Learning and Deep Learning
        |
Saved Models and Processed Data
        |
Streamlit Business Intelligence Dashboard
        |
Business Recommendations and PDF Reports
```

## Project Structure

```text
RetailIQ/
├── .streamlit/
│   └── config.toml
├── dashboard/
│   ├── app.py
│   └── report_generator.py
├── data/
│   ├── raw/
│   └── processed/
├── models/
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_eda.ipynb
│   ├── 03_sql_analytics.ipynb
│   ├── 04_customer_segmentation.ipynb
│   ├── 05_sales_forecasting.ipynb
│   ├── 06_deep_learning.ipynb
│   ├── 07_product_recommendation.ipynb
│   ├── 08_anomaly_detection.ipynb
│   └── 09_data_validation.ipynb
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Usage

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate the environment on macOS or Linux:

```bash
source venv/bin/activate
```

Install dashboard dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run dashboard/app.py
```

Open the application:

```text
http://localhost:8501
```

The requirements file covers dashboard execution. Retraining all notebook models may require additional development dependencies.

## Data Validation and Optimization

- Validated 524,878 transaction records.
- Reconstructed 19,960 unique order-level records.
- Eliminated duplicate order entries in the anomaly dataset.
- Validated saved anomaly model predictions.
- Compressed the primary dataset from approximately 70 MB to 9.3 MB using lossless GZIP compression.
- Verified equality between original and compressed datasets.

## Future Improvements

- Real-time transaction monitoring
- Automated model retraining
- Database integration
- REST API integration
- Role-based authentication
- Cloud deployment
- LLM-powered business assistant


## Dataset and Attribution

- Dataset: Online Retail
- Creator: Daqing Chen
- Source: UCI Machine Learning Repository
- Original Records: 541,909
- Processed Records: 524,878
- License: CC BY 4.0
- DOI: https://doi.org/10.24432/C5BW33

Dataset Source:
https://archive.ics.uci.edu/dataset/352/online+retail

License:
https://creativecommons.org/licenses/by/4.0/

The original dataset has been modified through data
cleaning, feature engineering, aggregation, customer
segmentation and anomaly detection.

The processed dataset is included for dashboard execution.
The original dataset is excluded from this repository.

To reproduce the preprocessing pipeline, download
Online Retail.xlsx from the original source and place
it inside data/raw/.

## Author

**Siddhant**

B.Tech — Artificial Intelligence and Machine Learning

Developed as an end-to-end machine learning and business intelligence portfolio project.







## Live Demo

[Launch RetailIQ](https://sidxxo-retailiq-dashboardapp-ek02xl.streamlit.app)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://sidxxo-retailiq-dashboardapp-ek02xl.streamlit.app)