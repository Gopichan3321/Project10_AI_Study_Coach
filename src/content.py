"""
content.py - the course the agents teach: a 14-topic Data Analytics syllabus.

Writes:
  data/syllabus.json        topics, estimated hours, prerequisites (a DAG)
  data/notes/<topic>.md     short study notes + a Telugu (romanised) summary
  data/question_bank.json   42 multiple-choice questions (3 per topic) with explanations

The notes and questions were written for this project. They are the "knowledge
base" for the Tutor agent (RAG) and the ground truth for the Reviewer agent.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "data" / "notes"

T = [  # id, title, hours, prereqs, notes, telugu summary, [(q, options, answer_index, explanation)]
("excel_basics", "Excel fundamentals and formulas", 4, [],
 """Excel stores data in a grid of cells. A formula starts with `=`. Relative references (A1) shift when copied; absolute references ($A$1) stay fixed, which is useful for a tax rate in one cell.
Core functions: SUM, AVERAGE, COUNT/COUNTA, IF for conditions, and SUMIFS / COUNTIFS for totals with several conditions, e.g. `=SUMIFS(Sales, Region, "South", Month, "Jan")`.
Text helpers: TRIM removes extra spaces, PROPER fixes capitalisation, LEFT/RIGHT/MID cut text. Always keep raw data in a clean table: one header row, one record per row, no merged cells.""",
 "Excel lo formula `=` tho start avtundi. $A$1 laanti absolute reference copy chesinappudu maaradu. SUMIFS tho multiple conditions meeda total teeyochu.",
 [("Which reference stays fixed when a formula is copied?", ["A1", "$A$1", "A$1:B1", "R1C1"], 1, "The dollar signs lock both the column and the row."),
  ("Which function adds values that meet several conditions?", ["SUM", "SUMIF", "SUMIFS", "COUNTIFS"], 2, "SUMIFS supports multiple criteria ranges."),
  ("What does TRIM do?", ["Rounds numbers", "Removes extra spaces", "Deletes blank rows", "Splits text"], 1, "TRIM removes leading, trailing and repeated spaces.")]),
("excel_pivots", "Pivot tables and lookups", 3, ["excel_basics"],
 """A pivot table summarises a table by dragging fields into Rows, Columns, Values and Filters, e.g. total sales by region and month, without writing formulas. Refresh it after the source data changes.
XLOOKUP finds a value in one column and returns the matching value from another: `=XLOOKUP(ID, Customers[ID], Customers[City], "Not found")`. Unlike VLOOKUP it can look left and has a built-in "not found" value. INDEX/MATCH is the classic alternative.
Slicers add clickable filters to pivot tables, which makes simple dashboards.""",
 "Pivot table tho formulas lekunda region/month wise summary vastundi. XLOOKUP ID tho vere column value teestundi, VLOOKUP laaga kaakunda left side kuda chustundi.",
 [("What must you do after the source data of a pivot table changes?", ["Rebuild it", "Refresh it", "Sort it", "Nothing"], 1, "Pivot tables cache data; Refresh updates them."),
  ("An advantage of XLOOKUP over VLOOKUP is that it…", ["is faster to type", "can look to the left", "only works on numbers", "needs sorted data"], 1, "XLOOKUP can return values from columns to the left of the lookup column."),
  ("Slicers are used to…", ["clean data", "filter pivot tables visually", "write macros", "merge cells"], 1, "Slicers are clickable filter buttons.")]),
("sql_basics", "SQL basics: SELECT, WHERE, ORDER BY", 4, [],
 """SQL reads data from tables. The basic query is `SELECT columns FROM table WHERE condition ORDER BY column DESC LIMIT n`.
