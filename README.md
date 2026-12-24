# 🛒 E-Commerce Performance Analytics

An end-to-end data analytics project analyzing multi-table e-commerce operations (Brazilian E-Commerce Public Dataset by Olist). The workflow covers raw data auditing, cleaning, relational MySQL database modeling, feature engineering, exploratory data analysis (EDA), statistical hypothesis testing, and a live interactive Streamlit dashboard.

---

## 🎯 Business Objectives
- **Sales & Revenue:** Track monthly revenue trends, top-performing product categories, and high-value regional markets.
- **Customer Behavior:** Measure repeat vs. one-time purchase behavior and identify top customer spending segments.
- **Seller Performance:** Rank marketplace sellers by revenue, order volume, and average customer rating.
- **Logistics & Satisfaction:** Quantify delivery times, regional shipping bottlenecks, and how late deliveries affect customer review scores.

---

## 🛠️ Tech Stack
- **Language:** Python 3.12
- **Data Analysis & Visualization:** Pandas, NumPy, Matplotlib, Seaborn, Plotly
- **Statistical Testing:** SciPy (`ttest_ind`, `f_oneway`, `kruskal`, `chi2_contingency`, `levene`)
- **Database & Connectivity:** MySQL, SQLAlchemy, PyMySQL, `python-dotenv`
- **Dashboard App:** Streamlit (Custom Dark Theme)
- **Tools:** VS Code, Jupyter Notebooks, Git & GitHub

---

## 📂 Project Structure

```text
E-Commerce Analytics/
├── .streamlit/
│   └── config.toml                    # Custom midnight-blue Streamlit dark theme
├── data/
│   ├── raw/                           # 9 raw Olist CSV files (ignored in Git)
│   └── cleaned/                       # 9 cleaned CSV files (ignored in Git)
├── notebooks/
│   ├── 01_data_understanding.ipynb    # Raw table inspection, shapes & schemas
│   ├── 02_data_quality_analysis.ipynb # Missing values, duplicates, types & IQR outliers
│   ├── 03_data_cleaning.ipynb         # Deduplication, imputation & standardization
│   ├── 04_sql_analysis.ipynb          # MySQL PK/FK schema creation, data load & SQL queries
│   ├── 05_feature_engineering.ipynb   # Order, customer & seller analytical feature tables
│   ├── 06_eda.ipynb                   # Univariate, trend, bivariate, correlation & multivariate EDA
│   └── 07_statistical_analysis.ipynb  # Welch's T-Test, One-Way ANOVA & Chi-Square Test
├── outputs/
│   └── charts/                        # Exported EDA charts (PNG)
├── sql/
│   └── business_queries.sql           # Standalone SQL business queries reference
├── streamlit/
│   ├── app.py                         # 7-section interactive Streamlit dashboard
│   ├── database.py                    # Secure MySQL connection & query caching
│   ├── queries.py                     # Modular SQL queries powering each dashboard tab
│   └── utils.py                       # Custom dark-theme styling & reusable Plotly helpers
├── .env                               # Local MySQL credentials (excluded via .gitignore)
├── .gitignore                         # Excludes .env, venv/, __pycache__/, and raw CSVs
├── requirements.txt                   # Python dependencies
└── README.md                          # Project documentation
```

---

## 🔄 End-to-End Analytics Pipeline

1. **Data Understanding (`01_data_understanding.ipynb`):** Inspected all 9 relational tables (~99.4K orders, ~112.6K order items, ~1M geolocation rows) and identified the distinction between `customer_id` (per-order) and `customer_unique_id` (per-person).
2. **Data Quality Analysis (`02_data_quality_analysis.ipynb`):** Audited null percentages, primary key uniqueness, timestamp string types, column typos (`product_name_lenght`), untranslated categories, invalid `not_defined` payments, and legitimate high-value IQR outliers.
3. **Data Cleaning (`03_data_cleaning.ipynb`):** Standardized text casing, parsed datetime columns, imputed missing product dimensions with medians, collapsed geolocation from ~1M rows to ~19K unique zip prefixes, resolved translation gaps to prevent SQL Foreign Key errors, and exported clean CSVs.
4. **Relational SQL Storage (`04_sql_analysis.ipynb`):** Created `ecommerce_analytics_db` in MySQL (`utf8mb4`), enforced Primary & Foreign Key constraints across all 9 tables, verified row-count parity, and executed core SQL queries (`GROUP BY`, `HAVING`, `JOIN`, Subqueries, CTEs, and Window Functions).
5. **Feature Engineering (`05_feature_engineering.ipynb`):** Built and saved 3 analytical tables back into MySQL (`order_features`, `customer_features`, `seller_features`) with metrics including `total_order_value`, `delivery_days`, `delivery_delay`, `delivery_status`, `is_repeat_customer`, `average_order_value`, `seller_revenue`, and `seller_avg_rating`.
6. **Exploratory Data Analysis (`06_eda.ipynb`):** Generated 7 charts covering right-skewed order value distribution, monthly revenue trends (November 2017 Black Friday peak), delivery status vs. ratings, numeric feature correlations, and top categories across top states.
7. **Statistical Analysis (`07_statistical_analysis.ipynb`):** Validated key business hypotheses at significance level $\alpha = 0.05$.
8. **Interactive Dashboard (`streamlit/`):** Deployed a modular 7-page live MySQL dashboard featuring interactive Top-N sliders, state dropdown filters, rating toggles, and a live MySQL-backed Business Insights & Action Plan page.

