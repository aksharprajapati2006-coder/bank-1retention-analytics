# Customer Engagement and Product Utilization as Drivers of Bank Customer Retention

## Abstract
This study analyses 10,000 retail banking customers to test whether behavioural engagement and product depth,
rather than balance or demographics, explain churn. Inactive customers churn 1.9x more than active ones,
two-product customers are the most loyal (7.6% churn), and high balances do not guarantee loyalty: 49% of
high-balance customers are inactive and churn at 30.6%. We propose a Relationship Strength Index (RSI) that separates
customers with 7.3% churn (very strong) from 36.5% churn (weak), and recommend engagement-led retention actions.

## 1. Introduction
Banks often assume that wealthy customers are loyal. This paper evaluates that assumption using engagement
(active membership), product utilization (number of products, credit card) and financial commitment (balance, salary).

## 2. Data and Validation
Dataset: 10,000 customers, 14 columns (Year, CustomerId, Surname, CreditScore, Geography, Gender, Age, Tenure,
Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary, Exited). Checks passed: no nulls, unique
CustomerId, binary fields contain only 0/1, NumOfProducts in 1-4, balance non-negative, churn rate 20.37%.
Note: 36.2% of customers have zero balance.

## 3. Methodology
- **Engagement profiles:** Active engaged (active, 2+ products); Active but low-product (active, 1 product); Inactive disengaged; Inactive high-balance (inactive and balance in the top quartile of non-zero balances, at least €139,512).
- **Product analysis:** churn by product count and single vs multi-product.
- **Financial commitment:** balance x activity, balance-to-salary ratio (mismatch if >1.5 and inactive), at-risk premium = high balance + inactive.
- **RSI (0-100):** 40·Active + 30·ProductScore + 10·CreditCard + 20·(Tenure/10), with ProductScore 1.0 for 2 products, 0.5 for 1, 0.25 for 3, 0 for 4 (calibrated on observed churn).

## 4. Results
### 4.1 Engagement
| Profile | Customers | Churn % |
|---|---|---|
| Active engaged | 2,588 | 9.66 |
| Active but low-product | 2,563 | 18.92 |
| Inactive disengaged | 4,065 | 26.13 |
| Inactive high-balance | 784 | 30.61 |

Active churn 14.3% vs inactive 26.9% (Engagement Retention Ratio 1.88).

### 4.2 Product utilization
| Products | Customers | Churn % |
|---|---|---|
| 1 | 5,084 | 27.71 |
| 2 | 4,590 | 7.58 |
| 3 | 266 | 82.71 |
| 4 | 60 | 100.00 |

Product Depth Index (single-product churn / 2-product churn) = 3.66. The relationship is **non-linear**: moving from 1 to 2 products
cuts churn sharply, but 3+ products are associated with severe churn. Activity helps at every level (2 products: 9.9% inactive vs 5.6% active).

### 4.3 Financial commitment
High-balance customers churn at 23.0% vs 19.9% for others. 49.1% of high-balance customers are inactive
(High-Balance Disengagement Rate). 784 at-risk premium customers churn at 30.6%. 1,225 inactive customers show a balance above 1.5x salary.

### 4.4 Credit card stickiness
Churn is 20.2% with a card and 20.8% without (score 0.6 percentage points), so cards add little retention value.

### 4.5 Relationship Strength Index
| RSI tier | Churn % |
|---|---|
| Weak (0-40) | 36.53 |
| Moderate (40-60) | 17.48 |
| Strong (60-80) | 18.98 |
| Very strong (80+) | 7.25 |

### 4.6 Other observations
Germany 32.4% churn vs France 16.2% and Spain 16.7%. Tenure shows little relationship with churn (19-21% across bands).

## 5. Discussion
Engagement and product depth are stronger retention signals than balance or tenure. "Sticky" customers are active members with exactly two products. The 3+ product
pattern may reflect over-selling or service problems and deserves qualitative review.

## 6. Recommendations
1. Reactivate inactive high-balance customers first (highest value at risk).
2. Cross-sell a second product to single-product customers; avoid pushing beyond two without service safeguards.
3. Investigate Germany and the 3+ product journey.
4. De-emphasise credit cards as a retention tool.
5. Monitor RSI monthly and trigger outreach under 40.

## 7. Limitations
Correlational, single snapshot; no product type detail; RSI weights are heuristic; the 3+ product groups are small (326 customers).

## 8. Conclusion
Retention is a behavioural and relationship problem. Banks should measure engagement and product depth, not balance alone.
