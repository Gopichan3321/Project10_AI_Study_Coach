# DAX measures

## Key ideas
DAX measures are calculated at query time in the current filter context: `Total Sales = SUM(Sales[Amount])`.
CALCULATE changes the filter context: `South Sales = CALCULATE([Total Sales], Store[Region] = "South")`. Use DIVIDE instead of / to avoid divide-by-zero errors.
Time intelligence needs a date table: `Sales LY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Date'[Date]))`, and YoY % = DIVIDE([Total Sales] - [Sales LY], [Sales LY]). Prefer measures to calculated columns for aggregations.

## Telugu summary (romanised)
DAX measure filter context lo calculate avtundi. CALCULATE filter context ni maarchutundi. Divide-by-zero kakunda DIVIDE vaadali. Last year sales ki SAMEPERIODLASTYEAR.
