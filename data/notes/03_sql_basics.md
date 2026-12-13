# SQL basics: SELECT, WHERE, ORDER BY

## Key ideas
SQL reads data from tables. The basic query is `SELECT columns FROM table WHERE condition ORDER BY column DESC LIMIT n`.
WHERE filters rows before any grouping; use AND/OR, IN ('A','B'), BETWEEN, LIKE 'Hyd%' and IS NULL (never `= NULL`). DISTINCT removes duplicate rows. Aliases rename columns: `SELECT amount * 1.18 AS amount_with_gst`.
SQL's logical order of execution is FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT. That's why an alias from SELECT can't be used in WHERE.

## Telugu summary (romanised)
SQL lo SELECT tho columns, WHERE tho rows filter, ORDER BY tho sorting. NULL check ki IS NULL vaadali, = NULL kaadu. Execution order FROM tho start avtundi.
