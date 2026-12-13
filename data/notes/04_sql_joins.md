# SQL JOINs and GROUP BY

## Key ideas
INNER JOIN keeps only rows that match in both tables. LEFT JOIN keeps every row from the left table and fills NULLs when there is no match, which is how you find customers with no orders (`WHERE o.id IS NULL`).
GROUP BY collapses rows into groups for aggregates: COUNT, SUM, AVG, MIN, MAX. Every selected column must be grouped or aggregated.
HAVING filters groups after aggregation, e.g. `HAVING SUM(amount) > 100000`; WHERE filters rows before it. Watch for row duplication when joining one-to-many tables before summing.

## Telugu summary (romanised)
INNER JOIN rendu tables lo match unna rows matrame istundi; LEFT JOIN left table rows anni unchutundi. GROUP BY tho groups chesi SUM/COUNT, HAVING groups ni filter chestundi.
