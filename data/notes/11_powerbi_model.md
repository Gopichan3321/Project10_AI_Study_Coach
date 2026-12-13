# Power BI data modelling

## Key ideas
Power BI connects to sources and cleans them in Power Query (each step is recorded and repeatable). Load data into a star schema: a central fact table (sales transactions) surrounded by dimension tables (date, product, customer, store).
Relationships are usually one-to-many from dimension to fact, with single-direction filters. Mark a proper date table to enable time intelligence.
A good model keeps facts narrow and dimensions descriptive, hides technical columns, and avoids many-to-many relationships unless they are truly needed.

## Telugu summary (romanised)
Power BI lo star schema: madhyalo fact table (sales), chuttu dimension tables (date, product, customer). Relationships one-to-many. Date table ni mark cheyyali.
