# coding-agent-bench

Public coding-agent benchmarks. `main` is the catalog. Each problem lives on its own `bench/…` branch, including the starter, requirements, and tests.

## Benchmarks

| ID | Branch | Task |
| --- | --- | --- |
| ORD-CSV-01 | [`bench/ord-csv-01-starter`](https://github.com/henrywork02/coding-agent-bench/tree/bench/ord-csv-01-starter) | Add CSV export to a FastAPI, React, and SQLite order list. Status and date filters and paging already work. Export every order that matches the current filter, not only the current page. Python 3.12, Node.js 22. |
| ORD-CSV-02 | [`bench/ord-csv-02-starter`](https://github.com/henrywork02/coding-agent-bench/tree/bench/ord-csv-02-starter) | Add line-item CSV export to a FastAPI, React, and SQLite order list. Status and date filters and paging already work. Export every matching order as the line items included in that order total, not only the current page. Python 3.12, Node.js 22. |

Open a problem by checking out its branch. Requirements are in `TASK.md` on that branch.

```bash
# ORD-CSV-01
git checkout bench/ord-csv-01-starter

# ORD-CSV-02
git checkout bench/ord-csv-02-starter
```
