import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

#Load the dataset
df = pd.read_csv("data-raw/survey_raw.csv")

#Set a clean background for plots
sns.set_theme(style="whitegrid")

# RQ1: Does perceived fairness of the grading scheme differ between exam-heavy and non exam-heavy courses?
plt.figure(figsize=(8, 5))

fairness_df = pd.melt(df, value_vars=["fairness_exam_heavy", "fairness_non_exam"], 
                      var_name="Course_Structure", value_name="Fairness_Score")

sns.boxplot(x="Course_Structure", y="Fairness_Score", data=fairness_df, palette="Set2")

plt.title("Perceived Fairness: Exam-Heavy vs Non Exam-Heavy")
plt.xlabel("Course Structure")
plt.ylabel("Fairness Score")
plt.tight_layout()
plt.savefig("rq1_fairness_bloxplot.png")
plt.xticks(
    ticks=[0, 1], labels=["Exam-Heavy", "Non Exam-Heavy"]
)
plt.show()

# RQ2: Is there a positive relationship between exam weight and stress level?
plt.figure(figsize=(8,5))

sns.regplot(x="competing_deadlines", y="stress_level_exam_heavy", data=df, 
            scatter_kws={"alpha": 0.6}, line_kws={"color": "blue"})

plt.title("Competing Deadlines vs Stress Level (Exam-Heavy)")
plt.xlabel("Competing Deadlines")
plt.ylabel("Stress Level (Exam-Heavy)")
plt.tight_layout()
plt.savefig("rq2_stress_scatterplot.png")
plt.show()

# RQ3: Does deadline spacing correlate with study routine?
#1. Contingency Table
contingency_table = (pd.crosstab(df["deadline_distribution"], df["study_routine"], 
                                normalize="index") * 100)
print("--- RQ3 Contingency Table (%) ---")
print(contingency_table.round(2))

#2. Visualize with a Grouped Bar Chart
contingency_table.plot(kind="bar", figsize=(9, 5), width=0.8)
plt.title("Study Routine Proportions by Deadline Distribution")
plt.xlabel("Deadline Distribution Pattern")
plt.ylabel("Percentage (%)")
plt.legend(title="Study Routine", labels=["Concentrated Prior to Tests", "Consistent Weekly", "Varies by Workload", "Cram Day Before"], bbox_to_anchor=(1.05,1), loc="upper left")
plt.tight_layout()
plt.savefig("rq3_study_routine_barchart.png")
plt.xticks(
    ticks=[0, 1, 2],
    labels=["Clustered", "Spread Evenly", "Varies by Course"],
    rotation=0,
)
plt.show()

# RQ4: Do students report higher grades in exam-heavy vs non-exam heavy courses
plt.figure(figsize=(8,5))

grades_df = pd.melt(df, value_vars=["expected_grade_exam_heavy", "expected_grade_non_exam"], 
                      var_name="Course_Structure", value_name="Expected_Grade")

sns.boxplot(x="Course_Structure", y="Expected_Grade", data=grades_df, palette="Set2")

plt.title("Expected Grades: Exam-Heavy vs Non Exam-Heavy")
plt.xlabel("Course Structure")
plt.ylabel("Expected Grade (%)")
plt.tight_layout()
plt.savefig("rq4_grades_boxplot.png")
plt.xticks(
    ticks=[0, 1], labels=["Exam-Heavy", "Non Exam-Heavy"]
)
plt.show()