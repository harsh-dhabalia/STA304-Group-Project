from scipy.stats import shapiro
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import probplot
from scipy.stats import levene
df = pd.read_csv("data-raw/survey_raw.csv")

# Normality of paired differences
differences = df["fairness_exam_heavy"] - df["fairness_non_exam"]
differences = differences.dropna()

# Shapiro-Wilk test
stat, p_value = shapiro(differences)

print("Shapiro-Wilk statistic:", stat)
print("p-value:", p_value)

if p_value > 0.05:
    print("No significant evidence against normality.")
else:
    print("Evidence that the differences are not normally distributed.")

# Q-Q plot


probplot(differences, dist="norm", plot=plt)
plt.title("Q-Q Plot of Paired Fairness Differences")
plt.show()

group1 = df["fairness_exam_heavy"].dropna()
group2 = df["fairness_non_exam"].dropna()

stat, p_value = levene(group1, group2)

print("Levene statistic:", stat)
print("p-value:", p_value)

if p_value > 0.05:
    print("Homogeneity of variance assumption is satisfied.")
else:
    print("Evidence that the group variances differ.")