---

## 📊 Statistical Hypothesis Testing Summary ($\alpha = 0.05$)

| Business Question | Statistical Test | Assumption Check | Result | Decision | Business Takeaway |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Delivery Delay vs. Review Score** | Independent Two-Sample T-Test (Welch's) | Levene's Test ($p < 0.05$, unequal variance); CLT ($n \gg 30$) | $p < 0.001$ | **Reject $H_0$** | Delayed orders average ~2.57 stars vs. ~4.29 stars for on-time orders. |
| **Product Category vs. Order Value** | One-Way ANOVA (+ Kruskal-Wallis backup) | Levene's Test + non-parametric check for skewed spending | $p < 0.001$ | **Reject $H_0$** | Customer spending differs significantly across the top 10 product categories. |
| **Payment Method vs. Order Status** | Chi-Square Test of Independence | Rare statuses grouped; min expected cell count $\ge 5$ | $p < 0.001$ | **Reject $H_0$** | Payment method is significantly associated with order fulfillment and cancellation rates. |

---

## 💡 Key Business Insights & Recommendations
1. **Fix Late Deliveries to Lift Customer Ratings:** Delivery delay is the strongest negative driver of review scores—ratings fall below 2 stars once an order is more than a week late. *Recommendation:* Add realistic buffer days to delivery estimates for slower northern/northeastern states and trigger proactive delay alerts.
2. **Boost Repeat Purchases (Retention Gap):** Over 96% of unique customers purchase only once. *Recommendation:* Launch a post-delivery loyalty coupon targeting satisfied (4- and 5-star) first-time buyers to convert them into repeat customers.
3. **Focus Marketing on High-Performing Categories & Regions:** São Paulo (`SP`), Rio de Janeiro (`RJ`), and Minas Gerais (`MG`) drive the majority of revenue, led by `health_beauty`, `watches_gifts`, and `bed_bath_table`. *Recommendation:* Concentrate seasonal campaigns (especially Q4/Black Friday) and installment promotions on high-margin categories.
4. **Partner with Top-Rated Anchor Sellers:** Revenue is concentrated among high-volume sellers maintaining 4.0+ average ratings. *Recommendation:* Support top sellers with demand forecasting while coaching lower-rated high-volume sellers on dispatch speed.

---

## 🚀 How to Run Locally (Windows / VS Code)

### 1. Clone the Repository & Set Up Virtual Environment
```powershell
git clone https://github.com/SMSardhar/ecommerce-performance-analytics.git
cd ecommerce-performance-analytics
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Download Dataset & Configure MySQL Credentials
1. Download the 9 CSV files from the [Olist Brazilian E-Commerce Dataset on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place them inside `data/raw/`.
2. Create a `.env` file in the project root with your local MySQL credentials:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=ecommerce_analytics_db
   ```

### 3. Run the Notebooks in Order
Execute notebooks `01_data_understanding.ipynb` through `07_statistical_analysis.ipynb` in VS Code using your `venv` kernel to clean the data, build the MySQL tables, and generate charts.

### 4. Launch the Interactive Dashboard
```powershell
streamlit run streamlit\app.py
```
Open `http://localhost:8501` in your browser to explore all 7 live analytics pages.

---

## 📸 Dashboard Preview
### Business Overview & KPIs
![Business Overview](outputs/charts/dashboard_overview.png)

### Sales & Regional Performance
![Sales Analysis](outputs/charts/dashboard_sales.png)

### Customer Experience & Delay Impact
![Customer Experience](outputs/charts/dashboard_experience.png)

### Business Insights & Action Plan
![Business Insights](outputs/charts/dashboard_insights.png)