# Finite-player mining games: damped fictitious play with neural best responses

Approximate Nash equilibria of an N-player continuous-time mining game (a dynamic Tullock contest) with CARA,
risk-neutral (linear) and CRRA utilities, all computed with the same algorithm. The results are numerical (seed 0,
Princeton Della); convergence of the full algorithm is not proved.

**Method** ([§1](#1-method))

1. Damped simultaneous fictitious play, η = 0.5: all players best-respond to the same profile and move together.
   Its fixed points are the Nash equilibria, and a linearization at the Nash point gives the damping threshold.
2. Exponential actor $q=e^f$: positive and smooth, with a nonzero gradient at every effort level.
3. Random start: the initial policy is a randomly initialized network, not a hand-made policy.
4. Sobolev critic: fitted on values and, through a score-based identity, on gradients; for CRRA in log-wealth
   coordinates.

**Results** ([§2](#2-results-of-the-method); 40 rounds)

- Ten players, CARA and linear: 0.27% and 0.43% relative error against the analytic Nash on held-out games.
- Four players, CRRA: 3.68% against a finite-difference (FD) Nash (players 1–3).
- From the random start the runs reach the same equilibria as from a constant start, but need more rounds.

Earlier choices for each component are kept as reference runs ([§3](#3-reference-runs)).

**Contents.** [§0 Game](#0-the-game) · [§1 Method](#1-method) · [§2 Results](#2-results-of-the-method) ·
[§3 Reference runs](#3-reference-runs) · [Results index](results/README.md)

---

## 0. The game

- N miners with wealth $X_i(t)$, $t\in[0,T]$, $T=1$. Miner $i$ chooses an effort $a_i(t,X)\ge0$, a feedback on time
  and the whole wealth vector, and pays for it: $dX_i=-c_i\,a_i\,dt$.
- Blocks arrive at rate $\lambda=2$; each goes to miner $i$ with probability $a_i/\sum_j a_j$ and raises the winner's
  wealth by $r=0.5$.
- Each miner minimizes $\mathbb E[g_i(X_i(T))]$.

| Utility | Terminal cost $g_i(x)$ | Initial wealth | Reference solution |
|---|---|---|---|
| CARA | $e^{-\gamma_i x}/\gamma_i$ | $N(1,0.5^2)$ | analytic Nash (constant efforts) |
| linear | $-x$ | Gaussian | analytic Tullock Nash (constant efforts) |
| CRRA | $\dfrac{1-x^{1-\gamma_i}}{1-\gamma_i}$ ($-\log x$ at $\gamma_i=1$) | lognormal (median 0.5, log-sd 0.75) | 4 players: FD Nash; 10 players: none |

Ten players: costs evenly spaced in [0.2, 0.3], risk aversions evenly spaced (CARA 0.25–0.75, CRRA 0.5–2.0), costlier
miners more risk averse. In the Nash equilibrium miners 1–6 mine under CARA and miners 1–7 under linear utility.
Four players: costs (0.2, 0.3, 0.25, 0.65), CRRA $\gamma$ = (0.5, 1, 1.5, 2); player 4 barely mines.

## 1. Method

### 1.1 Overview

Training uses only the simulator, the terminal costs and the critic; the analytic solution is never a label or a
target (for CARA and linear it only fixes the monitor states of the stopping rule, §1.6). All settings are shared by
the three utilities. Options: `--actor exp --actor-init random --sobolev-beta β --score-validation-games 2048
--score-refresh-games 8192`, plus `--sobolev-coordinates log` for CRRA; code in `finite_player_mining/`.

![Algorithm flowchart](figures/fig13_algorithm_flowchart.png)

### 1.2 Best response of player i

Against frozen rivals, repeat steps 1–4:

1. **Critic.** $V_i(t,x)=g_i(x_i)+(T-t)\,N_i(t,x)$, fitted on the realized terminal costs of fresh games with the loss
   of §1.4.
2. **Hamiltonian.** With $G_{ii}=\partial_{x_i}V_i$, $Z_{ij}=V_i(x+re_j)-V_i(x)$ and rival efforts frozen,
   $$H_i(a)=-c_i\,a\,G_{ii}+\lambda\,\frac{a\,Z_{ii}+E}{a+B},\qquad B=\sum_{j\ne i}a_j,\quad E=\sum_{j\ne i}a_jZ_{ij}.$$
   With $p=-c_iG_{ii}$ and $Q=\lambda(E-B\,Z_{ii})$, the stationary point is $s=\sqrt{Q/p}-B$ when $B,p,Q>0$.
3. **Target.** $q=\Pi_{[0,U]}\big((1-\alpha)\,a+\alpha\,s\big)$ with $\alpha=0.5$, a preconditioned projected
   policy-gradient step:
   $$q=\Pi_{[0,U]}\big(a-\alpha\,M(a)\,\partial_aH_i(a)\big),\qquad M(a)=\frac{(a+B)^2}{p\,(a+s+2B)}>0.$$
   Rows with $Q\le0$, $p\le0$ or no active rival are handled separately. $U$: none for CARA and linear, spending
   rate 50 for CRRA.
4. **Actor.** Fit the actor to the targets (§1.3).

The search stops when the policy on the monitor states stops moving (last 5 inner rounds against the 5 before,
relative to the round-to-round noise; 20–100 inner rounds in the first outer round, 10–60 later). The new best
response is then accepted unless it costs more than the previous one by more than $\max(3\,\mathrm{SE},\,0.1\%)$ on
4,096 paired games, or a cost explodes.

![Inner search](figures/fig11_inner_search.png)

Inner searches in the ten-player CARA baseline run (§3.1).

### 1.3 Actor

- **Output.** $q=\exp(\min(f,\log 50))$: the effort (CARA, linear) or the spending rate $u$, with effort
  $a=u\,x_i/c_i$ (CRRA).
- **Why exponential.** The output is positive without a projection and $a'(f)=a>0$. The latent actor
  $q=\max(f,0)^3$ of the reference runs has zero gradient where $f\le0$, so the effort error cannot bring back a
  player that has stopped.
- **Random start.** The initial policy is $f=N(t,x)$, a network at its random initialization. For seed 0 the ten
  players' mean initial efforts range from 0.32 to 3.50 (total 11.75; the CARA Nash total is 3.3). The constant start
  of the reference runs (total 3.2) is already close to equilibrium; a random network is not. A random start needs the
  exponential output: a random latent network has exact zeros, with no gradient, wherever $f<0$.
- **Loss.** With $y$ the effort target and $s$ the RMS of the targets (at least 0.05),
  $$L(f)=\frac{(a(f)-y)^2}{s^2}+0.03\,\ell(f).$$
  The label term $\ell$ gives a gradient where the effort term's, proportional to $a$, is small:
  $\ell=(f-f^{\ast})^2$ with $f^{\ast}=\log\mathrm{clip}(q^{\ast},10^{-4},50)$ ($q^{\ast}$ the target in output units)
  when $y>10^{-3}$, and the one-sided $\ell=[f-f_{\text{off}}]_+^2$, $f_{\text{off}}=\log(c_i10^{-3}/x_i)$ (CRRA) or
  $\log10^{-3}$, when $y\le10^{-3}$, which only asks for effort ≤ $10^{-3}$ (§3.3 compares it with the original
  loss).

### 1.4 Critic

The critic's residual $R=(T-t)N$ has label $Y-g$: the realized terminal cost minus the terminal cost at the current
state. The best response uses the critic's derivatives, so the loss is MSE $+\,\beta S$ with
$$S=\mathbb E\big[\,|\nabla R|^2+2\,(Y-g)\,(\Delta R+\nabla R\cdot s)\,\big],\qquad s=\nabla_x\log p_t(x).$$
Integration by parts (exact score, vanishing boundary terms) gives $S=\mathbb E|\nabla R-\nabla h|^2-\mathbb E|\nabla h|^2$
with $h=\mathbb E[Y-g\mid t,x]$: over an unrestricted function class the minimizer is the same as for the MSE, and the
term adds gradient information.

- **Score.** Learned per player by implicit score matching, refitted at the start of each search on 8,192 games,
  validated on 2,048 independent games (best network kept) and frozen during the search.
- **CRRA: log-wealth coordinates.** The same identity in $z=\log x$ weights the gradient error by $x_j^2$, the weight
  used by score matching for positive data (Hyvärinen, 2007). The minimizer is unchanged, and the $1/x$ factors of
  the physical score and derivatives at low wealth are removed. CARA and linear wealth can be negative, so they use
  physical coordinates.
- **Weight.** β = 0.1 for CRRA, 0.025 for CARA and linear.

### 1.5 Outer iteration

In round $k+1$ every player computes a best response to the same frozen profile $\pi^k$, in parallel, and then
$$\pi_i^{k+1}=(1-\eta)\,\pi_i^k+\eta\,\mathrm{BR}_i^{k+1},\qquad \eta=0.5.$$
The mixture is stored exactly as an ensemble of past best responses (members below weight $10^{-4}$ dropped, at most
14). For every η the fixed points are the Nash equilibria. η = 1 is the undamped iteration of Han, Hu and Long
(2020); $\eta_k=1/k$ averages actions, which is related to but not the same as classical fictitious play.

Linearization at the Nash point (CARA and linear, fixed active set):
- The best-response Jacobian is $J=D(\mathbf 1\mathbf 1^\top-I)$, $d_i=\frac{2s_i-1}{2(1-s_i)}$, with $s_i$ the
  equilibrium share. With ten players its spectral radius is 1.96 (CARA) and 2.46 (linear), with a negative leading
  eigenvalue, so the undamped iteration oscillates.
- The damped eigenvalues are $1-\eta+\eta\mu$: locally stable iff $\eta<2/(1-\mu_{\min})$ (CARA 0.676, linear
  0.578), fastest at $\eta^{\ast}$ = 0.574 (CARA) and 0.503 (linear). At η = 0.5 the local rate is 0.735 and 0.741.
- Near the Nash point, best-response errors are amplified by $\eta/(1-\rho_\eta)=1/(1-\mu_{\max})\approx1.9$ for
  $\eta\le\eta^{\ast}$.

This is a local calculation; it does not cover the feedback-policy algorithm or the basin of attraction.

### 1.6 Utilities and evaluation

| | CARA, linear | CRRA |
|---|---|---|
| actor output | effort $a$ | spending rate $u$, $a=u\,x_i/c_i$ |
| wealth between events | Euler $x\leftarrow x-c\,a\,dt$ | $x\leftarrow x\,e^{-u\,dt}$ (stays positive) |
| Sobolev coordinates | physical | log wealth |

- **Monitor states** (stopping rule and per-round summaries): simulated under the analytic Nash profile for CARA and
  linear, and under a fixed constant profile for CRRA.
- **Analytic Nash** (CARA, linear): 24,000 held-out games under the Nash profile, 64 time steps.
- **FD Nash** (four-player CRRA): 64,000 query states; the FD grids p41 and p61 differ by 0.99%.
- **Final probes**: a fresh best-response search against the final profile; a significant cost reduction would
  show that the profile is exploitable.

## 2. Results of the method

Exponential actor from a random start, Sobolev critic with validated score fits, η = 0.5, 40 rounds, seed 0.

| | Ten-player CARA | Ten-player linear | Four-player CRRA |
|---|---|---|---|
| reference | analytic Nash | analytic Nash | FD Nash |
| error: final / previous round / last best responses | **0.266%** / 0.328% / 0.310% | **0.429%** / 0.453% / 0.643% | **3.68%** / 3.75% / 3.66% |
| round 1 / first round below 5% / rounds 31–40 mean | 137.9% / 10 / 0.400% | 131.2% / 27 / 0.768% | 355.2% / 27 / 4.01% |
| active set | 99.991% | 99.994% | — |
| significant final probes | inactive players only | inactive players only | none |
| acceptance-test rejections | 0 | 0 | 2 |
| training | 6.0 h | 8.6 h | 4.6 h |

![The method, error per round](figures/fig14_method_runs.png)

- Error = relative RMSE of efforts: pooled over players on held-out games (CARA, linear; per round on the monitor
  states), pooled over players 1–3 on the FD query states (CRRA). Player 4's absolute error is 0.0015 (its FD effort
  RMS is 0.0021).
- By player: CARA P1–P6 0.15, 0.28, 0.21, 0.29, 0.67, 1.06%; linear P1–P7 0.28, 0.22, 0.37, 0.77, 0.69, 0.92, 2.15%;
  four-player CRRA P1–P3 2.44, 4.65, 6.23%.
- CARA is below 1% from round 15 and then stays between 0.24% and 0.81%; the damped iteration with exact best
  responses from the same mean start is below 0.1% by round 19, so the rest is learning error. Linear follows the
  exact iteration down to about 1% (round 33); that iteration is itself still at 0.11% at round 40. Four-player
  CRRA is still falling at round 40.
- Ten-player CRRA has no reference; runs with other components agree on the large players (§3.1).

## 3. Reference runs

Error against the analytic Nash (ten players, held-out) and the FD Nash (four players, P1–P3); 40 rounds, seed 0:

| Run | Ten-player CARA | Ten-player linear | Four-player CRRA |
|---|---|---|---|
| **method** (§2) | 0.266% | 0.429% | 3.68% |
| value-only critic | 0.283% | 0.483% | 4.21% |
| constant start | 0.219% | 0.090% | 2.88% |
| constant start, value-only critic | 0.152% | 0.132% | 3.39% |
| constant start, latent actor | 0.112% | 0.072% | 2.94% |
| constant start, latent actor, value-only critic (baseline) | 0.123% | 0.101% | 3.61% |

- The Sobolev critic lowers the four-player CRRA error by 0.5–0.7 points in every pairing; on ten-player CARA and
  linear the changes are within ±0.07 points.
- At round 40 the random-start runs are above the constant-start runs in every pairing (§3.5).
- With the loss of §1.3 the exponential actor is close to the latent one (§3.3).

### 3.1 Ten-player baseline

Latent actor, value-only critic, constant start, η = 0.5, 40 rounds.

| Model | Held-out error: final / previous round / last best responses | Active set | Largest probe gain | Training |
|---|---|---|---|---|
| CARA | **0.123%** / 0.193% / 0.121% | 100% (P7–P10 exactly 0) | 1.3e-4 (P5, significant) | 3.6 h |
| linear | **0.101%** / 0.101% / 0.134% | 100% (P8–P10 exactly 0) | 1.1e-4, not significant | 7.3 h |
| CRRA | no reference | — | 4.5e-4, not significant | 6.3 h |

By player: CARA P1–P6 0.15, 0.04, 0.07, 0.04, 0.12, 0.88%; linear P1–P7 0.06, 0.07, 0.07, 0.02, 0.02, 0.36, 1.38%.
Costs are of order 1.

![Ten-player damping](figures/fig1_ten_player_damping.png)

**Ten-player CRRA.** From round 9 on no player has a significant gain, and the final probes find nothing significant.
Mean effort over rounds 31–40 in six variants, as a difference from the baseline:

| Player | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline mean effort | 0.883 | 0.661 | 0.489 | 0.299 | 0.150 | 0.0938 | 0.0457 | 0.0288 | 0.0105 | 0.0056 |
| latent, η = 0.3 | −0.6% | −1.4% | −0.1% | +0.9% | +2.0% | +4.0% | +1.9% | −1.0% | +10.4% | −13.3% |
| exp, original loss | −1.4% | +0.9% | −1.0% | +2.1% | −0.8% | −0.8% | −0.1% | −0.5% | +7.2% | −13.5% |
| exp, loss of §1.3 | −0.6% | −1.0% | −0.4% | +1.1% | +1.4% | +0.4% | +0.2% | −3.1% | +18.5% | +1.7% |
| Sobolev β = 0.025, log | −0.9% | −1.1% | +0.9% | +0.2% | +1.4% | +3.2% | +2.9% | +1.1% | +8.6% | −0.8% |
| Sobolev β = 0.1, log | −0.8% | −0.7% | −0.2% | +0.6% | +0.8% | +4.1% | +2.9% | +0.2% | +5.0% | −3.0% |

Players 1–5 agree within 2.1% and players 6–8 within 4.1%; players 9 and 10 (efforts 0.011 and 0.006) differ by up
to 18.5%.

![Ten-player CRRA variants](figures/fig9_crra10_variants.png)

### 3.2 Outer iteration

Same inner search (latent actor, value-only critic, constant start):

| Outer scheme | 10-player CARA | 10-player linear | parallel | 10-player training | 4-player CRRA |
|---|---|---|---|---|---|
| averaged, $\eta_k=1/k$, 100 rounds | 1.45% | 3.59% | yes | 6.3 / 6.8 h | 3.81% |
| undamped, η = 1, 20 rounds | 88.4% (cycles) | 71.7% (cycles) | yes | 0.8 / 0.9 h | 4.50% |
| alternating (Gauss–Seidel), 20 rounds | 0.32% | 0.38% | no | 5.0 / 4.8 h | 4.91% |
| **damped, η = 0.5, 40 rounds** | **0.123%** | **0.101%** | yes | 3.6 / 7.3 h | **3.61%** |

![Outer schemes](figures/fig6_outer_schemes.png)

- Averaged: early best responses keep weight $1/k$, so the error falls slowly.
- Undamped: it follows the exact undamped iteration for five rounds (CARA total effort 3.43, 3.01, 4.07, 1.85, 7.53;
  Nash 3.32), then all players exit at once and it oscillates.
- Alternating: the error shrinks by about 0.49 (CARA) and 0.57 (linear) per round, but players run one at a time.
- On four-player CRRA the schemes end between 3.6% and 4.9%: there the learned best responses, not the outer
  iteration, limit the accuracy.

The averaged, undamped and alternating runs come from earlier code versions (23b, 24b, 24a).

**Damping factor** (solid: network; dashed: the same damped iteration with exact best responses):

![Damping theory](figures/fig7_damping_theory.png)

| Model | η | Local rate | Exact best responses | Network run |
|---|---|---|---|---|
| CARA | 0.4 / 0.5 / 0.6 | 0.788 / 0.735 / 0.774 | < 1% at round 14 / 11 / 10 | < 1% at round 16 / 12 / 10; final 0.172 / 0.123 / 0.210% |
| CARA | 0.7 | 1.070 | 2-cycle, 70.26% | same 2-cycle, 70.29% |
| linear | 0.4 / 0.5 | 0.793 / 0.741 | < 1% at round 15 / 27 | < 1% at round 15 / 27; final 0.098 / 0.101% |
| linear | 0.55 | 0.904 | 2-cycle from the start, 49.16% | same 2-cycle, 48.71% |

The network runs track the exact iteration down to their noise floor (0.1–0.2%). Linear with η = 0.55 is locally
stable but falls into a 2-cycle from the actual start.

### 3.3 Actor: latent and exponential

The latent actor $q=\max(f,0)^3$ has exact zeros. Both actors were first fitted with
$L=(a-y)^2/s^2+0.3\,(f-f^{\ast})^2$. For the exponential output the label term is a squared relative error, so it
weights rows with small targets heavily (with a 10% error and $s=0.3$, at $y=0.01$ it is 245 times the effort term
for exp and 1.3 times for latent),
and zero targets are anchored at the clipped label $\log10^{-4}$. The loss of §1.3 lowers the weight to 0.03 and makes
the label term one-sided for targets ≤ $10^{-3}$.

Constant start, value-only critic:

| | latent | exp, original loss | exp, loss of §1.3 |
|---|---|---|---|
| 10-player CARA, held-out | **0.123%** | 0.169% | 0.152% |
| 10-player linear, held-out (monitor, rounds 31–40 mean) | **0.101%** (0.132%) | 0.225% (0.238%) | 0.132% (**0.135%**) |
| 4-player CRRA, P1–P3: final (rounds 31–40 mean) | 3.61% (3.89%) | 4.41% (4.76%) | **3.39%** (**3.69%**) |
| 4-player CRRA, P1 / P2 / P3 | 2.96 / 4.19 / 5.24% | 3.14 / 5.85 / 6.92% | 2.99 / 4.13 / 4.20% |
| effort of inactive players (CARA, linear) | exactly 0 | $10^{-4}$ | about $4\times10^{-8}$ |
| training, 10-player CARA / linear / CRRA | 3.6 / 7.3 / 6.3 h | 3.4 / 7.4 / 8.4 h | 3.4 / 5.1 / 8.7 h |

![Latent vs exp, four-player CRRA vs FD](figures/fig2_exp_actor_fd.png)

![Latent vs exp, ten players](figures/fig8_exp_vs_latent.png)

- With the loss of §1.3 the exponential actor matches latent on linear over the last ten rounds, is better on
  four-player CRRA, and is slightly worse on CARA (mostly P4 and P6).
- On ten-player CRRA all three actors agree (§3.1), and no probe is significant.
- The exponential actor is slower on CRRA (+52% with four players, +38% with ten).

### 3.4 Critic: value-only and Sobolev variants

The first Sobolev runs (physical coordinates, score refitted on 2,048 games without validation, β = 0.025) gave no
gain and broke four-player CRRA: 5.72% against 3.61%, and player 4 spent heavily where the FD Nash does not mine
(absolute error 0.158 against 0.0015). Two causes:

1. **Heavy tails in physical coordinates (CRRA).** The physical score $(s_z-1)/x$ and the label $Y-g$ both blow up at
   low wealth for the risk-averse players. Under the initial profile:

   | Player (γ) | MSE term sd | Sobolev term sd, physical | Sobolev term sd, log | physical second moment from wealth < 0.05 |
   |---|---|---|---|---|
   | P1 (0.5) | 0.23 | 2.9 | 0.14 | 0.3% |
   | P3 (1.5) | 1.5 | 129 | 0.65 | 86% (0.2% of samples) |
   | P4 (2.0) | 32 | 43,756 | 117 | 97.5% (1.2% of samples) |

   ![Sobolev critic training](figures/fig10_sobolev_critic_training.png)

2. **Cumulative overfitting of the score.** Relative error of the learned score after 40 refreshes (four-player CARA,
   exact score known): 1.15 with 2,048 games per refresh, 0.30 with 8,192, and 0.12 with 8,192 games plus validation
   on independent games.

   ![Score overfitting](figures/fig3_score_overfitting.png)

Log coordinates for CRRA and validated score fits (§1.4) address both:

| β = 0.025, latent actor, constant start | value-only | first Sobolev runs | log coordinates + validated score |
|---|---|---|---|
| 4-player CRRA, P1–P3 | 3.61% | 5.72% | **3.42%** |
| 4-player CRRA, P4 absolute | 0.0015 | 0.158 | 0.0017 |
| 10-player CARA | 0.123% | 0.139% | **0.112%** |
| 10-player linear | 0.101% | 0.139% | **0.072%** |

![Sobolev, four-player CRRA vs FD](figures/fig4_sobolev_fd.png)

**Weight and coordinates on four-player CRRA** (validated score fits):

| | P1–P3: final | rounds 31–40: mean (min–max) | P1 / P2 / P3 | P4 absolute | training |
|---|---|---|---|---|---|
| value-only | 3.61% | 3.89% (3.58–4.16) | 2.96 / 4.19 / 5.24% | 0.0015 | 1.1 h |
| log, β = 0.025 | 3.42% | 3.85% (3.42–4.44) | 2.90 / 4.20 / 4.56% | 0.0017 | 2.6 h |
| log, β = 0.05 | 3.13% | 3.49% (3.13–3.79) | 2.75 / 3.98 / 3.76% | 0.0016 | 2.7 h |
| log, β = 0.1 | **2.94%** | 3.20% (2.94–3.51) | 2.44 / 3.80 / 3.92% | 0.0016 | 2.0 h |
| log, β = 0.2 | 3.17% | 3.09% (2.98–3.26) | 2.31 / 4.98 / 4.22% | 0.0017 | 2.1 h |
| physical, β = 0.025 | 2.87% | 3.07% (2.87–3.29) | 1.89 / 4.65 / 4.12% | **0.015** | 2.7 h |
| P1–P2 physical, P3–P4 log, β = 0.025 | **2.92%** | **3.07% (2.86–3.24)** | 1.81 / 4.09 / 4.89% | 0.0016 | 2.7 h |

![Sobolev variants](figures/fig5_sobolev_variants.png)

- In log coordinates the error falls from β = 0.025 to 0.1 and levels off by 0.2. The improved variants' ranges over
  rounds 31–40 lie below the value-only range; the gain is mostly player 1's.
- Physical coordinates help player 1 but let player 4 spend again.
- On ten-player CARA and linear (physical coordinates) β = 0.1 does not help: final 0.177% and 0.141%, against
  0.112% and 0.072% at β = 0.025.
- On ten-player CRRA (no reference) the runs with β = 0, 0.025 and 0.1 agree within 1% on the five largest miners
  and within 4–9% on the small ones; with β = 0.1 one final probe is significant (P2, gain 9.0e-4).

### 3.5 Start: constant and perturbed

The reference runs start from a constant policy (effort 0.32 per player with ten players, 0.8 with four; a constant
spending rate for CRRA). A perturbed start adds a random network $N(t,x)$ to the constant start; the random start of
the method is $N(t,x)$ alone. Exponential actor with the loss of §1.3, value-only critic:

![Random start](figures/fig12_random_start.png)

| | CARA, constant | CARA, random | linear, constant | linear, random |
|---|---|---|---|---|
| round 1 (monitor states) | 46.8% | 137.9% | 48.7% | 131.2% |
| first round below 5% / 1% | 7 / 12 | 10 / 14 | 21 / 27 | 27 / 33 |
| final, held-out | **0.152%** | 0.283% | **0.132%** | 0.483% |
| active set | 100% | 100% | 100% | 100% |
| training | 3.4 h | 4.6 h | 5.1 h | 6.9 h |

| Four-player CRRA, P1–P3 | latent, constant | exp, constant | exp, perturbed | exp, random |
|---|---|---|---|---|
| round 1 | 73.6% | 73.4% | 108.4% | 340.8% |
| first round below 5% | 11 | 11 | 14 | 27 |
| final (rounds 31–40 mean) | 3.61% (3.89%) | **3.39%** (3.69%) | 3.49% (3.72%) | 4.21% (4.36%) |

- From every start the runs reach the same equilibrium, with the right active set and no meaningful deviation found
  by the final probes.
- The random start reaches 5% later: 3 rounds (CARA), 6 (linear) and 16 (four-player CRRA).
- Linear: the exact-best-response iteration from the same mean start is itself still at 0.11% at round 40, so the
  delay comes from the outer iteration rather than from learning.
- A perturbed start (random shape at a sensible scale) is as accurate as the constant start and about 3 rounds
  slower.