WHERE filters rows before any grouping; use AND/OR, IN ('A','B'), BETWEEN, LIKE 'Hyd%' and IS NULL (never `= NULL`). DISTINCT removes duplicate rows. Aliases rename columns: `SELECT amount * 1.18 AS amount_with_gst`.
SQL's logical order of execution is FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT. That's why an alias from SELECT can't be used in WHERE.""",
 "SQL lo SELECT tho columns, WHERE tho rows filter, ORDER BY tho sorting. NULL check ki IS NULL vaadali, = NULL kaadu. Execution order FROM tho start avtundi.",
 [("How do you correctly find rows where city is missing?", ["city = NULL", "city IS NULL", "city == ''", "city LIKE NULL"], 1, "NULL is unknown, so comparisons with = never match; use IS NULL."),
  ("Which clause runs first logically?", ["SELECT", "WHERE", "FROM", "ORDER BY"], 2, "FROM is evaluated first, then WHERE."),
  ("LIKE 'Hyd%' matches…", ["values ending in Hyd", "values starting with Hyd", "exactly 'Hyd'", "values containing a %"], 1, "% is a wildcard for any characters after 'Hyd'.")]),
("sql_joins", "SQL JOINs and GROUP BY", 5, ["sql_basics"],
 """INNER JOIN keeps only rows that match in both tables. LEFT JOIN keeps every row from the left table and fills NULLs when there is no match, which is how you find customers with no orders (`WHERE o.id IS NULL`).
GROUP BY collapses rows into groups for aggregates: COUNT, SUM, AVG, MIN, MAX. Every selected column must be grouped or aggregated.
HAVING filters groups after aggregation, e.g. `HAVING SUM(amount) > 100000`; WHERE filters rows before it. Watch for row duplication when joining one-to-many tables before summing.""",
 "INNER JOIN rendu tables lo match unna rows matrame istundi; LEFT JOIN left table rows anni unchutundi. GROUP BY tho groups chesi SUM/COUNT, HAVING groups ni filter chestundi.",
 [("Which join returns all customers, even those with no orders?", ["INNER JOIN", "LEFT JOIN from customers", "CROSS JOIN", "RIGHT JOIN from customers"], 1, "LEFT JOIN keeps all rows from the left (customers) table."),
  ("To keep only groups whose total sales exceed 1 lakh, use…", ["WHERE", "HAVING", "ORDER BY", "LIMIT"], 1, "HAVING filters after aggregation."),
  ("A common bug when joining orders to order_items and summing order totals is…", ["NULLs", "double counting", "slow sorting", "wrong aliases"], 1, "One-to-many joins repeat the order row for each item.")]),
("sql_window", "Window functions and CTEs", 4, ["sql_joins"],
 """Window functions calculate across related rows without collapsing them: `SUM(amount) OVER (PARTITION BY region ORDER BY month)` gives a running total per region.
Ranking: ROW_NUMBER (1,2,3 always unique), RANK (ties share a rank and skip numbers), DENSE_RANK (ties share, no gaps). LAG/LEAD read the previous or next row, which is ideal for month-over-month growth.
A CTE (`WITH monthly AS (...) SELECT ... FROM monthly`) names a sub-query so complex logic reads top to bottom. A classic task is the top 3 products per category: ROW_NUMBER in a CTE, then filter rn <= 3.""",
 "Window functions rows ni collapse cheyyakunda calculate chestayi, udaharanaki running total. LAG tho previous month value teesi growth chudochu. CTE (WITH) tho query ni steps ga rayochu.",
 [("Which function gives tied rows the same rank without gaps?", ["ROW_NUMBER", "RANK", "DENSE_RANK", "NTILE"], 2, "DENSE_RANK: 1,1,2. RANK would give 1,1,3."),
  ("To compare this month's sales with last month's in the same query, use…", ["LEAD", "LAG", "COUNT", "HAVING"], 1, "LAG returns the previous row's value."),
  ("What does PARTITION BY do in a window function?", ["Sorts the output", "Restarts the calculation per group", "Removes duplicates", "Joins tables"], 1, "The window is computed separately for each partition.")]),
