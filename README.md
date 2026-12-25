# The Autonomy Frontier Theorem

**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** · GEMTEX, ENSAIT, Université de Lille  
[Human-Centered Learning Mechanics](https://arxiv.org/abs/2605.22940) · [HCLM software](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE)

An autonomous car is waiting at a blind junction. To see the next stretch of road, it may need to move into a more exposed position. How much does that view improve the decision, and who accounts for the risk of obtaining it?

![A building hides cross traffic. The sight line extends from 10 to 39 metres after moving the viewpoint in the second synthetic layout.](figures/sight.png)

*One of four synthetic sight-line configurations. The brown line represents the initial view and the green line the second view. The distances describe this geometric example only.*

## Why this matters for modern AI

An agent that chooses what to observe can change the distribution of its own evidence. A perception model may be calibrated on a representative test set and still misstate its error on the particular cases sent for a second look. This affects autonomous vehicles, inspection robots and learning systems that choose their own experiments.

The distinction has an immediate engineering consequence. For an AI system that can request a measurement, record when it commits, when it seeks evidence and when it waits. Count the cost of the measurement even if the agent later declines to act. A log containing only completed manoeuvres loses that information.

A model that pools observations across corners assigns the same cost of 0.0500 to two simulated junction layouts. On the first layout the selected views actually cost 0.00951. On the second they cost 0.12554. Pooling can therefore overstate the cost by a factor of 5.26 or understate it by 2.51. The units are relative to one erroneous commitment. There are no collisions in this static model.

## What can be guaranteed from an average error bound?

For a finite set of initial signals, suppose that a favourable response in the clear state has probability at least a in each stratum, and that only an upper bound u is known on the average false-clear probability. Write d and j for the direct and probe probabilities at each initial signal and P and Q for the two state distributions. The worst-case optimum has a compact linear formulation.

    maximise     P·d + a P·j
    subject to   Q·d + k Q·j + u max(j) ≤ eta
                 P·j ≤ b0, Q·j ≤ b1
                 d ≥ 0, j ≥ 0, d + j ≤ 1

The peak term can overcharge a particular policy. The optimum is exact because a controller can clip the request probabilities and replace the excess with randomised direct decisions. This requires permission to randomise and a target state that the observation leaves unchanged. [The independent check](robust.py) enumerates channel vertices on small examples and retains all choices after a probe. Across 104 problems the maximum difference between the two optimal values was below 3 × 10⁻¹⁴.

## When the two views are dependent

A simple test keeps a fitted policy fixed, evaluates it on the original pairs and evaluates it again after permuting the second measurement within each state. Computing the product of the two empirical marginals gives the exact average over permutations.

![Costs on paired chemical profiles and handwritten digit images under two acquisition limits.](figures/observations.png)

At a cost limit of 0.05, the pooled rule on chemical profiles costs 0.0509 under permutation and 0.1066 on the observed pairs. On digit images the same comparison is 0.0491 and 0.0447. Circles are means and whiskers are ranges across 20 repeated five-fold partitions. The data are measured. The observation order, masking and budgets are experimental choices. Neither task measures real-world vehicle safety.

## Industrial AI and the authority to inspect

| System | Evidence available only after an action | What an evaluation should record |
| --- | --- | --- |
| Mobile robot in a warehouse | A view around an aisle blocked by a rack | Entry into the exposed zone, including aborted movements |
| Robotic inspection cell | A view of a hidden surface after a regrasp | Damage or loss of alignment during inspection |
| Condition monitoring | A vibration signature obtained under a diagnostic load | How often the load is applied to an already degraded machine |

These are proposed applications. The junction experiment uses simulated road visibility. In each application, operators must define the protected state, admissible actions and independent reference measurements. A hard motion interlock remains a separate requirement wherever physical safety depends on it.

## The Autonomy Frontier Theorem for a binary probe

Let R(s) be the best probability of committing in a clear scene when commitment in conflict scenes is capped at s. Let a and c be the probabilities of a favourable second observation in clear and conflict scenes. The additional charge for probing in a conflict scene is k. For a state-1 probe allowance t, direct commitment has mass x = eta − (c + k)t on the relevant frontier.

    V = max over feasible t of R(x) + a × min{ b0, R(x+t) − R(x) }

This expression applies when a > c + k and the second observation has constant error rates within each state. When a ≤ c + k, the optimum is R(eta). For a view whose quality depends on the initial signal, use the conditional linear programme in [frontier.py](frontier.py). The [intersection experiment](intersection.py) shows why the distinction matters.

![Initial receiver operating characteristic curves and the direct, trial and hold regions.](figures/prefix.png)

*The slope of the ROC curve measures how much clear-scene probability is available for each additional unit of conflict-scene probability. A perfect probe can justify commitment in the middle interval.*

## A sensor ranking can reverse twice

Both instruments have total variation 0.40. At an erroneous commitment cap of 0.05 and a clear-scene probe cap of 0.50, instrument A beats B under a noisy probe only when the conflict-scene probe cap is between 19/128 and 19/72. Comparing only the caps 0.10 and 0.30 misses this interval entirely.

![Two changes of preferred instrument under perfect and imperfect additional observations.](figures/crossings.png)

*The shaded interval favours A. The noisy experiment has favourable probabilities 0.9 and 0.1 in the two states.*

![Difference in attainable useful commitment over both conditional probe budgets for three experiments.](figures/regions.png)

*Each panel varies both caps. The dashed line marks the slice used above. A change in the authorised level of exposure can change which instrument is preferable.*

A practical implication for [representation learning](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE) is to evaluate model updates at the operating points the system is actually authorised to use. The [labelled audit experiment](audit.py) compares direct use of empirical frequencies with simultaneous confidence margins. Smaller samples can make those margins costly in useful decisions.

## Direct comparisons with recent work

[Hua et al.](https://arxiv.org/abs/2507.15886) combine monitoring and intervention costs. With one optional monitor, their normalised population constraint arises here when both conditional trial caps equal one. On A and B at a charge of 0.02 and an overall limit of 0.05, that formulation favours A (0.6375 versus 0.5961). Adding probe caps of 0.50 and 0.30 favours B (0.5552 versus 0.5400).

[Rava and Gang](https://arxiv.org/abs/2610.04233) optimise two likelihood-ratio thresholds with an undecided region. Sending undecided cases to a noisy test changes how risk is counted. If the selective error in conflict cases is r and the undecided fraction in that state is j, the final charge is (1−j)r + (c+k)j.

[Calibrate-Then-Delegate](https://arxiv.org/abs/2604.14251) motivates a routing score based on change in probability assigned to the correct class. [Bingham](https://arxiv.org/abs/2610.21919) studies information gain and acquisition costs. We evaluate the corresponding population rankings, plus uncertainty, on 200 paired synthetic experiments under four settings. Every ranking receives its best feasible cutoff, randomisation on the boundary and an optimised direct decision. The exact two-threshold solution uses the same laws and costs.

![Useful commitment for the value ranking, price ranking, one freely placed fractional boundary and the exact optimum.](figures/comparison.png)

The dotted line is the direct-only mean. At a 5% conflict prevalence and a symmetric channel, re-centring the ranking at the direct decision price closes 85.8% of the mean gap to the optimum. Value, uncertainty and information induce one ordering for this symmetric channel. An interval with one fractional endpoint attains 0.5920. Permitting two fractional endpoints attains 0.6095 and agrees with the unrestricted linear programme. The [full table](comparison_summary.csv) compares decisions under known distributions. Training and calibration of the cited models are outside this comparison.

## Auditing an estimated sensor

[Joint calibration](joint_audit.py) uses a simultaneous confidence band for score thresholds and exact binomial limits on a homogeneous binary probe. A direct-only policy remains available. With 10,000 scores and 1,000 calibration readings per state, zero probe charge and a nominal 95% confidence level, the plug-in choice exceeded a population limit in 238 of 500 Gaussian audits. The joint choice did so in zero of 500, with mean useful commitment 0.5064. In 21 audits at least one interval on the grid missed its population target. The experiment depends on representative samples and a correctly specified channel.

## Reproduce

Run from this directory in a writable copy with Python 3.12. Make sure the parent directory is writable if regenerating figures.

    python -m pip install -r requirements.txt
    python verify.py
    python audit.py
    python intersection.py
    python figures.py
    python compare.py
    python robust.py
    python joint_audit.py
    python paired.py
    python observations.py
    python -m unittest -v

The plotting scripts write six PDFs in the parent directory and six PNGs in figures/. No data downloads are required. The two empirical examples use datasets distributed with scikit-learn. The other experiments generate synthetic observations. The scenarios use fixed latent labels, static sight lines and hypothetical observation errors. The model cannot determine whether a vehicle should move on a real road. None of the budgets or distances specifies a driving rule.

## Data sources

- S. Aeberhard and M. Forina (1992), [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. The script bins total phenols and thresholds flavonoids in 178 profiles.
- E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. The script separates the left and right halves of 1,797 digit images and fits parity classifiers.
- Both sources use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The repository contains derived summaries. The data loaders in scikit-learn supply the observations.

## Code and results

- robust.py solves the pooled-bound problem, checks it by vertex enumeration and produces robust.csv.
- joint_audit.py writes joint_audit.csv for both charges and four calibration designs.
- paired.py produces paired.csv and digits.csv. observations.py plots the means, ranges and within-state permutation averages from these summaries.

- compare.py writes comparison_summary.csv and ranking.csv from paired six-outcome experiments. The compact summaries and plots are included here. The detailed per-instance logs are regenerated locally.
- frontier.py implements an optimiser over likelihood-ratio prefixes, a separate sparse HiGHS formulation and a vectorised scalar search for plots and continuous experiments. solve returns the value, direct state-1 mass and trial state-1 mass. lp returns useful commitment, trial mass in states 0 and 1, and erroneous commitment before adding the trial charge.
- verify.py regenerates results.csv, gaussian.csv, comparison.csv and timing.csv. It compares 900 optima in three families, checks endpoint and singular laws and verifies the two reversals. The sensor table covers seven budget pairs. Timing is a local benchmark and will change across runs. run.txt records the numerical checks.
- audit.py writes audit.csv and compares two policies in 500 repetitions per sample size. Each pair uses the same labelled samples and a predetermined threshold grid. The script evaluates feasibility with the known generating laws after choosing thresholds. audit.txt records the summaries.
- intersection.py writes intersection.csv and sight.pdf. Two layouts have the same initial view distribution. The second view depends on the corner, so its pooled error rate can give the wrong cost after selection. The layout labels I and II denote alternative populations, not latent traffic states.
- figures.py produces prefix.pdf, crossings.pdf and regions.pdf. The colour map is clipped at ±0.12. In comparison.csv, cases 0, 1 and 2 mean perfect, noisy, and noisy with a trial charge. In all scripts the favourable observation means that the view reports no conflict.
