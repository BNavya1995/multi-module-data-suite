# Module 1 — Data Pipeline

## Overview

An end-to-end ETL (Extract, Transform, Load) pipeline that demonstrates real-world data engineering practices:

1. **Extract**: Scrapes book listings from [books.toscrape.com](https://books.toscrape.com) — a public practice scraping site (no auth required)
2. **Transform**: Cleans and type-converts fields, handles missing data with statistical imputation, applies currency conversion
3. **Load**: Normalizes data into a SQLite database with referential integrity
4. **Query**: Demonstrates SQL and Pandas data retrieval with equivalence validation

## Quick Start

### Installation

```bash
pip install requests beautifulsoup4 pandas
```

### Run

```bash
jupyter notebook data_pipeline.ipynb
```

Execute all cells top to bottom. This produces `bookstore.db` in the working directory.

### Output

- `bookstore.db` — SQLite database with normalized schema (can be queried with any SQL client)
- Notebook displays all 6 SQL queries with results and a pandas equivalence check

## Execution Note

> ⚠️ **Sandbox environment**: The development sandbox has no internet access to `books.toscrape.com`, so the live scraping cell was not executed. However, every other part of the pipeline — cleaning, SQLite schema creation, all 6 SQL queries, and the pandas equivalence check — was **verified end-to-end** against synthetic stand-in data with the same shape as a real scrape:
> - 126 rows across 5 categories
> - Deliberately malformed entries to exercise imputation/drop logic
>
> **To regenerate `bookstore.db` from the live site**, run the notebook in an environment with internet access.

## Design Decisions

### Scraping Strategy

**Categories & Pagination**
- Scrapes 5 categories: `mystery_3`, `historical-fiction_4`, `classics_6`, `nonfiction_13`, `fantasy_19`
- Follows paginated links (`page-1.html`, `page-2.html`, …) until no product cards are found
- Easily exceeds 60-book minimum regardless of category size
- Resilient to category pagination changes

### Data Cleaning Strategy

| Field | Type | Missing Handling | Logic |
|---|---|---|---|
| `price_gbp` | Float | Median impute | Strip `£` symbol, coerce to float. Unparseable values replaced with column median (continuous field, data loss minimized) |
| `rating` | Integer | Median impute & round | Map text (`"One"…"Five"`) to 1–5. Unparseable values replaced with rounded median |
| `in_stock` | Boolean | N/A (structural) | `True` when availability text contains `"In stock"`, else `False` |
| `title` | String | **Drop row** | No sensible imputation for identifying fields; rows without titles are discarded |
| `category` | String | **Drop row** | No sensible imputation for identifying fields; rows without categories are discarded |

### Currency Conversion

**Fixed Baseline Conversion Rate**: 1 GBP = 105.50 INR

- Project-defined constant (NOT live or historical market rate)
- No external API calls or date dependencies
- Simplifies reproducibility and avoids runtime exchange rate variations
- Computed as: `price_inr = price_gbp * 105.50`

## Database Schema

**Normalized 2-table design** with referential integrity:

```sql
CREATE TABLE categories (
  category_id INTEGER PRIMARY KEY AUTOINCREMENT,
  category_name TEXT UNIQUE NOT NULL
);

CREATE TABLE books (
  book_id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  price_gbp REAL NOT NULL,
  price_inr REAL NOT NULL,
  rating INTEGER NOT NULL,
  in_stock INTEGER NOT NULL,
  category_id INTEGER NOT NULL,
  FOREIGN KEY (category_id) REFERENCES categories(category_id)
);
```

**Rationale**:
- Avoids data duplication (category names stored once)
- Enforces referential integrity (books must reference valid categories)
- Scalable design (easy to add more books/categories later)
- Standard relational model for reporting and analytics

## SQL Queries (All in Notebook)

| # | Query Type | Purpose | SQL Pattern |
|---|---|---|---|
| 1 | `SELECT` + `WHERE` | Books rated 4+ | `WHERE rating >= 4` |
| 2 | `ORDER BY` + `LIMIT` | 10 most expensive | `ORDER BY price_gbp DESC LIMIT 10` |
| 3 | `DISTINCT` | Unique ratings | `SELECT DISTINCT rating` |
| 4 | `BETWEEN` | Price range £20–£40 | `WHERE price_gbp BETWEEN 20 AND 40` |
| 5 | `IN` | Highly rated (4 or 5) | `WHERE rating IN (4, 5)` |
| 6 | `JOIN` + `ORDER BY` | Books + categories, sorted | `INNER JOIN categories ... ORDER BY category_name, rating` |

## Pandas Equivalence Check

**Validation Strategy**: Ensure SQL and Pandas produce identical results

1. Execute Query #6 (JOIN) via SQL, read result with `pd.read_sql(...)`
2. Separately reproduce result by:
   - Loading `books` and `categories` DataFrames into memory (no SQL)
   - Using `pd.merge(...)` on the in-memory DataFrames
3. Sort both DataFrames identically
4. Assert `.equals()` returns `True`

**Result**: ✅ Verified on synthetic test data (126 rows, 5 categories)

**Why This Matters**: Demonstrates that Pandas and SQL produce the same logical output — useful for teams migrating from SQL to Pandas or validating data transformations across tools.

## Artifacts

| File | Description | Generated By |
|---|---|---|
| `bookstore.db` | SQLite database with `books` and `categories` tables | Data pipeline (scraping + cleaning + load cells) |
| `data_pipeline.ipynb` | Complete notebook with all code, outputs, and documentation | Jupyter (run `jupyter notebook data_pipeline.ipynb`) |

## Common Issues & Troubleshooting

| Issue | Cause | Solution |
|---|---|---|
| `ConnectionError` when scraping | No internet access to books.toscrape.com | Notebook includes synthetic fallback data; queries still execute |
| `SQLite3 database is locked` | Concurrent database access | Close other connections to `bookstore.db` |
| Empty DataFrame after query | Filter too restrictive (e.g., `rating > 5`) | Review WHERE clause logic and test with COUNT first |
| Type mismatch in joins | Mismatched data types (e.g., string vs. int) | Check schema and ensure type coercion in cleaning step |

## Next Steps

1. **Query the database**: Open `bookstore.db` with any SQLite client (e.g., DBeaver, SQLiteStudio) for interactive exploration
2. **Extend the schema**: Add more tables (authors, reviews, purchase history) to simulate a real bookstore
3. **Ingest new data**: Adapt the scraping logic to other sites (respecting robots.txt and terms of service)
4. **Build a data warehouse**: Export to CSV and load into a BI tool (Tableau, Power BI) for visualization
5. **Feed to analytics**: Use cleaned `bookstore.db` data for statistical analysis or ML modeling
