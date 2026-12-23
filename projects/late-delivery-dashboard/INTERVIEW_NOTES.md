# Interview notes

## 30-second answer
"I wanted to know if late deliveries lead to bad reviews. I used about 96,000 real orders from a
Brazilian online marketplace. I cleaned and joined four tables in SQL and built a two-page Power BI
dashboard. On-time orders had an average rating of 4.29, but late orders had only 2.27. I suggested
starting with Rio de Janeiro, because it has both a high late percentage and many late orders."

## Likely questions

**How did you define late?**
The delivery date is after the promised date. I compared dates only, not times, so an order that
arrives on the promised day counts as on time.

**How did you clean the data?**
I kept delivered orders that had a delivery date, and removed months with very few orders.
I added up items per order and averaged reviews, so each order has exactly one row.

**Why did you total the items before joining?**
One order can have many items. Joining directly would repeat the order and count it more than once.

**Why LEFT JOIN for reviews?**
643 orders have no review. A normal join would remove them and change the late percentage.

**Why Rio de Janeiro and not Ceará, which has the highest late percentage?**
Ceará is at 13.8% but has only 176 late orders. Rio is at 12.1% with 1,495, so fixing it helps more people.

**What is the difference between a measure and a calculated column?**
A column is calculated for each row when data loads. A measure is calculated when the visual is shown,
so it changes with slicers. `Month` is a column and `Late %` is a measure.

**What does CALCULATE do?**
It calculates a measure with a changed filter. I used it to count only late orders.

**Does late delivery cause bad reviews?**
The link is strong, but this data alone does not prove cause. Product quality could also matter.

**Why were November, February and March so bad?**
November 2017 was the busiest month and includes Black Friday. February and March 2018 were not unusually
busy, so something else went wrong. The data does not say what, so I would ask the delivery team.

**What would you improve?**
I would check whether the delay came from the seller or the delivery company.

## Resume bullets (use after you finish the dashboard)
- Analysed 96K e-commerce orders using SQL and built a 2-page Power BI dashboard to track late deliveries and customer ratings.
- Found that late orders averaged a 2.27 rating against 4.29 for on-time orders, and that 3 months produced 48% of late deliveries.
- Recommended prioritising Rio de Janeiro, where matching São Paulo's late rate would mean about 940 fewer late orders.
