# Allocating Interns to Projects: Comparing Matching Methods

*Bunty · 14 December 2026*

Live app: https://allocation-optimizer.onrender.com · Code and results: https://github.com/buntyedutainer/allocation-optimizer

## Abstract
I compared six ways of giving each student one project, using made-up data with ranked choices and limited places. Across 30 synthetic datasets, the optimal method changed average happiness by +0.87 points compared with the simple greedy method (95% interval +0.85 to +0.90), which was clearly higher. For the unhappiest 10% of students, the optimal method changed the average happiness by +0.79 (95% interval +0.68 to +0.90), which was clearly higher than under Greedy. About 28% of students lost more than one happiness point when moving from Greedy to Optimal, so a better average does not mean everyone gains. A rule written before looking at the results chose Cubed (p=3). Stress tests varied how scarce places were, how popular the favourite projects were, the number of students and the weights, to see which conclusions depend on the conditions. All data is made up, so the results show how the methods behave under my assumptions and not how a real programme would turn out.

## 1. The question
Programmes that place students in internships or projects usually have more people who want the popular options than there are
places. Someone has to decide who gets what. A simple approach is to go through the students one at a time and give each their
favourite project that still has space. This is easy to explain, but its result depends on who happens to stand first in line.
Another approach searches for the assignment with the best total outcome.

I wanted to find out three things: whether the optimal approach beats the simple one, who loses out when it does, and whether the
answers change when the conditions change. I also wanted to turn the work into a tool someone else could try.

## 2. Data and design choices
All data is synthetic, so no real people are involved. By default there are 40 students, 10 projects and 44 places. Each student
ranks their top 5 projects. Rank points are 1st choice = 10, 2nd = 8, 3rd = 6, 4th = 4 and 5th = 2. Each student also has skill
levels, and each project needs certain skills.

The **happiness score** for a student-project pair is 70% preference points plus 30% skill fit (from 0 for no match to 10 for a
perfect one). These weights, and the rank-to-points scale, are my choices. They decide who looks like a good match, so they are
choices about values and not facts about the world.

Every dataset comes from a random seed, so results can be repeated. Different sets of seeds were used for building the methods
(30 datasets for the main comparison), for choosing a method (30 datasets), and for checking the chosen method
(30 fresh datasets). A student is only placed on a project they listed, unless every listed project is full.

## 3. Methods
| Method | What it does |
|---|---|
| Random | Students in list order each get a random free project (a baseline) |
| Greedy | Students in list order each take the free project with their highest happiness score |
| Linear (p=1) | The assignment with the highest total happiness (Hungarian method, via SciPy) |
| Squared, Cubed, Fourth | The same search, but a student's shortfall from 10 is raised to a power, so very unhappy outcomes count more |
| Floor first | Raises the lowest score as high as it can go, then maximises the total |

Methods are compared on the same datasets, and each difference is reported with a 95% interval. The interval comes from
resampling the per-dataset differences 5,000 times: if it includes zero, I do not claim a difference.

## 4. Results

### 4.1 Optimal versus Greedy on 30 datasets
- **average happiness**: Optimal minus Greedy +0.87 (95% interval +0.85 to +0.90); Optimal was clearly better.
- **top-1 %**: Optimal minus Greedy +6.59 (95% interval +5.88 to +7.31); Optimal was clearly better.
- **top-3 %**: Optimal minus Greedy +12.19 (95% interval +11.09 to +13.29); Optimal was clearly better.
- **not on their list %**: Optimal minus Greedy -10.77 (95% interval -11.86 to -9.71); Optimal was clearly better.
- **worst rank**: Optimal minus Greedy +0.00 (95% interval +0.00 to +0.00); no clear difference.
- **lowest happiness**: Optimal minus Greedy +0.76 (95% interval +0.62 to +0.90); Optimal was clearly better.

| metric | good direction | average difference | 95% interval | Optimal better in | tied | clearly different? |
|---|---|---|---|---|---|---|
| average happiness | higher | 0.87 | 0.85 to 0.90 | 30 of 30 | 0 | yes |
| top-1 % | higher | 6.59 | 5.88 to 7.31 | 30 of 30 | 0 | yes |
| top-3 % | higher | 12.19 | 11.09 to 13.29 | 30 of 30 | 0 | yes |
| not on their list % | lower | -10.77 | -11.86 to -9.71 | 30 of 30 | 0 | yes |
| worst rank | lower | 0.0 | 0.00 to 0.00 | 0 of 30 | 30 | no |
| lowest happiness | higher | 0.76 | 0.62 to 0.90 | 29 of 30 | 0 | yes |

