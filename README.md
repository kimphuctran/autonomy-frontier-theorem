# Governed autonomy and the cost of evidence

Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille

A release decision may depend on a fact that becomes observable only during a trial. How often can an automated line release a conforming batch if a trial itself consumes material or exposes a defective batch to a hazardous operation?

This computational companion to *The incompleteness of autonomous intelligence* studies the decision layer of [Human-Centered Learning Mechanics](https://arxiv.org/abs/2605.22940). It separates the risk of a wrong release from the cost of finding out whether release is justified.

## Reproduce the experiment

From this directory, in a Python environment with NumPy and SciPy, run

    python -m pip install -r requirements.txt
    python frontier.py
    python -m unittest -v

The first script regenerates results.csv. The tests compare the analytic solution to 300 linear programmes (seed 1931) and cover singular distributions, useless probes and binary information bounds. All inputs are synthetic. No external data or credentials are required.

## Why the operating point matters

Let p and q be initial signal laws in the admissible and inadmissible states. R(s) is the highest admissible-state release probability at false release rate at most s. Compute it by filling signal outcomes in decreasing p/q order, randomising at the last outcome.

A controller may release directly, abstain or run a diagnostic. Probing is limited to probabilities b0 under p and b1 under q. At false release limit alpha, a perfectly revealing probe gives exactly

    min(R(alpha) + b0, R(min(1, alpha + b1))).

Direct release occupies the highest likelihood ratios. The diagnostic fills the next band until either state budget binds. For an imperfect test, optimise() solves for direct release, probe use and contingent release on both outcomes. The signal is conditionally independent of the initial observation given the state.

Both example sensors have total variation 0.4. At alpha = 0.05, B permits 45% useful release against 15% for A without probes. At b0 = 0.5 and b1 = 0.3, A reaches 65% and B reaches 62.37%. The order reverses. A designer choosing a sensor before specifying the inspection regime can choose the worse system.

In results.csv, formula and lp use a perfect probe, noisy_lp uses positive-signal probabilities 0.9 and 0.1, and tv_bound bounds the first exposure using initial total variation. All rates are conditional on state. The budgets describe populations, so they do not ensure safety on every trajectory.

## Scope

The code checks finite statistical examples. Universal certification and formal reflection are mathematical statements outside the scope of numerical tests. The results describe attainable operating points under known laws. Estimating those laws after selective inspection is a separate research problem.

Related experiments explore [adaptive inspection](https://github.com/kimphuctran/adaptive-intelligence-lab), [task-relative decisions](https://github.com/kimphuctran/task-relative-intelligence) and [observable entropy control](https://github.com/kimphuctran/hclm).
