# 🌙 Zippto Night Owl Analytics

## Are Late-Night Orders Making or Losing Money?

An End-to-End Data Analytics and Business Intelligence Project | India AI Open – Round 2

---

## 🚀 Live Dashboard

[**Click Here to View the Interactive Streamlit Dashboard**](https://88priyanka-zippto-night-owl-analytics-dashboardapp-yfbmri.streamlit.app/)

---

## 📌 Project Overview

Zippto Night Owl Analytics is an end-to-end Data Analytics project focused on evaluating the business performance and profitability of late-night food delivery operations.

The project analyzes order transactions, customer behavior, city-level performance, refunds, delivery efficiency, operating costs, and a free-delivery experiment to determine whether late-night operations generate sustainable business value.

The primary objective is to identify profitability challenges and provide data-driven recommendations for improving night-time operations.

## 🎯 Project Objectives

- Analyze Day vs Night order performance.
- Evaluate city-wise Night profitability.
- Identify hourly order and operational trends.
- Analyze customer repeat-order behavior.
- Study refund patterns and delivery performance.
- Evaluate the impact of the Free Delivery experiment.
- Calculate contribution margins and operating costs.
- Provide strategic, data-driven business recommendations.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical computations |
| DuckDB | SQL-based data analysis |
| Streamlit | Interactive dashboard development |
| Plotly | Interactive visualizations |
| SciPy | Statistical testing |

## 📂 Dataset Description

The project uses the following source datasets:

| Dataset | Description |
|---|---|
| orders.csv | Order-level transaction data |
| customers.csv | Customer information |
| stores.csv | Store information |
| riders.csv | Rider information |
| experiment_assignment.csv | Free-delivery experiment assignments |
| cost_sheet.json | Business cost assumptions |
| cost_rider_by_hour.csv | Hourly rider cost information |

Additional project documentation includes `questions.md` and `README.md`.

## 🧹 Data Cleaning and Preparation

The following data preparation steps were performed:

- Identified and removed duplicate order records.
- Excluded test orders from business analysis.
- Standardized inconsistent city names.
- Normalized timestamps to Indian Standard Time (IST).
- Separated delivered, refunded, and cancelled records.
- Attributed refund records to their original orders.
- Created Night/Day and Since-Launch classification fields.
- Validated cleaned records before analysis.

## 📊 Key Business Results

| Business Metric | Result |
|---|---:|
| Night Delivered Orders | 29,343 |
| Night Average Order Value | ₹475.08 |
| Day Average Order Value | ₹575.30 |
| Night On-Time Delivery | 80.31% |
| Day On-Time Delivery | 66.58% |
| Night Total Contribution | -₹7,14,893.05 |
| Night Contribution per Order | -₹24.36 |
| Day Contribution per Order | ₹94.88 |
| Night Refund Rate | 2.72% |
| Day Refund Rate | 1.81% |

### Key Finding

Night-time operations are currently loss-making after including fixed store operating costs.

Although Night operations demonstrate customer demand and better on-time delivery performance, their current unit economics do not support uncontrolled expansion.

## 🧪 Free Delivery Experiment

A statistical experiment was conducted to evaluate the impact of free delivery on night-time ordering behavior and profitability.

| Metric | Control Group | Free Delivery Group |
|---|---:|---:|
| Assigned Users | 20,902 | 21,098 |
| Night Orders | 13,589 | 15,754 |
| Average Night Orders per User | 0.6501 | 0.7467 |
| Variable Contribution per User | ₹38.44 | ₹25.71 |

**Key Results:**

- Free delivery increased night-order frequency by 14.85%.
- The increase was statistically significant.
- Variable contribution per assigned user decreased by ₹12.73.
- Higher order frequency did not translate into improved contribution.

**Recommendation:** Avoid blanket free-delivery offers. Instead, test targeted promotions and minimum order values.

## 📈 Analytical Methods

- SQL aggregation for business metrics.
- Group-by analysis for city and time-based comparisons.
- Contribution margin calculations for profitability analysis.
- Customer-level analysis for repeat ordering behavior.
- Percentage comparisons for refund and on-time delivery rates.
- Welch's Two-Sample t-test for experiment evaluation.

## 💡 Business Recommendations

1. Avoid uncontrolled expansion of Night operations.
2. Prioritize city-level profitability improvement.
3. Increase Average Order Value through targeted strategies.
4. Optimize rider and store operating costs.
5. Reduce refunds and improve order quality.
6. Introduce free delivery selectively through controlled experiments.
7. Monitor contribution margin and profitability through the interactive dashboard.

## ▶️ How to Run the Project Locally

### 1. Clone the Repository

```bash
git clone https://github.com/88priyanka/Zippto-Night-Owl-Analytics.git
```

### 2. Navigate to the Project Folder

```bash
cd Zippto-Night-Owl-Analytics
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser at:

`http://localhost:8501`

## 📁 Project Resources

**GitHub Repository:**

[Zippto Night Owl Analytics](https://github.com/88priyanka/Zippto-Night-Owl-Analytics)

**Live Streamlit Dashboard:**

[Open Interactive Dashboard](https://88priyanka-zippto-night-owl-analytics-dashboardapp-yfbmri.streamlit.app/)

## 🏁 Conclusion

Zippto Night Owl Analytics demonstrates how data analytics, SQL, statistical testing, and interactive dashboards can support business decision-making.

The analysis reveals that late-night operations generate customer demand but currently face profitability challenges due to operating costs and lower contribution per order.

The business should focus on improving existing operations, optimizing costs, increasing order value, and achieving sustainable positive contribution before considering further expansion.

---

## 👩‍💻 Author

**Data Analyst Project – India AI Open**

**Project:** Zippto Night Owl Analytics

**Focus Areas:** Data Analytics | SQL | Python | Business Intelligence | Statistical Analysis