### 4.2 Fairness measures
- **average happiness**: Optimal minus Greedy +0.86 (95% interval +0.84 to +0.89); Optimal was clearly better.
- **bottom 10% average**: Optimal minus Greedy +0.79 (95% interval +0.68 to +0.90); Optimal was clearly better.
- **lowest happiness**: Optimal minus Greedy +0.77 (95% interval +0.63 to +0.90); Optimal was clearly better.
- **unhappy % (rank 4 or worse)**: Optimal minus Greedy -12.02 (95% interval -13.16 to -10.88); Optimal was clearly better.
- **worst rank**: Optimal minus Greedy +0.00 (95% interval +0.00 to +0.00); no clear difference.
- **spread (std)**: Optimal minus Greedy -0.13 (95% interval -0.17 to -0.09); Optimal was clearly better.

| measure | good direction | Optimal minus Greedy | 95% interval | Optimal better in | clearly different? |
|---|---|---|---|---|---|
| average happiness | higher | 0.86 | 0.84 to 0.89 | 30 of 30 | yes |
| bottom 10% average | higher | 0.79 | 0.68 to 0.90 | 30 of 30 | yes |
| lowest happiness | higher | 0.77 | 0.63 to 0.90 | 29 of 30 | yes |
| unhappy % (rank 4 or worse) | lower | -12.02 | -13.16 to -10.88 | 30 of 30 | yes |
| worst rank | lower | 0.0 | 0.00 to 0.00 | 0 of 30 | no |
| spread (std) | lower | -0.13 | -0.17 to -0.09 | 28 of 30 | yes |

Comparing each student's Optimal outcome with the average of what Greedy would have given them over many line-ups, about
42% of students gained more than one happiness point and about 28% lost more than one. Even when the total improves,
some students are worse off.

### 4.3 Changing the rule
Each method compared with Linear on 30 design datasets (changes in happiness points):

- **Squared (p=2)**: unhappiest 10% +0.26 (95% interval +0.19 to +0.33); average happiness -0.05 (-0.06 to -0.04).
- **Cubed (p=3)**: unhappiest 10% +0.34 (95% interval +0.27 to +0.42); average happiness -0.10 (-0.12 to -0.08).
- **Fourth (p=4)**: unhappiest 10% +0.41 (95% interval +0.33 to +0.49); average happiness -0.14 (-0.17 to -0.12).
- **Floor first**: unhappiest 10% +0.42 (95% interval +0.34 to +0.51); average happiness -0.08 (-0.10 to -0.05).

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

The method was chosen by a rule written before looking at these results: among the methods whose average happiness was at most
0.3 below Linear's,
choose the one with the highest average for the unhappiest 10%, and prefer the simpler method if two are very close. This selected
**Cubed (p=3)**. On 30 fresh datasets that were not used to choose it, Cubed (p=3) changed the average of the unhappiest 10% by +0.40 (95% interval +0.33 to +0.48) and the average happiness by -0.09 (-0.11 to -0.08), compared with Linear.

### 4.4 Stress tests
I changed one setting at a time (places per student, how strongly students share the same favourites, number of students, and
the weight on preference) and repeated the comparisons across 19 scenarios. Number of scenarios in which each conclusion held:

- Linear beats Greedy on average happiness: clearly true in 19 of 19 scenarios, unclear in 0, reversed in 0.
- Squared raises the average of the unhappiest 10% compared with Linear: clearly true in 18 of 19 scenarios, unclear in 1, reversed in 0.
- Squared lowers average happiness compared with Linear (the cost of protecting the unhappiest): clearly true in 18 of 19 scenarios, unclear in 1, reversed in 0.
- Floor first raises the lowest student's happiness compared with Linear: clearly true in 18 of 19 scenarios, unclear in 1, reversed in 0.

| comparison | holds | unclear | reversed |
|---|---|---|---|
| A. Linear − Greedy (average) | 19 | 0 | 0 |
| B. Squared − Linear (bottom 10%) | 18 | 1 | 0 |
| C. Squared − Linear (average) | 18 | 1 | 0 |
| D. Floor − Linear (lowest student) | 18 | 1 | 0 |

