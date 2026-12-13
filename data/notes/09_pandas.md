# pandas data wrangling

## Key ideas
pandas works with DataFrames (tables) and Series (columns). Load with `pd.read_csv`, inspect with `.head()`, `.info()` and `.describe()`.
Select with `.loc[rows, cols]` (labels) and `.iloc` (positions); filter with boolean masks: `df[df.city == "Hyderabad"]`.
Clean: `.isna().sum()` counts missing values, `.fillna()` / `.dropna()` handle them, and `.drop_duplicates()` removes duplicates. Summarise with `df.groupby("region").agg(total=("sales", "sum"))`. Combine tables with `pd.merge(a, b, on="id", how="left")`.

## Telugu summary (romanised)
pandas lo DataFrame ante table. loc labels tho, iloc positions tho select chestundi. groupby tho summary, merge tho rendu tables join chestam. isna().sum() missing values count istundi.
