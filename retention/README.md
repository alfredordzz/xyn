# Who comes back?

Customer retention at an online gift shop, from 1,067,371 real transactions, in PostgreSQL. **[Read the report (PDF, 3 pages)](report.pdf)**

![Whom to contact](charts/4_benchmark.png)

- **26% of silent customers order again within 90 days with nobody asking**, and 35% in the autumn. Any win-back campaign has to beat that.
- **If only one in five can be contacted, pick the ones who had spent the most:** that list held 56% of the money silent customers went on to spend. The most recent buyers held 33%.
- **A logistic model did not beat simple rules**, so the recommendation is a rule.
- **What is missing is an experiment.** The report says how large it has to be.

## How it works

| File | What it does |
|---|---|
| `sql/01_load.sql` | Raw data, as published |
| `sql/02_clean.sql` | Every rule about the data: 22,523 repeated rows, cancellations matched to purchases, what counts as an order |
| `sql/03_retention.sql` | Monthly cohorts |
| `sql/04_activation.sql` | Second order within 90 days, by first basket |
| `sql/05_reactivation.sql` | Who comes back after a silence |
| `sql/06_benchmark.sql` | Rules for picking customers, measured against hindsight |
| `sql/07_checks.sql` | Stops if something that must be true is not |
| `analyze.py` | Intervals, a logistic model, and the size of the next experiment |
| `test_against_pandas.py` | The main counts again without SQL, to compare |

Things that would have given a wrong answer:

- **The file repeats nine days.** It joins two yearly extracts that both contain 1 to 9 December 2010.
- **The first cohort is not new customers.** The data starts in December 2009, so that month includes people who already bought before.
- **The last month is not a month.** December 2011 stops on the 9th.
- **Ninety days have to fit before the data ends.** Otherwise "has not returned" really means "not known yet".

## Run it

```
pip install -r requirements.txt
git clone --depth 1 https://github.com/allanvc/onlineretail2 data/src
python3 get_data.py
createdb retention
for f in sql/*.sql; do psql -d retention -v ON_ERROR_STOP=1 -f $f; done
python3 analyze.py && python3 charts.py && python3 report.py
pytest test_against_pandas.py
```

It takes about three minutes with PostgreSQL 16. The connection uses the usual `PG*` variables.

Data: Chen, D. (2012). *Online Retail II*. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D (CC BY 4.0). It is not copied here. Directed by Alfredo Rodríguez Villarreal, with code written with Claude Code.
