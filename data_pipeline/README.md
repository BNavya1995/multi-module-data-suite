# Module 1 — Data Pipeline

Scrapes book listings from [books.toscrape.com](https://books.toscrape.com) (a public
scraping-practice site — no login/API key/paid tier), cleans and type-converts the
fields, applies a fixed GBP→INR conversion rate, loads the result into a normalized
SQLite database, and runs SQL + pandas queries against it.

## Install & run

```bash
pip install requests beautifulsoup4 pandas
jupyter notebook data_pipeline.ipynb
```

Run all cells top to bottom. This produces `bookstore.db` in the working directory.

> **Note on this submission's execution environment:** the sandbox used to prepare
> this repo does not have network access to `books.toscrape.com`, so the scraping
> cell itself could not be executed here. Every other part of the pipeline —
> cleaning, the SQLite schema, all 6 SQL queries, and the `pd.read_sql` /
> `pd.merge` equivalence check — was verified end-to-end against synthetic
> stand-in data with the same shape as the real scrape (126 rows across 5
> categories, including a deliberately malformed row to exercise the
> imputation/drop paths). Run the notebook in an environment with normal
> internet access to regenerate `bookstore.db` from the live site.

## Design decisions

- **Categories & pagination**: scrapes `mystery_3`, `historical-fiction_4`,
  `classics_6`, `nonfiction_13`, and `fantasy_19`, following each category's
  pagination (`page-1.html`, `page-2.html`, …) until a page returns no product
  cards. This comfortably clears the 60-book / 3-category minimum regardless of
  how many books happen to be in any one category.
- **`price_gbp`**: `£` symbol stripped, coerced to float. Unparseable values are
  **median-imputed** — price is a continuous numeric field, so the median is a
  reasonable stand-in and imputing avoids throwing away an otherwise-good row
  over a formatting quirk.
- **`rating`**: text word (`One`…`Five`) mapped to integer 1–5. Unparseable
  values are median-imputed and rounded to the nearest int, for the same reason
  as price.
- **`in_stock`**: boolean, `True` when the availability text contains "In stock".
- **Dropped instead of imputed**: rows missing `title` or `category`. These are
  identifying fields, not numeric measurements — there's no sensible value to
  impute, so the row is dropped instead.
- **`price_inr`**: fixed baseline conversion, **1 GBP = 105.50 INR** — an
  artificial, project-defined constant (not a live or historical market rate),
  computed as `price_gbp * 105.50`. No network call or date reference is used
  for this conversion.

## Schema

```sql
categories(category_id INTEGER PRIMARY KEY, category_name TEXT UNIQUE)
books(book_id INTEGER PRIMARY KEY, title TEXT, price_gbp REAL, price_inr REAL,
      rating INTEGER, in_stock INTEGER, category_id INTEGER REFERENCES categories(category_id))
```

## SQL queries (all present with printed output in the notebook)

1. `SELECT` / `WHERE` — books rated 4+
2. `ORDER BY` + `LIMIT` — 10 most expensive books
3. `DISTINCT` — distinct ratings present
4. `BETWEEN` — books priced £20–£40
5. `IN` — books rated 4 or 5
6. `JOIN` — every book with its category name, ordered by category then rating

## pandas equivalence check

The JOIN query's result is read back with `pd.read_sql(...)` and separately
reproduced with `pd.merge(...)` directly on the in-memory `books`/`categories`
DataFrames (no SQL). After sorting both the same way, the notebook asserts
`.equals()` between the two — verified `True` against the synthetic test data
described above.
