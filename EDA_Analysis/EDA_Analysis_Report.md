
# Retail Store Sales - Exploratory Data Analysis Report

## 1. Dataset Overview

- Total Transactions: 12575
- Total Customers: 25
- Total Sales: 1635694.50
- Average Transaction Value: 130.08
- Number of Categories: 8

## 2. Category-wise Sales Analysis

Highest Sales Category: Butchers

Total Sales: 216480.50

## 3. Payment Method Analysis

Highest Sales Payment Method: Cash

## 4. Location Analysis

Highest Sales Location: Online

## 5. Customer Analysis

Highest Spending Customer: CUST_24

Total Spending: 71798.50

## 6. Correlation Analysis

- Quantity vs Total Spent: 0.704
- Price Per Unit vs Total Spent: 0.641

## 7. Business Hypothesis Testing

### Hypothesis 1: Discount and Total Spending

- Average spending with discount: 130.86
- Average spending without discount: 130.64
- T-Statistic: 0.1059
- P-Value: 0.915668
- Result: No statistically significant difference found.

### Hypothesis 2: Category and Total Spending

- F-Statistic: 5.3823
- P-Value: 0.000004
- Result: Significant difference in spending across categories.

### Hypothesis 3: Discount and Repeat Customers

Chi-square test could not be performed because the dataset contains only one repeat-customer group and no one-time customers.

Note: Repeat customer means a customer with more than one transaction in this dataset. This is a transaction-frequency proxy, not proof of long-term retention.

## 8. Top 5 Business Findings

1. Butchers generated the highest category-wise sales of 216480.50.
2. Cash is the payment method with the highest total sales.
3. Online recorded the highest total sales among transaction locations.
4. Customer CUST_24 is the highest-spending customer with total spending of 71798.50.
5. Quantity and Total Spent have a positive correlation of 0.704.

## 9. Conclusion

Exploratory Data Analysis identified retail sales patterns,
customer spending behaviour, category performance,
payment preferences and statistical relationships.

These findings can support retail business decision-making.
