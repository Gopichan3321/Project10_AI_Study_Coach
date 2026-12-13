# Window functions and CTEs

## Key ideas
Window functions calculate across related rows without collapsing them: `SUM(amount) OVER (PARTITION BY region ORDER BY month)` gives a running total per region.
Ranking: ROW_NUMBER (1,2,3 always unique), RANK (ties share a rank and skip numbers), DENSE_RANK (ties share, no gaps). LAG/LEAD read the previous or next row, which is ideal for month-over-month growth.
A CTE (`WITH monthly AS (...) SELECT ... FROM monthly`) names a sub-query so complex logic reads top to bottom. A classic task is the top 3 products per category: ROW_NUMBER in a CTE, then filter rn <= 3.

## Telugu summary (romanised)
Window functions rows ni collapse cheyyakunda calculate chestayi, udaharanaki running total. LAG tho previous month value teesi growth chudochu. CTE (WITH) tho query ni steps ga rayochu.
