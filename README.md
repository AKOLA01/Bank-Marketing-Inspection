# Bank Marketing Inspection

## Project Overview
Exploratory data analysis (EDA) of the `bankmarketing.csv` dataset to understand customer demographics, campaign contact patterns, macroeconomic indicators, and term deposit subscription behavior (`y`).

## Dataset
- **File:** `bankmarketing.csv` (41,188 records, 21 columns)
- **Features:** Customer attributes (`age`, `job`, `marital`, `education`, `default`, `housing`, `loan`), campaign details (`contact`, `month`, `day_of_week`, `duration`, `campaign`, `pdays`, `previous`, `poutcome`), macroeconomic indicators (`emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`), and target variable (`y`).

## Analysis Performed (`Bank_Marketing_Inspection_test.ipynb`)
- Data loading and initial inspection (`df.head()`, `df.info()`, `df.describe()`)
- Target variable (`y`) distribution visualization with `seaborn.countplot`
- Correlation matrix heatmap of numerical features with `seaborn.heatmap`
- Reproducible dataset-quality checks for schema, missing values, duplicates, target labels and `unknown` categories

Run the data-quality audit and its offline tests:

```bash
python inspect_data.py
python -m unittest discover -s tests -v
```

The audit writes `outputs/data_quality.json`. It reports findings without silently changing the source CSV and exits with a non-zero status when the expected schema or target labels are invalid.

## Tools & Libraries
- Python
- Jupyter Notebook
- pandas
- seaborn
- matplotlib

## Setup and Run

1. Create and activate a Python virtual environment.
2. Install the project dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Start JupyterLab from the repository root:
   ```bash
   jupyter lab
   ```
4. Open `Bank_Marketing_Inspection_test.ipynb` and run the cells in order. Keep `bankmarketing.csv` in the repository root so the notebook's relative file path resolves.

## Project Files
- `Bank_Marketing_Inspection_test.ipynb` — Exploratory data analysis notebook
- `bankmarketing.csv` — Bank marketing campaign dataset
- `inspect_data.py` — Reproducible CSV quality audit
- `tests/test_inspect_data.py` — Offline tests using synthetic data
- `outputs/data_quality.json` — Generated report (not committed)
- `README.md` — Project documentation

## Author
Abdullah Kola

GitHub: https://github.com/AKOLA01