("stats_desc", "Descriptive statistics", 3, [],
 """Centre: the mean is pulled by outliers; the median is robust, so use it for skewed data like salaries or house prices. The mode is the most frequent value.
Spread: standard deviation measures typical distance from the mean; the IQR (Q3 − Q1) is robust. A common outlier rule flags values beyond Q1 − 1.5·IQR or Q3 + 1.5·IQR.
Shape: right-skewed data has mean > median. Correlation (r from −1 to 1) measures linear association, and correlation is not causation.""",
 "Outliers unte mean maaripotundi, median maaradu, salaries ki median better. IQR = Q3 − Q1. Right skew lo mean > median. Correlation ante causation kaadu.",
 [("For a right-skewed salary distribution, which is the better 'typical' value?", ["Mean", "Median", "Max", "Range"], 1, "The median is not pulled by the high tail."),
  ("How is the interquartile range (IQR) calculated?", ["Max − Min", "Q3 − Q1", "Mean − Median", "SD²"], 1, "The interquartile range covers the middle 50%."),
  ("In right-skewed data, usually…", ["mean < median", "mean = median", "mean > median", "SD = 0"], 2, "The long right tail pulls the mean up.")]),
("stats_inference", "Hypothesis testing and confidence intervals", 5, ["stats_desc"],
 """A hypothesis test asks whether an observed difference could be due to chance. H0 says there is no effect. The p-value is the probability of data at least this extreme if H0 were true; if p < α (usually 0.05) we reject H0.
Choose the test by data type: t-test (two means), ANOVA (3+ means), chi-square (two categorical variables). A 95% confidence interval gives a range of plausible values for the true parameter.
Statistical significance is not practical importance, so always report an effect size. With huge samples, tiny differences become significant.""",
 "H0 ante effect ledu. p-value 0.05 kante takkuva aithe H0 reject chestam. Rendu means ki t-test, 3+ ki ANOVA, categories ki chi-square. Significant ante important ani kaadu: effect size chudali.",
 [("A p-value of 0.02 with α = 0.05 means…", ["accept H0", "reject H0", "the effect is large", "the test failed"], 1, "p < α, so we reject the null hypothesis."),
  ("Which test compares the means of three or more groups?", ["t-test", "chi-square", "ANOVA", "correlation"], 2, "One-way ANOVA compares 3+ group means."),
  ("With a very large sample, a tiny difference can be…", ["never significant", "statistically significant but unimportant", "always important", "a Type II error"], 1, "Large n makes small effects significant, so check the effect size.")]),
("python_basics", "Python basics", 6, [],
 """Python core types: int, float, str, bool, and the containers list (ordered, mutable), tuple (immutable), dict (key → value) and set (unique items).
Control flow: if/elif/else, for loops over any iterable, while loops. Functions use `def name(args): return value`; keep them small and reusable.
List comprehensions build lists concisely: `[x * 2 for x in nums if x > 0]`. f-strings format text: `f"Total: {total:,.2f}"`. Use try/except to handle errors, and virtual environments to manage packages.""",
 "Python lo list mutable, tuple immutable, dict key-value, set unique values. def tho functions. List comprehension tho chinna code lo list create cheyyochu.",
 [("Which container stores key → value pairs?", ["list", "tuple", "dict", "set"], 2, "Dictionaries map keys to values."),
  ("Which of these is immutable?", ["list", "dict", "set", "tuple"], 3, "Tuples can't be changed after creation."),
  ("`[x*2 for x in nums if x > 0]` is a…", ["generator function", "list comprehension", "lambda", "dict comprehension"], 1, "It's a list comprehension with a filter.")]),
