# Learning log

Project: Internship Allocation Optimizer · Bunty · 14 December 2026

## Project notes
I first started an AI research agent project, but stopped because it had too many new ideas for my level. I chose this project
instead: a smaller problem with a clear question, built in 12 days with at most two new ideas a day.

## Day by day
| Day | What I built | One thing I learned | A question worth revisiting |

|---|---|---|---|

| 1 | A 4-student example, a greedy method, and a brute-force search for the best assignment | Giving everyone their favourite free project one by one can give a worse total than the best assignment | Why does brute force stop working as groups grow? |
| 2 | Fake students, projects, skills and ranked preferences, built from a seed | A seed makes random data repeatable, and data must be checked before building on it | Which projects had more first choices than places? |
| 3 | One happiness score for every student-project pair | The weights are choices about values, not facts | How would the table change if skills counted for 90%? |
| 4 | Random and greedy matching with capacities, and three ways to measure results | Under greedy, a student's place in line decides who does well | What does the worst rank show that the average hides? |
| 5 | The optimal method (Hungarian algorithm on a table of seats) | Optimal means best for the number you chose to maximise | Why is the total the same whatever order the students are listed in? |
| 6 | A fair comparison on 30 datasets with 95% intervals | One dataset can mislead, so compare on the same datasets and report the spread | What can I say when an interval includes zero? |
| 7 | Fairness measures, winners and losers, and skill groups | A better average can still leave some students behind | Is a method fair if some students lose more than a point? |
| 8 | Changed objectives, a rule written in advance, and a check on fresh datasets | Fairness has a price that can be measured, and the rule should be set before looking | Why test the chosen method on separate datasets? |
| 9 | Stress tests over four settings | Conclusions can depend on conditions such as how scarce places are | Does holding in every tested scenario prove it holds for real students? |
| 10 | A Gradio app with an upload mode, explanations and a comparison view | Keep the logic separate from the web page, so it can be tested alone | Why does the explanation differ for Greedy and for the optimal methods? |
| 11 | Deployment. Hugging Face no longer offers free Gradio hosting, so I used Render's free plan | A deployed app is a second copy of the code, so test it against known answers | What does the free plan's sleeping mean for people who open the link? |
| 12 | README, report, tests and licence | Every number in a write-up should trace back to a file | What is the difference between no difference found and no difference exists? |

## Skills practised
Python (pandas, NumPy, Matplotlib), optimisation with SciPy, bootstrap confidence intervals, designing a fair comparison,
fairness measures, stress testing, building a Gradio web app, writing tests, Git and GitHub, deploying on Render, and
documenting results honestly.

## What went wrong, and what I did
- The first deployment plan assumed free Gradio hosting on Hugging Face. When that turned out to be paid, I switched to Render's free plan.
- An early code cell broke because of the way text was pasted. I fixed it by building the problem text in code.
- Several results had intervals that included zero. I reported them as "no clear difference" instead of choosing a side.

## What I would do differently
- Write the fairness measures and the rule for choosing a method before running any experiment, as I did from Day 8.
- Check the hosting rules before planning deployment.
- Test with real data, with consent, to see whether the made-up preferences were realistic.
- Add preferences from both sides, so projects can also rank students.

## Next steps
Try a two-sided "stable matching" method, add team assignments, and test the fairness measures against a different definition of fair.
