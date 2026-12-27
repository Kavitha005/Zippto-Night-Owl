# Zippto Night Owl Analytics

## Are Late-Night Orders Making or Losing Money?

### Project Overview

Zippto Night Owl is a data analytics case study that investigates the business performance of late-night food delivery orders between 12:00 AM and 4:00 AM.

The project analyses customer behaviour, delivery performance, refunds, contribution margins, city-level performance, and the impact of a free-delivery experiment.

The main objective is to understand whether late-night operations are financially sustainable and whether free delivery should be expanded.

## Business Objectives

- Analyse late-night versus daytime order behaviour.
- Measure Average Order Value (AOV) and delivery performance.
- Calculate contribution margin per order.
- Identify cities with the highest night-time losses.
- Analyse customer repeat behaviour and refund rates.
- Evaluate the free-delivery experiment using statistical testing.
- Provide data-driven business recommendations.

## Key Findings

| Metric | Result |
|---|---:|
| Delivered orders since launch | 173,726 |
| Night order share | 16.89% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution per order | -₹21.52 |
| Day contribution per order | ₹97.17 |
| Night repeat customer rate | 85.72% |
| Night refund rate | 2.72% |
| Day refund rate | 1.81% |
| Free-delivery experiment order-frequency lift | 14.79% |

### Major Business Insights

1. Night orders account for approximately 16.89% of delivered orders since launch.
2. Night orders have a lower AOV than daytime orders.
3. Night delivery on-time performance is better than daytime performance.
4. Night operations generate a negative contribution of ₹21.52 per order.
5. Hyderabad has the most negative night contribution per order at approximately -₹52.14.
6. Free delivery increased night orders per assigned user by 14.79%, but worsened contribution per order.
7. Night customers show strong repeat behaviour, with an 85.72% repeat rate.

## Technology Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- DuckDB
- SQL
- Streamlit
- Plotly
- Git and GitHub

## Project Structure

```text
Zippto_Night_Owl/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── reports/
│   ├── CFO_memo.md
│   └── AI_judgment.md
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
├── notebooks/
├── requirements.txt
└── README.md
```

## How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/Kavitha005/Zippto-Night-Owl.git
cd Zippto-Night-Owl
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the analysis scripts

```bash
python src/01_data_loading.py
python src/02_data_cleaning.py
python src/02b_refund_validation.py
python src/03_eda.py
python src/04_unit_economics.py
python src/05_experiment_analysis.py
python src/06_run_sql.py
```

### 4. Launch the dashboard

```bash
python -m streamlit run dashboard/app.py
```

## Interactive Dashboard

The project includes an interactive Streamlit dashboard with:

- City filter
- Hour-band filter
- Experiment-group filter
- Date-range filter
- Business performance KPIs
- Night versus day comparison
- City-level contribution analysis
- Customer and experiment insights
- Interactive charts and filtered data

**Live Dashboard:**  
https://kavitha005-zippto-night-owl-dashboardapp-7reymu.streamlit.app/

## SQL Analysis

DuckDB and SQL were used to answer 12 business questions covering:

- Order volume and city performance
- Night order share
- AOV and delivery performance
- Contribution margin
- Customer repeat behaviour
- Refund rates
- Data quality checks
- Free-delivery experiment performance

SQL queries are available in `sql/business_questions.sql`.

## Statistical Analysis

The free-delivery experiment was evaluated using:

- Sample Ratio Mismatch (SRM) validation
- City randomization balance checks
- User-level order frequency
- Welch's independent two-sample t-test
- 95% confidence interval

The observed order-frequency increase was statistically significant under the test assumptions.

## Business Recommendation

Do not expand free delivery across all night orders immediately.

Although the experiment increased night order frequency, the free-delivery group had substantially worse contribution per order.

Recommended actions:

- Introduce targeted promotions.
- Consider minimum order value thresholds.
- Review city-specific night operating costs.
- Improve night-time Average Order Value.
- Monitor refunds and contribution margins before scaling.

## Project Reports

- `reports/CFO_memo.md` – Business findings and financial recommendations.
- `reports/AI_judgment.md` – AI usage, validation, limitations, and human decision-making.

## Project Status

**Completed:**

- Data loading and quality checks
- Data cleaning and timestamp standardization
- Exploratory data analysis
- Unit economics analysis
- Customer behaviour analysis
- Refund validation
- Experiment analysis
- SQL business question analysis
- Interactive dashboard
- CFO recommendation memo
- AI judgment report

## Conclusion

The analysis shows that late-night orders have strong repeat customer behaviour and better on-time delivery performance, but they currently generate negative contribution margins.

The free-delivery experiment increased order frequency but reduced profitability. Therefore, targeted promotions and city-specific cost optimization are preferable to a broad free-delivery expansion.

---

**Project:** Zippto Night Owl Analytics  
**Focus:** Data Analytics | SQL | Python | Customer Behaviour | Unit Economics | Experiment Analysis  
**Repository:** https://github.com/Kavitha005/Zippto-Night-Owl  
**Dashboard:** https://kavitha005-zippto-night-owl-dashboardapp-7reymu.streamlit.app/