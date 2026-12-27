# 🌙 Zippto Night Owl Analytics
### Customer Behaviour, Night-Time Unit Economics & Intelligent Delivery Decisions

**India AI Open – Round 2 | Data Analyst (Build)**

**Project Repository:** [GitHub – Zippto Night Owl](https://github.com/Kavitha005/Zippto-Night-Owl)

**Live Dashboard:** [Streamlit Dashboard](https://kavitha005-zippto-night-owl-dashboardapp-7reymu.streamlit.app/)

---

## 1. Project Overview

Zippto Night Owl Analytics is a data analytics project designed to evaluate the business performance of late-night food delivery operations.

The project analyzes customer behaviour, delivery performance, refunds, revenue, operating costs, and a free-delivery experiment to understand whether late-night orders are financially sustainable.

The analysis converts raw operational data into actionable business recommendations using Python, SQL, statistical analysis, and an interactive Streamlit dashboard.

## 2. Business Problem

Late-night delivery operations may generate additional orders, but higher operating costs and lower order values can affect profitability.

The key business questions are:

- Are night-time orders profitable?
- Which cities perform poorly during night operations?
- Do night customers place repeat orders?
- Are night-time refunds higher than daytime refunds?
- Does free delivery increase customer order frequency?
- Does increased order frequency improve contribution?

## 3. Project Objectives

1. Clean and validate large operational datasets.
2. Analyze day-versus-night customer and order behaviour.
3. Evaluate revenue, delivery costs, and contribution margins.
4. Identify city-wise and hourly business performance.
5. Measure the impact of free delivery using experiment analysis.
6. Develop an interactive dashboard for business decision-making.

## 4. Dataset Description

The project uses the provided Zippto Night Owl dataset (v1.1).

The dataset contains:

- `orders.csv` – Order-level transaction data.
- Customer, store, and rider datasets – Supporting business information.
- `experiment_assignment.csv` – Free-delivery and control group assignments.
- `cost_sheet.json` – Operating cost information.
- `cost_rider_by_hour.csv` – Hourly rider cost information.

The raw data includes duplicates, inconsistent city names, mixed IST and UTC timestamps, test orders, refunds, and missing values.

**Night-time definition:** 12:00 AM to 4:00 AM IST.

**Night operations launch date:** 28 September 2026.

## 5. Technology Stack

| Category | Tools |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Statistics | SciPy |
| Database / SQL | DuckDB |
| Dashboard | Streamlit |
| Version Control | Git, GitHub |

## 6. Data Processing Methodology

The project follows these major stages:

1. Data loading and initial exploration.
2. Data quality checks and duplicate identification.
3. Removal of test orders and duplicate transactions.
4. Timestamp standardization into IST.
5. City-name normalization.
6. Refund validation and reconciliation.
7. Feature engineering for night/day and hourly analysis.
8. Unit economics calculations.
9. SQL business analysis.
10. Experiment evaluation and dashboard development.

### Data Quality Results

| Metric | Result |
|---|---:|
| Raw order rows | 340,249 |
| Exact duplicate rows | 1,133 |
| Test orders | 917 |
| Cleaned order rows | 335,647 |
| Delivered orders | 316,981 |
| Unique refund records | 10,005 |

## 7. Key Business Findings

### A. Night vs Day Performance

Analysis of delivered orders since the night operations launch:

| Metric | Day | Night |
|---|---:|---:|
| Delivered Orders | 144,383 | 29,343 |
| GMV | ₹8.31 Cr | ₹1.39 Cr |
| Average Order Value | ₹575.30 | ₹475.08 |
| On-Time Delivery | 66.58% | 80.31% |
| Contribution per Order | ₹97.17 | -₹21.52 |
| Refund GMV Rate | 1.81% | 2.72% |

**Finding:** Night operations have better on-time delivery performance, but lower average order value and negative contribution per order.

### B. Night-Time Unit Economics

- Total night contribution: approximately **-₹6.32 lakh**.
- Night contribution per order: **-₹21.52**.
- Day contribution per order: **₹97.17**.

City-wise night contribution per order:

| City | Contribution per Order |
|---|---:|
| Bengaluru | -₹1.77 |
| Mumbai | -₹9.41 |
| Gurugram | -₹50.65 |
| Hyderabad | -₹52.14 |

**Finding:** Hyderabad and Gurugram require particular attention because of their negative night-time contribution.

### C. Customer Behaviour

- Night repeat customers: 8,968.
- Customers with 2 or more night orders: 7,687.
- Night repeat customer rate: 85.72%.

**Finding:** Night operations have a strong repeat-customer base, indicating an opportunity to improve customer retention and order value.

### D. Free Delivery Experiment

The experiment compares customers assigned to free delivery with customers in the control group.

Assignment date: 28 September 2026.

Orders placed on or before the assignment date are excluded from the post-assignment comparison.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned Users | 20,902 | 21,098 |
| Night Orders | 13,324 | 15,438 |
| Orders per User | 0.6375 | 0.7317 |
| Conversion Rate | 21.13% | 21.45% |

**Order frequency lift: 14.79%.**

The user-level order-frequency comparison is statistically significant using a Welch independent t-test (p-value approximately 0.0000000002).

However, the free-delivery group has lower contribution per order than the control group.

**Finding:** Free delivery increases night-order frequency, but the additional orders do not automatically translate into better profitability.

## 8. Business Recommendations

Based on the analysis:

1. Avoid scaling free delivery across all night-time orders.
2. Introduce targeted promotions instead of universal discounts.
3. Consider minimum order values for free-delivery eligibility.
4. Review rider allocation and operating costs in Hyderabad and Gurugram.
5. Improve night-time average order value.
6. Monitor refund rates and contribution margins by city and hour.
7. Retain repeat customers through targeted loyalty campaigns.

## 9. Interactive Dashboard

The Streamlit dashboard provides:

- Business overview and KPI cards.
- Day-versus-night performance.
- City-wise order and contribution analysis.
- Hour-wise order trends.
- Free-delivery experiment results.
- Detailed order data and CSV download.

**[Open Live Zippto Night Owl Dashboard](https://kavitha005-zippto-night-owl-dashboardapp-7reymu.streamlit.app/)**

## 10. Project Structure

```text
Zippto_Night_Owl/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│
├── src/
│   ├── 01_data_loading.py
│   ├── 02_data_cleaning.py
│   ├── 02b_refund_validation.py
│   ├── 03_eda.py
│   ├── 04_unit_economics.py
│   ├── 05_experiment_analysis.py
│   └── 06_run_sql.py
│
├── sql/
│   └── business_questions.sql
│
├── dashboard/
│   └── app.py
│
├── reports/
│   ├── CFO_memo.md
│   └── AI_judgment.md
│
├── requirements.txt
├── .gitignore
└── README.md
```

## 11. How to Run the Project

### Step 1: Clone the repository

```bash
git clone https://github.com/Kavitha005/Zippto-Night-Owl.git
cd Zippto-Night_Owl
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run the data analysis scripts

```bash
python src/01_data_loading.py
python src/02_data_cleaning.py
python src/02b_refund_validation.py
python src/03_eda.py
python src/04_unit_economics.py
python src/05_experiment_analysis.py
```

### Step 4: Run SQL analysis

```bash
python src/06_run_sql.py
```

### Step 5: Launch the dashboard

```bash
streamlit run dashboard/app.py
```

**Note:** The original dataset files must be placed in the expected `data/raw/` folder before running the analysis. Processed datasets are generated by the Python scripts.

## 12. Project Reports

Additional project documentation:

- [CFO Business Recommendation Memo](reports/CFO_memo.md)
- [AI Usage and Validation Report](reports/AI_judgment.md)
- [SQL Business Questions](sql/business_questions.sql)

## 13. Project Status

| Component | Status |
|---|---|
| Data Loading and Cleaning | Completed |
| Exploratory Data Analysis | Completed |
| Unit Economics | Completed |
| SQL Business Analysis | Completed |
| Experiment Analysis | Completed |
| Streamlit Dashboard | Deployed |
| CFO Recommendation Memo | Completed |
| AI Usage and Validation Report | Completed |
| GitHub Repository | Updated |

## 14. Conclusion

Zippto Night Owl Analytics demonstrates that increasing order volume does not necessarily mean increasing profitability.

Although night-time operations show strong repeat-customer behaviour and better on-time delivery performance, their contribution margins remain negative.

The free-delivery experiment increases order frequency, but its profitability impact requires careful consideration.

The project recommends targeted promotions, city-level cost optimization, and stronger average order value management to build sustainable night-time delivery operations.

---

**Developed as part of India AI Open – Round 2, Data Analyst (Build).**