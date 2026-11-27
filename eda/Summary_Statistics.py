import pandas as pd

df = pd.read_csv("data-raw/survey_raw.csv")

numeric_columns = df.select_dtypes(include="number").columns


# Calculate summary statistics for each numeric column
statistics = {}
for column in numeric_columns:
    values = df[column]
    statistics[column] = [
        values.mean().item(),
        values.median().item(),
        values.mode().iloc[0].item(),
        values.std().item(),
        (values.quantile(0.75) - values.quantile(0.25)).item(),
        (values.max() - values.min()).item(),
        (values.min().item(), values.max().item()) 
    ]

# Print summary statistics as a python dictionary
print(statistics)