("pandas", "pandas data wrangling", 6, ["python_basics"],
 """pandas works with DataFrames (tables) and Series (columns). Load with `pd.read_csv`, inspect with `.head()`, `.info()` and `.describe()`.
Select with `.loc[rows, cols]` (labels) and `.iloc` (positions); filter with boolean masks: `df[df.city == "Hyderabad"]`.
Clean: `.isna().sum()` counts missing values, `.fillna()` / `.dropna()` handle them, and `.drop_duplicates()` removes duplicates. Summarise with `df.groupby("region").agg(total=("sales", "sum"))`. Combine tables with `pd.merge(a, b, on="id", how="left")`.""",
 "pandas lo DataFrame ante table. loc labels tho, iloc positions tho select chestundi. groupby tho summary, merge tho rendu tables join chestam. isna().sum() missing values count istundi.",
 [("Which selects rows and columns by label?", ["iloc", "loc", "at_index", "query_pos"], 1, ".loc is label-based; .iloc is position-based."),
  ("How do you count missing values per column?", ["df.count()", "df.isna().sum()", "df.nulls()", "df.describe()"], 1, "isna() gives booleans; sum() counts the Trues."),
  ("`pd.merge(a, b, on='id', how='left')` is most like…", ["UNION", "LEFT JOIN", "GROUP BY", "PIVOT"], 1, "It's the pandas version of a SQL LEFT JOIN.")]),
("viz", "Data visualization", 3, ["pandas"],
 """Pick the chart for the question: line for trends over time, bar for comparing categories, histogram for distributions, scatter for relationships, box plot for comparing spreads.
Avoid pie charts with many slices and 3D effects. Start bar axes at zero. Use one highlight colour for the message and grey for context.
Every chart needs a title that states the insight ("Sales fell 12% in Q3"), labelled axes with units, and a source note. In Python, matplotlib gives full control and seaborn adds statistical charts with good defaults.""",
 "Time trend ki line chart, categories compare ki bar, distribution ki histogram, relationship ki scatter. Title lo insight rayali. Bar chart axis zero nunchi start avvali.",
 [("Best chart to show monthly sales over two years?", ["Pie", "Line", "Scatter", "Histogram"], 1, "Line charts show change over time."),
  ("To see the distribution of customer ages, use a…", ["histogram", "pie chart", "line chart", "map"], 0, "Histograms show distributions."),
  ("A good chart title…", ["names the dataset", "states the insight", "is always 'Chart 1'", "is optional"], 1, "Titles should tell the reader the takeaway.")]),
("powerbi_model", "Power BI data modelling", 4, ["excel_pivots"],
 """Power BI connects to sources and cleans them in Power Query (each step is recorded and repeatable). Load data into a star schema: a central fact table (sales transactions) surrounded by dimension tables (date, product, customer, store).
Relationships are usually one-to-many from dimension to fact, with single-direction filters. Mark a proper date table to enable time intelligence.
A good model keeps facts narrow and dimensions descriptive, hides technical columns, and avoids many-to-many relationships unless they are truly needed.""",
 "Power BI lo star schema: madhyalo fact table (sales), chuttu dimension tables (date, product, customer). Relationships one-to-many. Date table ni mark cheyyali.",
 [("In a star schema, the sales transactions table is the…", ["dimension table", "fact table", "bridge table", "lookup table"], 1, "Transactions with measures are facts."),
  ("Relationships from dimension to fact are usually…", ["many-to-many", "one-to-many", "one-to-one", "none"], 1, "One dimension row relates to many fact rows."),
  ("Where do you clean and transform data before loading in Power BI?", ["DAX", "Power Query", "Report view", "Slicers"], 1, "Power Query is the ETL layer.")]),
("dax", "DAX measures", 4, ["powerbi_model"],
 """DAX measures are calculated at query time in the current filter context: `Total Sales = SUM(Sales[Amount])`.
CALCULATE changes the filter context: `South Sales = CALCULATE([Total Sales], Store[Region] = "South")`. Use DIVIDE instead of / to avoid divide-by-zero errors.
Time intelligence needs a date table: `Sales LY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Date'[Date]))`, and YoY % = DIVIDE([Total Sales] - [Sales LY], [Sales LY]). Prefer measures to calculated columns for aggregations.""",
 "DAX measure filter context lo calculate avtundi. CALCULATE filter context ni maarchutundi. Divide-by-zero kakunda DIVIDE vaadali. Last year sales ki SAMEPERIODLASTYEAR.",
 [("Which DAX function changes the filter context?", ["SUM", "CALCULATE", "RELATED", "FORMAT"], 1, "CALCULATE evaluates an expression in a modified filter context."),
  ("Why use DIVIDE instead of '/'?", ["Faster", "Handles divide-by-zero", "Rounds results", "Required for measures"], 1, "DIVIDE returns blank (or an alternate value) when the denominator is 0."),
  ("SAMEPERIODLASTYEAR needs…", ["a calculated column", "a proper date table", "DirectQuery", "a slicer"], 1, "Time intelligence relies on a continuous, marked date table.")]),
