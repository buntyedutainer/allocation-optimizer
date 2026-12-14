# Allocating Interns to Projects: Comparing Matching Methods

*Bunty_Deb · 14/12/2026*

## 1. The question
[[2 to 3 sentences: why allocating people to limited places is hard, and what you wanted to find out. For example: does an optimal method beat a simple one, and who pays the price?]]

## 2. Data and design choices
All data is synthetic: 40 students, 10 projects and 44 places by default. Each student ranks their top 5 projects. The
**happiness score** is 70% preference points (1st choice = 10, 2nd = 8, 3rd = 6, 4th = 4, 5th = 2) plus 30% skill fit.
These weights are my choices. Random seeds make every dataset repeatable.
[[Why you chose these settings, and one thing that would change if the weights were different.]]

## 3. Methods
Greedy, Linear (maximum total happiness), Squared, Cubed, Fourth (low scores count more) and Floor first (raise the lowest
score first). Results are compared on the same datasets, and each difference is reported with a 95% interval.

## 4. Results

### 4.1 Optimal versus Greedy, 30 datasets
| metric | good direction | average difference | 95% interval | Optimal better in | tied | clearly different? |
|---|---|---|---|---|---|---|
| average happiness | higher | 0.87 | 0.85 to 0.90 | 30 of 30 | 0 | yes |
| top-1 % | higher | 6.59 | 5.88 to 7.31 | 30 of 30 | 0 | yes |
| top-3 % | higher | 12.19 | 11.09 to 13.29 | 30 of 30 | 0 | yes |
| not on their list % | lower | -10.77 | -11.86 to -9.71 | 30 of 30 | 0 | yes |
| worst rank | lower | 0.0 | 0.00 to 0.00 | 0 of 30 | 30 | no |
| lowest happiness | higher | 0.76 | 0.62 to 0.90 | 29 of 30 | 0 | yes |

### 4.2 Fairness measures
| measure | good direction | Optimal minus Greedy | 95% interval | Optimal better in | clearly different? |
|---|---|---|---|---|---|
| average happiness | higher | 0.86 | 0.84 to 0.89 | 30 of 30 | yes |
| bottom 10% average | higher | 0.79 | 0.68 to 0.90 | 30 of 30 | yes |
| lowest happiness | higher | 0.77 | 0.63 to 0.90 | 29 of 30 | yes |
| unhappy % (rank 4 or worse) | lower | -12.02 | -13.16 to -10.88 | 30 of 30 | yes |
| worst rank | lower | 0.0 | 0.00 to 0.00 | 0 of 30 | no |
| spread (std) | lower | -0.13 | -0.17 to -0.09 | 28 of 30 | yes |

On average 42% of students gained more than one happiness point when moving from Greedy to Optimal, and
28% lost more than one.
[[What this says about who benefits and who loses.]]

### 4.3 Changing the rule
| method | measure | change vs Linear | 95% interval | clearly different? |
|---|---|---|---|---|
| Squared (p=2) | average happiness | -0.05 | -0.06 to -0.04 | yes |
| Squared (p=2) | bottom 10% average | 0.26 | 0.19 to 0.33 | yes |
| Squared (p=2) | lowest happiness | 0.44 | 0.31 to 0.59 | yes |
| Squared (p=2) | unhappy % (rank 4 or worse) | -0.5 | -1.25 to 0.17 | no |
| Cubed (p=3) | average happiness | -0.1 | -0.12 to -0.08 | yes |
| Cubed (p=3) | bottom 10% average | 0.34 | 0.27 to 0.42 | yes |
| Cubed (p=3) | lowest happiness | 0.55 | 0.43 to 0.69 | yes |
| Cubed (p=3) | unhappy % (rank 4 or worse) | 0.92 | 0.00 to 1.92 | yes |
| Fourth (p=4) | average happiness | -0.14 | -0.17 to -0.12 | yes |
| Fourth (p=4) | bottom 10% average | 0.41 | 0.33 to 0.49 | yes |
| Fourth (p=4) | lowest happiness | 0.66 | 0.53 to 0.79 | yes |
| Fourth (p=4) | unhappy % (rank 4 or worse) | 2.42 | 1.33 to 3.58 | yes |
| Floor first | average happiness | -0.08 | -0.10 to -0.05 | yes |
| Floor first | bottom 10% average | 0.42 | 0.34 to 0.51 | yes |
| Floor first | lowest happiness | 0.78 | 0.64 to 0.92 | yes |
| Floor first | unhappy % (rank 4 or worse) | 1.92 | 0.92 to 3.00 | yes |

The method chosen by the rule written in advance was **Cubed (p=3)**.
[[Whether the fairness gain was worth its cost in average happiness, and how it held up on fresh datasets (see the README results).]]

### 4.4 Stress tests
Number of tested scenarios in which each conclusion held:

| comparison | holds | unclear | reversed |
|---|---|---|---|
| A. Linear − Greedy (average) | 19 | 0 | 0 |
| B. Squared − Linear (bottom 10%) | 18 | 1 | 0 |
| C. Squared − Linear (average) | 18 | 1 | 0 |
| D. Floor − Linear (lowest student) | 18 | 1 | 0 |

[[Which conclusion was most robust, which was least, and under what conditions a fairer rule matters.]]

## 5. The app
The app is live at https://allocation-optimizer.onrender.com on a free Render web service, so the first visit after a quiet period can take about 30 seconds.
[[Describe the app in 3 or 4 sentences, add one screenshot, and say how you checked the live version against known answers.]]

## 6. Limits
- The data is made up. Real preferences may look quite different.
- The weights and the rank-to-points scale are my choices.
- Fairness has several definitions, and I measured only some of them.
- Thirty datasets give a limited picture, and the stress-test checks share seeds, so they are not fully independent.
- The public app runs on a shared free server, with no logins and no limit on how often it is used.
- [[Add one limit of your own.]]

## 7. Conclusion
[[4 to 5 sentences answering your original question, using only the numbers above. Say what you found, how sure you are, and what you could not show.]]

## References
Kuhn, H. W. (1955). The Hungarian method for the assignment problem. *Naval Research Logistics Quarterly*, 2(1-2), 83-97.
SciPy: `scipy.optimize.linear_sum_assignment`. Gradio. Render.

*Generated numbers come from the files in `results/`.*