Scenarios where "Linear beats Greedy" did not clearly hold: none.
Scenarios where "Squared raises the unhappiest 10%" did not clearly hold: w_pref = 1.
Each tested scenario used the same synthetic datasets for every method, so the comparisons are fair, but the scenarios share
random seeds and are not fully independent evidence.

## 5. Fairness
Fairness has several definitions, and a programme has to choose one. I measured outcomes only: the average, the average of the
unhappiest 10%, the lowest score, the share of students with their 4th or 5th choice or worse, and who gains and loses when the
method changes. I did not measure other ideas such as whether any student would prefer another student's project.

I also checked whether students with different skill levels were treated differently, because 30% of the happiness score comes
from skill fit:

- Under Greedy, the average rank received by low-skills students minus that of high-skills students was -0.02 (95% interval -0.09 to +0.04); the interval includes zero, so the data do not show a clear difference between the groups.
- Under Optimal, the average rank received by low-skills students minus that of high-skills students was -0.29 (95% interval -0.55 to -0.04); low-skills students clearly received better-ranked projects.

Under Greedy, a student's place in the line matters, and it has nothing to do with merit. The optimal methods do not use a line-up,
so that source of unfairness disappears, but they have their own: they can ask a few students to accept a worse outcome to
improve the total. Changing the rule (4.3) shows that protecting the unhappiest students has a price, which can be measured.

## 6. The application
The tool is a web app built with Gradio and hosted on Render's free plan at https://allocation-optimizer.onrender.com. A visitor can generate fake data and choose
a method, or upload two small CSV files (ranked choices, and places per project). The app shows who got which project, the fairness
numbers, a chart, and a plain-language explanation of why a chosen student got their project. A "compare" button runs all the
methods on the same data.

The logic lives in a separate file from the web page, so it could be tested on its own. Before deploying, I recorded what the app
should show for one fixed input, and after deploying I checked that the live app showed the same numbers. The free plan puts the
app to sleep after a quiet period, so the first visit can take about 30 seconds. Seven basic automated checks live in the
repository's `tests` folder.

## 7. Limits
- The data is made up, and real preferences may look quite different.
- The weights and the rank-to-points scale are my choices, and different choices would change who looks like a good match.
- Fairness has several definitions, and I measured only some of them.
- The results come from a limited number of datasets, and the stress-test scenarios share random seeds.
- Uploaded data uses preference points only, because the uploaded format has no skill information.
- The public app runs on a shared free server, with no logins and no limit on how often it can be used. It should not be given real
  personal data.
- A real programme needs human review of every allocation. This tool supports a decision and does not make one.

## 8. Use of AI tools
I built this project with help from an AI assistant (Claude, by Anthropic), which explained ideas and drafted code that I ran in
Google Colab. I tested the code, compared the app's live results with known answers, and generated the numbers in this report
directly from my own result files. The report's wording follows what those numbers show. The weights and the rule for choosing a method were
decisions I made and recorded.

## 9. Conclusion
On made-up data, the optimal method's change in average happiness compared with Greedy was clearly higher (+0.87 points, 95% interval +0.85 to +0.90). For the unhappiest 10% of students, the optimal method changed the average happiness by +0.79 (95% interval +0.68 to +0.90), which was clearly higher than under Greedy. Moving from Greedy to Optimal, about 42% of students gained more than one happiness point and about 28% lost more than one, so the benefit is not shared evenly. The rule written in advance selected Cubed (p=3). On 30 fresh datasets that were not used to choose it, Cubed (p=3) changed the average of the unhappiest 10% by +0.40 (95% interval +0.33 to +0.48) and the average happiness by -0.09 (-0.11 to -0.08), compared with Linear. The conclusion that Linear beats Greedy on average held clearly in 19 of 19 stress-test scenarios. I can't say how these methods would do with real students: the data is made up, the weights are my choices, and I measured only some of the possible definitions of fairness.

## Reproducibility
The code, notebooks, result files, tests, and deployment notes are in the repository. Every number in this report comes from the
files in the `results` folder, and every dataset comes from a recorded random seed.

## References
Kuhn, H. W. (1955). The Hungarian method for the assignment problem. *Naval Research Logistics Quarterly*, 2(1-2), 83-97.
SciPy: `scipy.optimize.linear_sum_assignment`. Gradio. Render.