("ml_intro", "Machine learning basics", 6, ["pandas", "stats_inference"],
 """Supervised learning learns from labelled examples: regression predicts numbers (house price) and classification predicts categories (churn yes/no).
Always split data into train and test sets (or use cross-validation) so you measure performance on unseen data. Overfitting means great training scores but poor test scores.
Metrics: RMSE/MAE for regression; accuracy, precision, recall and F1 for classification, where recall matters when missing a positive is costly (fraud). In scikit-learn, use pipelines so preprocessing is fitted only on training data, which avoids leakage.""",
 "Regression numbers predict chestundi, classification categories. Train/test split tappakunda cheyyali. Overfitting ante train lo baaga, test lo worst. Fraud lanti cases lo recall important.",
 [("Predicting whether a customer will churn (yes/no) is…", ["regression", "classification", "clustering", "forecasting"], 1, "The target is a category."),
  ("High training accuracy but low test accuracy suggests…", ["underfitting", "overfitting", "data leakage fixed", "perfect model"], 1, "The model memorised the training data."),
  ("For fraud detection, missing a fraud case is costly, so focus on…", ["recall", "RMSE", "R²", "accuracy only"], 0, "Recall = share of actual frauds caught.")]),
("capstone", "Capstone project", 8, ["sql_window", "viz", "dax", "ml_intro"],
 """The capstone combines everything into a portfolio project: pick a business question, get and clean data (SQL, pandas), analyse it (statistics), build a dashboard (Power BI) or a model (ML), and present recommendations.
Structure the write-up as problem → data → actions → results → recommendations, and quantify impact ("cuts reporting time by 80%").
Publish the code on GitHub with a README, add screenshots, and prepare a 5-minute story for interviews: the question, the hardest problem you hit, and the decision your analysis supports.""",
 "Capstone lo anni skills kalipi oka business problem solve cheyyali: data clean, analysis, dashboard leda model, recommendations. GitHub lo README tho publish chesi 5-minute story ready cheyyandi.",
 [("A strong project write-up follows…", ["code → charts", "problem → data → actions → results → recommendations", "results only", "tools list"], 1, "It tells a business story end to end."),
  ("'Cut reporting time by 80%' is an example of…", ["a tool", "quantified impact", "a hypothesis", "a dataset"], 1, "Numbers make impact concrete."),
  ("For interviews, prepare to explain…", ["only the code", "the question, the hardest problem and the decision supported", "your font choices", "nothing"], 1, "Interviewers look for judgement and impact.")]),
]


def main():
    NOTES.mkdir(parents=True, exist_ok=True)
    for f in NOTES.glob("*.md"):
        f.unlink()
    syl, bank = [], []
    for i, (tid, title, hrs, pre, notes, te, qs) in enumerate(T, 1):
        syl.append({"id": tid, "order": i, "title": title, "hours": hrs, "prerequisites": pre})
        (NOTES / f"{i:02d}_{tid}.md").write_text(f"# {title}\n\n## Key ideas\n{notes}\n\n## Telugu summary (romanised)\n{te}\n")
        for k, (q, opts, ans, exp) in enumerate(qs, 1):
            bank.append({"id": f"{tid}_q{k}", "topic": tid, "question": q, "options": opts, "answer": ans, "explanation": exp})
    json.dump(syl, open(ROOT / "data" / "syllabus.json", "w"), indent=1)
    json.dump(bank, open(ROOT / "data" / "question_bank.json", "w"), indent=1)
    print(f"{len(syl)} topics ({sum(t['hours'] for t in syl)} h), {len(bank)} questions")


if __name__ == "__main__":
    main()
