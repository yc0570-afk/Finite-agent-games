# Finite-player mining games: damped fictitious play with neural best responses

This repository computes approximate Nash equilibria of an N-player continuous-time mining game (a dynamic Tullock
contest) with **one algorithm for every terminal utility**: CARA, risk-neutral (linear) and general CRRA. Each
player's best response is approximated by an actor–critic search on simulated games (critic, local-Hamiltonian
target, actor fit). The players are coupled by **damped simultaneous fictitious play**. The results below are
numerical experiments; convergence of the full implemented feedback-policy algorithm is still open (see
[Scope and limitations](#scope-and-limitations)).

Main points (all runs: seed 0, Princeton Della cluster):

1. **One algorithm, every utility.** The same code and the same settings solve the CARA, linear and CRRA games. What
   changes: the terminal cost, the initial wealth law, and a positivity-preserving spending-rate parametrization
   for CRRA. See [§1](#1-one-algorithm-for-every-terminal-utility).
2. **Ten players.** Against the analytic Nash, the 10-player CARA and linear equilibria are recovered to **0.12%**
   and **0.10%** relative RMSE, and the active set (who mines, who does not) is recovered exactly. For 10-player
   CRRA there is no reference; there, no fresh best-response search finds a significant improvement on the final
   profile, and six variants agree (players 1–5 within 2.1%). This is evidence of an approximate equilibrium, not a
   certificate. See [§2](#2-ten-player-results).
3. **Damped simultaneous FP.** All players best-respond to the same frozen profile and then move together,
   $\pi_i \leftarrow (1-\eta)\pi_i + \eta\,\mathrm{BR}_i$, with $\eta = 0.5$. With ten players the other outer
   schemes fall short: the undamped iteration cycles (88% / 72% error), averaging with $\eta_k=1/k$ is slow
   (1.45% / 3.59% after 100 rounds), and alternating updates converge but cannot run the players in parallel.
   A linearization at the Nash point gives a **local** damping threshold, and the network runs follow it; local
   stability is not global, though: linear at η = 0.55 is locally stable and still falls into a 2-cycle from the
   start. See [§3](#3-damped-simultaneous-fictitious-play).
4. **Latent vs exp actor.** With the original actor loss, `latent` ($q=\max(f,0)^3$, exact zeros) was as accurate
   as or more accurate than `exp` ($q=e^f>0$) everywhere, and faster. We traced exp's gap to the actor loss, not
   to the parametrization, and fixed it.
   - **With the fixed loss:** exp matches latent on 4-player CRRA against the FD Nash (3.39% vs 3.61%; original
     exp 4.41%) and on ten-player linear (late-round average 0.135% vs 0.132%; original exp 0.238%).
   - **Ten-player CARA:** the gap only narrows (0.152% vs 0.123%; original exp 0.169%).
   - **What the fix cannot change:** exp is still slower on CRRA (+38–52%), and it has no exact zeros (inactive
     players ended near $4\times10^{-8}$, a training outcome rather than a value set by the loss).
   - **What the fix is:** standard ingredients (rebalancing an auxiliary loss term; a one-sided quadratic penalty
     for near-zero targets) with hand-chosen values, validated on our runs.

   See [§4](#4-latent-vs-exp-actor).
5. **Sobolev critic.** The original Sobolev critic hurt CRRA badly (4-player error vs FD 3.61% → 5.72%). We found
   two causes, heavy-tailed noise in physical wealth coordinates and cumulative overfitting of the score network,
   and fixed both. The fixed critic no longer hurts anywhere, and on CRRA it now helps.
   - **Two ways to make it help on 4-player CRRA:** a larger weight in log coordinates (β = 0.1–0.2), or
     per-player coordinates (physical for the light-tailed players, log for the heavy-tailed ones).
   - **How much:** both bring the error against the FD Nash, averaged over rounds 31–40, from 3.89% (value-only)
     to about 3.1%, and the ranges do not overlap.
   - **CARA and linear:** already at their ~0.1–0.2% noise floor; a larger weight does not help there.
   - **Ten-player CRRA:** β = 0.1 in log coordinates reaches the same profile as value-only and β = 0.025 (the
     five largest miners within 1%); there is no reference to rank them.

   See [§5](#5-sobolev-critic).

6. **Starting from a random policy.** From a randomly initialized exp actor (first-round error 130–340%), the runs
   converge to the same equilibrium, with an exact active set, but need more rounds: at round 40 the error is
   0.28% / 0.48% (ten-player CARA / linear; constant start 0.15% / 0.13%) and 4.21% against the FD Nash (constant
   start 3.39%), still decreasing for linear and CRRA. See [§6](#6-starting-from-a-random-policy).

**Contents.** [§0 The game](#0-the-game) · [§1 Algorithm](#1-one-algorithm-for-every-terminal-utility) ·
[§2 Ten players](#2-ten-player-results) · [§3 Damped FP](#3-damped-simultaneous-fictitious-play) ·
[§4 Latent vs exp](#4-latent-vs-exp-actor) · [§5 Sobolev](#5-sobolev-critic) · [§6 Random start](#6-starting-from-a-random-policy) · [Scope](#scope-and-limitations) · [Code and how to run](#code-and-how-to-run) ·
[Glossary](#glossary) · [Results index](results/README.md)

---

## 0. The game

- **Players and effort.** N miners, $i=1,\dots,N$. Wealth $X_i(t)$, $t\in[0,T]$, $T=1$. Each miner chooses an
  effort $a_i(t,X)\ge 0$, a feedback on time and the **whole** wealth vector.
- **Spending.** Effort costs wealth: $dX_i = -c_i\,a_i\,dt$.
- **Blocks.** Blocks arrive as a Poisson process with rate $\lambda=2$. Each block goes to miner $i$ with
  probability $a_i/\sum_j a_j$ (Tullock), and the winner's wealth jumps by $r=0.5$.
- **Objective.** Each miner minimizes its expected terminal cost $J_i=\mathbb E[g_i(X_i(T))]$.

| Utility | Terminal cost $g_i(x)$ | Wealth | Reference solution |
|---|---|---|---|
| CARA | $e^{-\gamma_i x}/\gamma_i$ | any real; Gaussian start $N(1,0.5^2)$ | analytic Nash (constant efforts) |
| linear (risk-neutral) | $-x$ | any real; Gaussian start | analytic Tullock Nash (constant efforts) |
| CRRA | $\dfrac{1-x^{1-\gamma_i}}{1-\gamma_i}$ ($-\log x$ at $\gamma_i=1$) | positive; lognormal start (median 0.5, log-sd 0.75) | 4 players: finite-difference (FD) Nash; 10 players: none |

**Ten-player games.** Costs $c_i$ are evenly spaced from 0.2 to 0.3. Risk aversions are evenly spaced (CARA
0.25–0.75, CRRA 0.5–2.0), with costlier miners more risk averse.
- In the CARA Nash, miners 1–6 mine and 7–10 do not.
- In the linear Nash, miners 1–7 mine.

**Four-player games** (used for the FD comparison). Costs (0.2, 0.3, 0.25, 0.65), CRRA $\gamma$ = (0.5, 1, 1.5, 2).
Player 4 barely mines in the FD Nash.

## 1. One algorithm for every terminal utility

Training never uses the analytic solution as a label or a target. It needs:
- a **simulator** of the game;
- the **terminal cost** $g_i$ and the model's drift and jump structure;
- the **critic**, which returns values, gradients and jumps.

One exception concerns CARA and linear: the fixed **monitor states**, on which the inner stopping rule measures
policy changes, are simulated under the analytic Nash law (see *Monitoring and evaluation* below).

Every setting (network sizes, batch sizes, step rules, stopping rules, acceptance test) is the same for the three
utilities (`FPConfig`: *"Every setting is the same for all three models"*).

**The whole run at a glance.** Setup once; then 40 rounds in which every player searches against frozen rivals,
passes an acceptance test and moves by the damped update; the final checks come after round 40. Boxes marked
*Sobolev only* run only with `--sobolev-beta` > 0 (§5), the actor box lists both output forms (§4), and the dashed
box is a diagnostic that no update uses. The steps are spelled out below.

![Algorithm flowchart](figures/fig13_algorithm_flowchart.png)

**Best response of player i against frozen rivals** (inner loop, `crra_experiment.unilateral_update`):

1. **Critic.** $V_i(t,x) = g_i(x_i) + (T-t)\,N_i(t,x)$, so the terminal condition holds exactly. $N_i$ is a width-64
   network fitted by Monte Carlo regression (MSE) on the realized terminal costs of freshly simulated games, over
   all time–state pairs (`networks.ValueCritic`, `training.fit_critics`).
2. **Local Hamiltonian from the critic.** Let $G_{ii}=\partial_{x_i}V_i$ and $Z_{ij}=V_i(x+re_j)-V_i(x)$ (the
   jump when $j$ wins). With rival efforts frozen,
   $$H_i(a) = -c_i\,a\,G_{ii} + \lambda\,\frac{a\,Z_{ii} + E}{a+B},\qquad B=\sum_{j\ne i}a_j,\quad E=\sum_{j\ne i}a_jZ_{ij}.$$
   With $p=-c_iG_{ii}$ and $Q=\lambda(E-B\,Z_{ii})$: on the regular branch ($B>0$, $p>0$, $Q>0$) the stationary
   point is $s=\sqrt{Q/p}-B$, which may be negative (`training.damped_best_response_targets`).
3. **Target.** $q=\Pi_{[0,U]}\big((1-\alpha)\,a+\alpha\,s\big)$ with $\alpha=0.5$; keeping the signed $s$ before the
   projection lets exits reach exact zeros. On the regular branch this is a **preconditioned projected
   policy-gradient step**:
   $$q=\Pi_{[0,U]}\big(a-\alpha\,M(a)\,\partial_aH_i(a)\big),\qquad \partial_aH_i(a)=\frac{p\,(a-s)(a+s+2B)}{(a+B)^2},\qquad M(a)=\frac{(a+B)^2}{p\,(a+s+2B)}>0.$$
   Rows with $Q\le0$, $p\le0$ or no active rival are handled separately (the last by an $\varepsilon$-best-response
   entry/exit rule). $U$ is the target bound: none for CARA and linear, a spending rate of 50 for CRRA (a bound on
   the targets, not on the executed actor).
4. **Actor.** The actor is fitted to the targets (§4 gives the loss). Steps 1–4 repeat until the policy stops
   moving on the monitor states, or the budget runs out: the mean policy over the last 5 inner rounds is compared
   with the 5 before, against the round-to-round noise. The first FP round uses 20–100 inner rounds; later rounds
   use 10–60. The result is an approximate best response.
5. **Acceptance test.** The new best response $C$ is compared with the search's start $S$ (the player's previous best
   response) against the same frozen rivals, on 4,096 paired games. $C$ is rejected, and the whole search undone,
   if a game's cost explodes or if $\overline{J(C)-J(S)} > \max(3\,\mathrm{SE},\,0.001\,|J(S)|)$; then $S$ is this
   round's best response.

![Inner search](figures/fig11_inner_search.png)

Inside the searches (ten-player CARA): in the first outer round the policy moves by 10–100% per inner round at the
start, and a search needs about 20 inner rounds; later searches start from the previous best response, move by
0.1–1% per inner round, and most stop after the minimum of 10.

What differs between the utilities:

| | CARA, linear | CRRA |
|---|---|---|
| actor output | effort $a$ | spending rate $u$, with $a = u\,x_i/c_i$ |
| wealth update between events | Euler $x \leftarrow x - c\,a\,dt$, effort frozen on each step | $x \leftarrow x\,e^{-u\,dt}$, exact for the frozen rate: wealth stays positive |
| initial wealth | Gaussian | lognormal |

Monitoring and evaluation:
- **Monitor states.** A fixed state set, used by the inner stopping rule and the per-round summaries. CRRA: simulated
  under the initial profile. CARA and linear: simulated under the analytic Nash profile, so the analytic solution
  decides *where* the stopping rule measures policy changes (it never enters a target or a loss).
- **Analytic Nash** (CARA, linear): 24,000 fresh held-out games simulated under the Nash profile, 64 time steps (the
  reports also contain a 128-step evaluation, which agrees closely).
- **FD Nash** (4-player CRRA): 64,000 query states (4,000 FD equilibrium paths × 16 times); the FD grids p41 and p61
  differ by 0.99%.
- **Final probes** (all models): a fresh best-response search against the final profile; a significant cost
  reduction would reveal exploitability, but finding none is evidence rather than proof.

Code: `finite_player_mining/` (driver `fictitious_play.py`). See [Code and how to run](#code-and-how-to-run).

## 2. Ten-player results

Settings: η = 0.5, 40 rounds, latent actor, value-only critic, 10 CPUs (one process per player).

| Model | Held-out error vs Nash: final / previous round / last best responses | Active set | Largest probe gain | Training |
|---|---|---|---|---|
| CARA | **0.123%** / 0.193% / 0.121% | 100% exact (P7–P10 exactly 0) | 1.3e-4 (P5, significant but tiny) | 3.6 h |
| linear | **0.101%** / 0.101% / 0.134% | 100% exact (P8–P10 exactly 0) | 1.1e-4, not significant | 7.3 h |
| CRRA | no reference | — | 4.5e-4, not significant | 6.3 h |

- **Held-out error.** Relative RMSE of efforts, pooled over players, on 24,000 games simulated under the Nash
  profile.
- **Probe gain.** Reduction of expected terminal cost found by a fresh best-response search; costs are of order 1.
  The CARA P5 gain is statistically significant but tiny.
- **Per player** (relative RMSE, final profile):
  - CARA P1–P6: 0.15, 0.04, 0.07, 0.04, 0.12, 0.88%;
  - linear P1–P7: 0.06, 0.07, 0.07, 0.02, 0.02, 0.36, 1.38%.

  The largest errors are on the smallest active miner (Nash effort 0.117 in CARA, 0.075 in linear).

![Ten-player damping](figures/fig1_ten_player_damping.png)

**Ten-player CRRA (no reference).**
- From round 9 on, no player can significantly lower its cost against the previous profile: the sum of gains is
  an exploitability estimate.
- The final probes find nothing significant.
- Four variants with different actors, critics and η agree. Mean effort on the monitor states, averaged over the
  last 10 rounds:

| Player | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| latent, η = 0.5 | 0.883 | 0.661 | 0.489 | 0.299 | 0.150 | 0.094 | 0.046 | 0.029 | 0.011 | 0.006 |
| latent, η = 0.3 (50 rounds) | 0.878 | 0.652 | 0.489 | 0.301 | 0.153 | 0.098 | 0.047 | 0.029 | 0.012 | 0.005 |
| exp actor | 0.871 | 0.667 | 0.484 | 0.305 | 0.149 | 0.093 | 0.046 | 0.029 | 0.011 | 0.005 |
| Sobolev critic, fixed | 0.876 | 0.654 | 0.494 | 0.299 | 0.152 | 0.097 | 0.047 | 0.029 | 0.011 | 0.006 |

Measured as spread over mean, players 1–5, 7 and 8 agree to within 3% and player 6 to within 5%. The two smallest
players (effort ≈ 0.01) differ by 10–15%.

![Ten-player CRRA variants](figures/fig9_crra10_variants.png)

The figure follows four players round by round in six variants: the four above, plus exp with the fixed loss (§4)
and the Sobolev critic at β = 0.1 (§5). Difference of each variant's mean effort (rounds 31–40) from the baseline
(latent, η = 0.5):

| Player | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline mean effort | 0.883 | 0.661 | 0.489 | 0.299 | 0.150 | 0.0938 | 0.0457 | 0.0288 | 0.0105 | 0.0056 |
| latent, η = 0.3 | −0.6% | −1.4% | −0.1% | +0.9% | +2.0% | +4.0% | +1.9% | −1.0% | +10.4% | −13.3% |
| exp, original loss | −1.4% | +0.9% | −1.0% | +2.1% | −0.8% | −0.8% | −0.1% | −0.5% | +7.2% | −13.5% |
| exp, fixed loss | −0.6% | −1.0% | −0.4% | +1.1% | +1.4% | +0.4% | +0.2% | −3.1% | +18.5% | +1.7% |
| Sobolev β = 0.025, log | −0.9% | −1.1% | +0.9% | +0.2% | +1.4% | +3.2% | +2.9% | +1.1% | +8.6% | −0.8% |
| Sobolev β = 0.1, log | −0.8% | −0.7% | −0.2% | +0.6% | +0.8% | +4.1% | +2.9% | +0.2% | +5.0% | −3.0% |

Players 1–5 agree within 2.1% and players 6–8 within 4.1%; players 9–10 (efforts 0.011 and 0.006) differ by up to
18.5%.

## 3. Damped simultaneous fictitious play

**Update.** Write $\pi^k$ for the profile after round $k$. In round $k+1$:
1. Every player $i$ computes a converged best response $\mathrm{BR}_i^{k+1}$ against the **same frozen** profile
   $\pi^k_{-i}$, in parallel.
2. All players then move **simultaneously**:
   $$\pi_i^{k+1}(t,x) = (1-\eta)\,\pi_i^k(t,x) + \eta\,\mathrm{BR}_i^{k+1}(t,x),\qquad \eta=0.5.$$

It is a Jacobi-type update, not one player after another. The efforts are mixed at every state $(t,x)$. The
mixture is stored exactly, as an ensemble of the initial actor and all past best responses with weights
$(1-\eta)^k$ and $\eta(1-\eta)^{k-j}$; members below weight $10^{-4}$ are dropped (at most 14 members at η = 0.5).
With exact best responses, the fixed points are the Nash equilibria for every η. $\eta=1$ is the undamped
iteration of Han, Hu and Long (2020). $\eta_k=1/k$ gives the running average of all best responses' *actions*;
it is related to classical fictitious play, which averages *mixed strategies*, but not the same, because payoffs
are not linear in actions.

**Four outer schemes compared** (same inner search, latent actor, value-only critic, seed 0):

| Outer scheme | 10-player CARA, held-out | 10-player linear, held-out | players in parallel | 10-player training | 4-player CRRA vs FD (players 1–3) |
|---|---|---|---|---|---|
| averaged, $\eta_k=1/k$, 100 rounds | 1.45% | 3.59% | yes | 6.3 / 6.8 h | 3.81% (last best responses 2.88%) |
| undamped simultaneous, η = 1, 20 rounds | 88.4% (cycles) | 71.7% (cycles) | yes | 0.8 / 0.9 h | 4.50% |
| alternating (Gauss–Seidel), 20 rounds | 0.32% | 0.38% | no (one player at a time) | 5.0 / 4.8 h | 4.91% |
| **damped simultaneous, η = 0.5, 40 rounds** | **0.123%** | **0.101%** | yes | 3.6 / 7.3 h | **3.61%** |

![Outer schemes](figures/fig6_outer_schemes.png)

- **Averaged:** the network run stays close to the same averaged iteration with exact best responses; the error
  falls slowly because early best responses keep weight $1/k$.
- **Undamped:** for five rounds it follows the exact undamped iteration (CARA total effort 3.43 → 3.01 → 4.07 →
  1.85 → 7.53; Nash 3.32), then every player exits at once and it oscillates irregularly.
- **Alternating:** each round shrinks the error by about 0.49 (CARA) and 0.57 (linear), the spectral radius of the
  Gauss–Seidel iteration at the Nash point; but players must wait for each other.
- **Damped:** converges and keeps one process per player. On four-player CRRA the schemes end between 3.6% and 4.9%
  (2.9% for the averaged scheme's last best responses); there the error floor comes mostly from the learned best
  responses rather than from the outer iteration.

The averaged, undamped and alternating runs come from earlier packages (23b, 24b, 24a; the averaged runs use the
exact average of best responses for 20 rounds and a distilled average after that); their summaries are in
[results/](results/README.md).

**Why damping is needed (linearization at the Nash point).**
- **The best-response Jacobian.** In the Tullock stage game, the best response of player $i$ depends on its
  rivals through $B=\sum_{j\ne i}a_j$. The Jacobian of the joint best-response map is
  $$J = D(\mathbf 1\mathbf 1^\top - I),\qquad D=\mathrm{diag}(d_i),\quad d_i=\frac{2s_i-1}{2(1-s_i)},$$
  where $s_i$ is player $i$'s equilibrium share and the sum runs over the $m$ active players.
- **Undamped, it cycles.** With ten players the leading eigenvalue is negative (all active players move together)
  and large: spectral radius 1.96 (CARA) and 2.46 (linear). The undamped iteration oscillates.
- **Damped eigenvalues** are $1-\eta+\eta\mu$. For these benchmarks the spectrum is real, and the iteration is
  locally stable iff $\eta<2/(1-\mu_{\min})$: CARA 0.676, linear 0.578. A simple sufficient rule (since $d_i\ge-\tfrac12$) is
  $\eta<4/(m+1)$: 0.571 (CARA, $m=6$), 0.500 (linear, $m=7$).
- **Fastest local rate** is at $\eta^{\ast}=2/(2-\mu_{\max}-\mu_{\min})$: 0.574 (CARA), 0.503 (linear). At η = 0.5 the
  local rate is 0.735 (CARA) and 0.741 (linear).
- **Best-response errors.** The damped map's linearization contracts at the rate $\rho_\eta$ in the weighted norm
  $\|x\|_W^2=\sum_i x_i^2/|d_i|$ (all active shares are below 1/2 here, so $d_i<0$ and $J$ is self-adjoint in this
  norm). So for every $q>\rho_\eta$ the damped map itself is a contraction with factor $q$ on a small enough
  neighborhood of the Nash point. With best-response errors $\le\xi_k$ and pruning errors $\le\delta_k$ in that
  norm, and iterates that stay in the neighborhood,
  $\limsup_k e_k \le (\eta\,\sup_k\xi_k+\sup_k\delta_k)/(1-q)$. For $\eta\le\eta^{\ast}$ the amplification of
  best-response errors is $\eta/(1-\rho_\eta)=1/(1-\mu_{\max})\approx1.9$ (CARA and linear), the same for every
  such η. Damping also smooths best-response noise; for
  independent noise around a fixed target the variance factor would be $\eta/(2-\eta)$, but inside the
  feedback loop it depends on $J$.
- **Scope.** All of this is a local calculation for the constant CARA and linear equilibria, with a fixed active set
  (inactive players strictly inactive). It does not linearize the full feedback-policy algorithm, and it says
  nothing about the basin of attraction.

![Damping theory](figures/fig7_damping_theory.png)

**The network runs follow the theory** (figure above: solid = network, dashed = the same damped iteration with
exact best responses):

| Model | η | Local rate | Exact best responses | Network run |
|---|---|---|---|---|
| CARA | 0.4 / 0.5 / 0.6 | 0.788 / 0.735 / 0.774 | converge; < 1% at round 14 / 11 / 10 | < 1% at round 16 / 12 / 10; final held-out 0.172 / 0.123 / 0.210% |
| CARA | 0.7 | 1.070 | 2-cycle, error 70.26% | the same 2-cycle, 70.29%; all 10 probes significant |
| linear | 0.4 / 0.5 | 0.793 / 0.741 | converge; < 1% at round 15 / 27 | < 1% at round 15 / 27; final held-out 0.098 / 0.101% |
| linear | 0.55 | 0.904 (locally stable) | 2-cycle from the start, 49.16% | the same 2-cycle, 48.71%; all 10 probes significant |

- The network run tracks the exact iteration down to the network's noise floor (0.1–0.2%).
- Linear η = 0.55 is **locally** stable but falls into a 2-cycle from the actual start. Local contraction does not
  imply global convergence.
- The stable choices reach similar final errors and differ in the number of rounds. We use η = 0.5.

## 4. Latent vs exp actor

### Implementation

Both actors use the same network body, the same initialization and the same starting policy (the exp actor starts
at $f=\log$ of the latent start). The output $q$ is the effort (CARA, linear) or the spending rate (CRRA).

| | latent (default) | exp (`--actor exp`) |
|---|---|---|
| output | $q=\max(f,0)^3$: exact zeros | $q=\exp(\min(f,\log 50))>0$ |
| label $f^{\ast}$ for a target $q^{\ast}$ | $\sqrt[3]{q^{\ast}}$; exits slightly below 0 ($\ge -0.125$) | $\log(\mathrm{clip}(q^{\ast},10^{-4},50))$ |
| inactive players | exactly 0 | about $10^{-4}$ (original loss), about $4\times10^{-8}$ (fixed loss); inactive means effort ≤ $10^{-3}$ |
| upper bound on the executed output | none | 50 |

The actor is fitted to the best-response targets $y$ with a mixed loss of the **effort error** and a **label
term** (`training.fit_actor`):
$$L(f)=\frac{(a(f)-y)^2}{s^2} + \beta\,(f-f^{\ast})^2,\qquad \beta=0.3,$$
with $s$ the RMS of the targets in the table (at least 0.05). The effort term matches the evaluation metric. The
label term is an auxiliary term in the network-output coordinate: its gradient $2(f-f^{\ast})$ does not vanish
where the effort term's gradient, which carries the factor $a'(f)$, does. For latent, $a'(f)=0$ for $f\le0$, so at
such a state the effort term alone gives no gradient for re-entry; for exp, $a'(f)=a$ is tiny at tiny efforts. Both terms
vanish together when $a(f)=y$ exactly; the weight $\beta$ matters through the optimization and through how fitting
errors are traded off across rows. For latent, the label term is a two-sided square around the exit label
$-0.125$, even though every $f\le 0$ gives the same zero effort.

### Results (original loss, η = 0.5, seed 0)

| | latent | exp |
|---|---|---|
| 10-player CARA, held-out vs Nash | **0.123%** | 0.169% |
| 10-player linear, held-out vs Nash | **0.101%** | 0.225% |
| 4-player CRRA vs FD, players 1–3: all / low wealth / t = 0 | **3.61 / 6.80 / 5.00%** | 4.41 / 9.39 / 5.45% |
| 4-player CRRA, P4 absolute RMS (FD effort RMS 0.0021) | 0.0015 | 0.0018 |
| 10-player CRRA | mean efforts agree (§2); no significant probes | same |
| time per round, 10-player / 4-player CRRA | 564 s / 101 s | 754 s (+34%) / 154 s (+52%) |

exp is better on the smallest active player (CARA P6 0.49% vs 0.88%; linear P7 0.85% vs 1.38%) and worse on the
middle players (CARA P4, P5; linear P6; 4-player CRRA P2, P3).

### Why exp lost, and the fix

- **The label term is much heavier for exp.** For an unclipped positive target and a prediction near it,
  $f-f^{\ast}\approx (a-y)/a'(f)$, so the local weight of the label term relative to the effort term is
  $\beta s^2/(a'(f))^2$. With $a'(f)=3q^{2/3}$ (latent) versus $q$ (exp):
  $$R_{\exp}/R_{\text{latent}}=9\,q^{-2/3}\;\ge 9\quad(q\le 1).$$
  For exp the label term is a squared relative error, $\beta\,(a-y)^2/y^2$, so rows with small targets in a
  table of larger ones get a large weight. Example with $s=0.3$: at $y=0.3$ and a 10% error, the label term is
  27% of the effort term for exp and 1.4% for latent; at $y=0.01$ it is 245 times the effort term for exp and
  1.3 times for latent.
- **Zero and near-zero targets get the clipped label $\log 10^{-4}$** (CARA, linear: effort $10^{-4}$; CRRA:
  spending rate $10^{-4}$, that is effort $10^{-4}x_i/c_i$). This is an anchor of the label term, not a floor on
  the output: the two-sided square pulls the output toward it from above and from below. With $\beta=0.3$, an
  exit row predicted at effort $10^{-3}$ has a label term of 1.59, about 160 times the effort term of an ordinary
  row with a 10% error at $y=0.3$.
- **Frozen-target test** (4-player CRRA). Both actors fit the same target table, built from the round-40 critic
  and rivals, from the same start. Held-out absolute RMSE of effort after 200 Adam steps (the per-round budget):

  | | latent | exp, original loss | exp, fixed loss |
  |---|---|---|---|
  | P2 | 0.090 | 0.177 | 0.085 |
  | P3 | 0.083 | 0.206 | 0.087 |

  With long budgets (10,000 steps) a gap remains on P3: 0.0226 (latent) vs 0.0281 (exp, fixed loss).
- **Fix** (`--actor-latent-weight 0.03 --exp-near-zero one_sided`). Only the label term changes:
  - $\beta=0.03$. This was not tuned: at $q=0.3$ the local match to latent is about 0.015.
  - On rows whose effort target is $y\le10^{-3}$ (exits included), the label term becomes one-sided,
    $\beta\,[f-f_{\text{off}}]_+^2$ with $f_{\text{off}}=\log(c_i10^{-3}/x_i)$ (CRRA) or $\log 10^{-3}$ (CARA,
    linear): it asks only for effort ≤ $10^{-3}$, not for a point value. Every other row keeps
    $\beta\,(f-f^{\ast})^2$.
  - The effort term is unchanged on every row: near-zero rows are still fitted to their own target $y$, and rows
    with $y=0$ keep being pushed toward zero.

  Both are standard ingredients (rebalancing an auxiliary loss term; a one-sided quadratic penalty for an
  inequality, as for censored targets). The values are hand-chosen; $10^{-3}$ is the threshold at which a player
  counts as inactive. In a formal-size pilot, round-2 actor fit errors dropped from 0.109 / 0.113 / 0.111 / 0.023
  to 0.045 / 0.050 / 0.057 / 0.014 (P1–P4).

### Result of the fix: full run, 4-player CRRA vs FD (η = 0.5, seed 0)

| | latent | exp, original loss | exp, fixed loss |
|---|---|---|---|
| players 1–3: final / previous round / last best responses | 3.61 / 3.58 / 3.78% | 4.41 / 4.62 / 4.83% | **3.39 / 3.45 / 3.50%** |
| players 1–3, average over rounds 31–40 | 3.89% | 4.76% | **3.69%** |
| P1 / P2 / P3 | 2.96 / 4.19 / 5.24% | 3.14 / 5.85 / 6.92% | 2.99 / 4.13 / 4.20% |
| low wealth / t = 0, players 1–3 | 6.80 / 5.00% | 9.39 / 5.45% | 6.66 / 4.66% |
| P4 absolute RMS (FD effort RMS 0.0021) | 0.0015 | 0.0018 | 0.0016 |
| largest best-response residual, rounds 21–40 (mean) | 3.74% | 4.52% | 2.82% |
| final probes | P3 −6.3e-4, significant | none significant | none significant |
| training time | 1.1 h | 1.7 h | 1.7 h |

![Latent vs exp, four-player CRRA vs FD](figures/fig2_exp_actor_fd.png)

- **Actor training (right panel).** The original exp fits its own targets worse: the RMSE of the actor fit after the
  last inner round averages 0.0155 over rounds 31–40, against 0.0097 for latent and 0.0079 for the fixed exp,
  with spikes up to 0.077.
- The fix removes exp's gap. By own-wealth bucket (states where the FD Nash mines), the original exp was worse
  than latent in every bucket of P2 and P3. Most of its aggregate gap came from middle and high wealth, where most
  states are. At wealth ≥ 0.2 the fixed exp is as accurate as latent or better (P3 at wealth ≥ 0.5: 3.1% vs 4.5%
  latent vs 5.6% original).

  | Player 3, own wealth (FD mines) | latent | exp, original loss | exp, fixed loss | FD mean effort |
  |---|---|---|---|---|
  | 0.05–0.2 | 26.5% (mean 0.053) | 49.8% (mean 0.063) | 32.6% (mean 0.052) | 0.069 |
  | 0.2–0.5 | 9.4% | 12.8% | 8.7% | 0.222 |
  | ≥ 0.5 | 4.5% | 5.6% | 3.1% | 0.631 |

- One gap remains: P3 at low-to-middle wealth (0.05–0.2), 32.6% vs 26.5% for latent. There both underspend (mean
  effort 0.053 and 0.052 vs FD 0.069). The original exp had the largest relative error in this bucket (49.8%)
  with a mean effort close to FD (0.063), so its error there was scatter rather than a downward bias.
- The differences between latent and the fixed exp (about 0.2 percentage points) are within single-seed noise.
- During training, the fixed loss never labelled a positive target at the floor. In the last rounds, 20–30% of
  the near-zero rows of P2 and P3 (2–3% of all their rows) were fitted above the threshold. Only the effort term
  pushes that residual effort down; on the states where the FD Nash does not mine, the fixed exp's absolute
  error stays at 0.0004–0.0010.

### Result of the fix: ten players (η = 0.5, seed 0)

| | latent | exp, original loss | exp, fixed loss |
|---|---|---|---|
| CARA, held-out vs Nash: final (monitor average, rounds 31–40) | **0.123%** (0.160%) | 0.169% (0.196%) | 0.152% (0.188%) |
| linear, held-out vs Nash: final (monitor average, rounds 31–40) | **0.101%** (0.132%) | 0.225% (0.238%) | 0.132% (**0.135%**) |
| CRRA, mean effort vs latent (rounds 31–40) | — | P1–P8 within 2.1%, P10 −13.5% | P1–P7 within 1.4%, P8 −3.1%, P9 +18.5% (effort 0.012) |
| final probes (CRRA) | none significant | none significant | none significant |
| effort of inactive players (CARA, linear) | exactly 0 | $10^{-4}$ | about $4\times10^{-8}$ |
| training time: CARA / linear / CRRA | 3.6 / 7.3 / 6.3 h | 3.4 / 7.4 / 8.4 h | 3.4 / 5.1 / 8.7 h |

- **Linear.** The gap is gone. Over the last ten rounds the fixed exp averages 0.135%, against 0.132% for latent;
  the final 0.132% vs 0.101% is within that round-to-round range. Per player, the fixed exp is better on the
  smallest active miner (P7 0.35% vs 1.38%) and worse on P1 (0.17% vs 0.06%).
- **CARA.** The gap only narrows (0.152% vs 0.123%, original 0.169%). Per player (P1–P6), fixed exp 0.15 /
  0.08 / 0.06 / 0.21 / 0.16 / 1.04% vs latent 0.15 / 0.04 / 0.07 / 0.04 / 0.12 / 0.88%; the largest differences
  are P4 and P6. The fixed exp's P6 moves between rounds (previous round: 0.47%, against 0.86% for latent), so part
  of the gap may be single-seed noise.
- **CRRA.** The fixed exp agrees with latent, and no probe is significant.
- **Inactive players.** With the fixed loss, inactive players ended near $4\times10^{-8}$. Below the threshold
  the label term no longer acts, and the effort term (target 0) keeps pushing effort down. The original loss
  anchored these states near $10^{-4}$ through the label. The value $4\times10^{-8}$ is a training outcome, not
  set by the loss; in practice it is zero, though not exact.

Things the loss fix cannot change: exp has no exact zeros, and it is slower on CRRA (+52% on 4 players, +38% on
10 players; on CARA and linear it was not slower).

![Latent vs exp](figures/fig8_exp_vs_latent.png)

Per round on ten players: all three actors follow the exact-best-response iteration down to the noise floor. On
CARA they stay together afterwards; on linear, over rounds 31–40, the original exp stays at 0.17–0.30% while latent
and the fixed exp are at 0.09–0.19%.

## 5. Sobolev critic

### Method

The best response uses derivatives and jumps of the critic (§1), so we add derivative information to the critic
fit. The critic's residual part is $R=(T-t)N$; its label is $Y-g$, the realized terminal cost $Y$ of the game minus
the terminal cost $g=g_i(x_i)$ at the current state. The loss is MSE $+\,\beta S$ with
$$S=\mathbb E\big[\,|\nabla R|^2 + 2\,(Y-g)\,(\Delta R+\nabla R\cdot s)\,\big],\qquad s=\nabla_x\log p_t(x).$$
By integration by parts, with the exact score of the sampling law and vanishing boundary terms,
$S=\mathbb E|\nabla R-\nabla h|^2-\mathbb E|\nabla h|^2$ with $h=\mathbb E[Y-g\mid t,x]$: over an unrestricted function
class it has the same minimizer and adds gradient supervision. The score $s$ of the state distribution is learned
per player by implicit score matching ($\mathbb E[\tfrac12|s|^2+\nabla\cdot s]$). It is refitted at the start of
every best-response search and frozen during it (`finite_player_mining/sobolev.py`); since the actor moves during
the search, the score lags slightly behind the current state law. β = 0.025.

### Original results: no gain, and CRRA much worse

| | value-only | Sobolev (original) |
|---|---|---|
| 10-player CARA, held-out | 0.123% | 0.139% |
| 10-player linear, held-out | 0.101% | 0.139% |
| 4-player CRRA vs FD, players 1–3 | **3.61%** | 5.72% |
| 4-player CRRA, P4 absolute RMS | 0.0015 | **0.158** (P4 spends heavily where the FD Nash does not mine) |
| time per round | — | +36–73% |

### Diagnosis: two causes

**1. Heavy tails in physical wealth coordinates (CRRA).** The physical score is $(s_z-1)/x$ ($z=\log x$), and for
$\gamma>1$ the terminal cost $g$ grows like $x^{1-\gamma}$ as $x\to0$. So the score and the label $Y-g$ both blow
up at low wealth for the risk-averse players, and a few low-wealth states dominate the Sobolev term. In the 4-player CRRA game, under the initial profile:

| Player (γ) | MSE term, sd | Sobolev integrand sd, physical | Sobolev integrand sd, log coordinates | share of the physical second moment from wealth < 0.05 |
|---|---|---|---|---|
| P1 (0.5) | 0.23 | 2.9 | 0.14 | 0.3% |
| P3 (1.5) | 1.5 | 129 | 0.65 | 86% (from 0.2% of samples) |
| P4 (2.0) | 32 | 43,756 | 117 | 97.5% (from 1.2% of samples) |

The same shows up during training. At the last critic update of every search, in physical coordinates P4's Sobolev
term (times β) is about as large as its MSE term in every round, and the other players' ratio jumps over two orders
of magnitude from round to round. In log coordinates the ratio is about 10⁻³ for P1–P3 and 0.1–0.2 for P4, and it
is steady:

![Sobolev critic training](figures/fig10_sobolev_critic_training.png)

**2. The score network overfits cumulatively.** Each refresh warm-started on only 2,048 games. We tested this on
the 4-player CARA game, where the exact score is known. Relative error of the learned score after 40 refreshes:

| Score fit | Relative error |
|---|---|
| original: 2,048 games per refresh | **1.15** |
| 8,192 games | 0.30 |
| 8,192 games + validation on 2,048 independent games, keeping the best network | **0.12** |
| 8,192 games + validation split by time–state pairs | 1.08 (states from one game are strongly correlated) |

The same drift is visible in the 10-player CRRA run (figure below).

![Score overfitting](figures/fig3_score_overfitting.png)

### Fix

- **Log-wealth coordinates for CRRA** (`--sobolev-coordinates log`). The same identity in $z=\log x$ (no $1/x$
  factors):
  $$S_z=\mathbb E\big[|\nabla_zR|^2+2(Y-g)(\Delta_zR+\nabla_zR\cdot s_z)\big].$$
  Since $\partial_{z_j}R=x_j\,\partial_{x_j}R$, this weights gradient errors by $x_j^2$: the same minimizer over an
  unrestricted function class, but a different norm, so the fitted network differs.
- **Validated score fits** (`--score-validation-games 2048 --score-refresh-games 8192`). Every score fit uses
  8,192 fresh games, checks the loss on 2,048 independent games every 50 steps, and keeps the best network.

### Results after the fix (β = 0.025, seed 0)

| | value-only | Sobolev, original | Sobolev, fixed |
|---|---|---|---|
| 4-player CRRA vs FD, players 1–3 | 3.61% | 5.72% | **3.42%** (log + validated score) |
| 4-player CRRA, P4 absolute RMS | 0.0015 | 0.158 | 0.0017 |
| 10-player CARA, held-out | 0.123% | 0.139% | **0.112%** (validated score) |
| 10-player linear, held-out | 0.101% | 0.139% | **0.072%** (validated score) |
| 10-player CRRA | — | P10's mean effort 29% below value-only | agrees with value-only (§2 table); no significant probes |
| time per round | 1× | 1.4–1.7× | 1.0–2.3× |

![Sobolev, four-player CRRA vs FD](figures/fig4_sobolev_fd.png)

Also measured on 4-player CRRA:
- **log coordinates only:** 3.43%;
- **validated score in physical coordinates:** 2.87% (P1 1.89% vs 2.96%), but P4 spends again (absolute RMS
  0.015).

At β = 0.025 the fixed critic is no longer harmful, but its gains are within single-seed noise (0.2–0.4
percentage points round to round).

### Making it help: a stronger term, or the right coordinates per player (4-player CRRA vs FD)

At β = 0.025 in log coordinates the Sobolev term is weak: its noise is only 1–9% of the MSE term's. Physical
coordinates make it strong for P1 (whose tail is light, and where it helped) but break P4. We tried two remedies:
- **a larger β in log coordinates;**
- **per-player coordinates** (package option `--sobolev-coordinates physical,physical,log,log`: player i's critic
  takes its whole Sobolev term, all state coordinates, in the coordinates chosen for player i).

All runs use validated score fits.

| | P1–P3: final | P1–P3, rounds 31–40: mean (min–max) | P1 / P2 / P3 (final) | P4 abs. RMS | low wealth / t = 0 | training |
|---|---|---|---|---|---|---|
| value-only | 3.61% | 3.89% (3.58–4.16) | 2.96 / 4.19 / 5.24% | 0.0015 | 6.80 / 5.00% | 1.1 h |
| log, β = 0.025 | 3.42% | 3.85% (3.42–4.44) | 2.90 / 4.20 / 4.56% | 0.0017 | 6.52 / 4.73% | 2.6 h |
| log, β = 0.05 | 3.13% | 3.49% (3.13–3.79) | 2.75 / 3.98 / 3.76% | 0.0016 | 6.44 / 4.23% | 2.7 h |
| log, β = 0.1 | **2.94%** | 3.20% (2.94–3.51) | 2.44 / 3.80 / 3.92% | 0.0016 | 6.15 / 3.87% | 2.0 h |
| log, β = 0.2 | 3.17% | 3.09% (2.98–3.26) | 2.31 / 4.98 / 4.22% | 0.0017 | 6.12 / 3.96% | 2.1 h |
| physical, β = 0.025 | 2.87% | 3.07% (2.87–3.29) | 1.89 / 4.65 / 4.12% | **0.015** (P4 fails) | 5.94 / 3.86% | 2.7 h |
| P1–P3 physical, P4 log, β = 0.025 | 3.09% | 3.14% (2.96–3.37) | 2.02 / 5.19 / 4.31% | 0.0014 | 5.96 / 4.14% | 2.8 h |
| P1–P2 physical, P3–P4 log, β = 0.025 | **2.92%** | **3.07% (2.86–3.24)** | 1.81 / 4.09 / 4.89% | 0.0016 | **5.69 / 3.86%** | 2.7 h |

![Sobolev variants](figures/fig5_sobolev_variants.png)

- **A stronger term helps.** In log coordinates the error falls from β = 0.025 to β = 0.1 and levels off by
  β = 0.2 (late-round mean 3.20% and 3.09%).
- **The right coordinates per player help as much.** P1–P2 physical, P3–P4 log, at the original β = 0.025, is as
  accurate as all-physical (late-round mean 3.07%) without breaking P4, and has the lowest low-wealth error
  (5.69%).
- **The improved variants all cluster near 3.1%.** Their ranges over rounds 31–40 lie entirely below the
  value-only range (3.58–4.16%): one seed, but the gain is larger than the round-to-round noise.
- **Where the gain comes from.** Mostly P1, at every wealth level (with β = 0.1: low wealth 15.9% vs 18.4%,
  wealth 0.05–0.2 8.5% vs 10.7%), then P3 at high wealth. P2 moves either way between variants, and P3 at
  low-to-middle wealth does not improve.
- **P4 stays at the FD level** in every log or per-player variant, and no final probe is significant.
- **Cost.** About 2× the time per round of value-only.

### Ten players with a larger weight

| held-out vs Nash: final (monitor average, rounds 31–40) | value-only | β = 0.025 | β = 0.1 |
|---|---|---|---|
| CARA (physical coordinates) | 0.123% (0.160%) | **0.112%** (0.153%) | 0.177% (0.153%) |
| linear (physical coordinates) | 0.101% (0.132%) | **0.072%** (0.129%) | 0.141% (0.159%) |

CARA and linear wealth can be negative, so they use physical coordinates, and they have no heavy tails. Their
errors are already at the ~0.1–0.2% noise floor, and β = 0.1 does not help (linear is slightly worse); β = 0.025
stays the choice there.

### Ten-player CRRA with a larger weight

Log coordinates and validated score fits. There is no reference for ten-player CRRA, so the runs are compared
with each other: mean effort of each player on the monitor states, averaged over rounds 31–40, and final probes.

| | value-only | β = 0.025 | β = 0.1 |
|---|---|---|---|
| mean effort P1 / P2 / P3 / P4 / P5 | .883 / .661 / .489 / .299 / .150 | .876 / .654 / .494 / .299 / .152 | .877 / .656 / .488 / .301 / .151 |
| mean effort P6 / P7 / P8 / P9 / P10 | .0938 / .0457 / .0288 / .0105 / .0056 | .0968 / .0470 / .0291 / .0114 / .0056 | .0976 / .0470 / .0289 / .0110 / .0054 |
| difference from value-only | — | P1–P8 within 3.2%, P9 +8.6% | P1–P5 within 0.8%, P6 +4.1%, P9 +5.0%, P10 −3.0% |
| last round with a significant gain | 8 | 28 | 8 |
| final probes (64 steps) | none significant (largest gain 4.5e-4) | none significant (largest gain 5.8e-4) | P2 significant: gain 9.0e-4, 95% CI of the cost change [−1.6e-3, −1.7e-4]; the other nine not |
| rejections | 1 | 2 | 0 |
| training | 6.3 h | 12.2 h | 10.6 h |

- **The three runs reach the same profile.** The five largest miners agree within 1%. The small miners (efforts
  0.005–0.1) differ by up to 4–9%, more than their round-to-round variation within one run (0.3–6%), and the
  two Sobolev runs agree with each other (within 3.4% for P1–P10) more than with value-only on P6 and P9. With
  one seed per setting we cannot tell whether that is the Sobolev term or run-to-run variation.
- **No reference, so no ranking.** A gain like the one on 4-player CRRA (mostly P1's) cannot be shown here.
- **One probe is significant** (β = 0.1, P2: a deviation lowers its cost by 9.0e-4 at 64 steps, 2.4 SE, and
  9.7e-4 at 128 steps, 2.6 SE). Value-only and β = 0.025 had none here; value-only 4-player CRRA had one of
  similar size (P3, −6.3e-4). P2's mean effort is within 0.7% of value-only. With one seed we cannot tell noise
  across ten probes from a small real error.


## 6. Starting from a random policy

Every run above starts from a constant policy: effort 0.32 per player with ten players and 0.8 with four (CARA,
linear), or a constant spending rate (CRRA), with the actor's last layer set to zero. With the exp actor the start
can instead be a randomly initialized network (`--actor-init`):

| Start | Actor output at the start (log effort or log spending rate) |
|---|---|
| constant (default) | log of the constant start; last layer zero |
| perturbed | log of the constant start plus a random network output $N(t,x)$ (last layer at PyTorch's default initialization) |
| random | $N(t,x)$ alone, with no offset |

The random part is drawn from the seed. For seed 0 the per-player mean of $N$ lies between −1.5 and +1.6, so a
perturbed start multiplies each player's constant start by about 0.2–5. The random start is far from equilibrium:
in the ten-player games the players' mean initial efforts range from 0.32 to 3.50 (total about 11.8, against 3.2
for the constant start and 3.3 for the CARA Nash), and the first-round error is 131–138%; for four-player CRRA it is
341%.

![Random start](figures/fig12_random_start.png)

**Ten players** (exp actor with the fixed loss, η = 0.5, 40 rounds, seed 0):

| | CARA, constant start | CARA, random start | linear, constant start | linear, random start |
|---|---|---|---|---|
| round 1 (monitor states) | 46.8% | 137.9% | 48.7% | 131.2% |
| first round below 5% / 1% | 7 / 12 | 10 / 14 | 21 / 27 | 27 / 33 |
| rounds 31–40, average (monitor states) | 0.188% | 0.355% | 0.135% | 0.702% |
| final, held-out | **0.152%** | **0.283%** | **0.132%** | **0.483%** |
| active set (held-out) | 100% | 100% | 100% | 100% |
| significant final probes (active players) | P5, gain 1.3e-4 | P4, gain 5.9e-5 | none | none |
| training | 3.4 h | 4.6 h | 5.1 h | 6.9 h |

Per player (held-out relative RMSE, final profile):

| Player | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| CARA, constant start | 0.15% | 0.08% | 0.06% | 0.21% | 0.16% | 1.04% | — |
| CARA, random start | 0.19% | 0.18% | 0.18% | 0.28% | 0.95% | 1.26% | — |
| linear, constant start | 0.17% | 0.11% | 0.08% | 0.05% | 0.16% | 0.14% | 0.35% |
| linear, random start | 0.36% | 0.28% | 0.36% | 0.65% | 1.11% | 0.84% | 2.59% |

**Four-player CRRA vs the FD Nash** (players 1–3; η = 0.5, 40 rounds, seed 0):

| | latent, constant | exp, constant | exp, perturbed | exp, random |
|---|---|---|---|---|
| round 1 | 73.6% | 73.4% | 108.4% | 340.8% |
| first round below 5% | 11 | 11 | 14 | 27 |
| rounds 31–40: mean (min–max) | 3.89% (3.58–4.16) | 3.69% (3.39–3.86) | 3.72% (3.49–3.90) | 4.36% (4.21–4.56) |
| final | 3.61% | **3.39%** | 3.49% | 4.21% |
| low wealth / t = 0 | 6.80 / 5.00% | 6.66 / 4.66% | 7.22 / 4.65% | 7.66 / 5.71% |
| P4 absolute RMS, largest over rounds 31–40 | 0.0017 | 0.0017 | 0.0017 | 0.0020 |
| significant final probes | P3 | none | none | none |
| training | 1.1 h | 1.7 h | 2.5 h | 2.5 h |

- **The same equilibrium.** From every start the runs converge to the same equilibrium: no divergence or
  oscillation, an exact active set, and no meaningful deviation found by the final probes.
- **More rounds.** The random start reaches 5% 3 (CARA), 6 (linear) and 16 (four-player CRRA) rounds later than the
  constant start, and at round 40 its error is still higher.
- **Linear: the outer iteration itself is slow.** The network run tracks the exact-best-response iteration started
  from the same mean efforts (dashed). That iteration is still at 0.11% at round 40 and stays below 0.1% from
  round 41, so the delay comes from damped FP, not from learning; a few more rounds should close the gap (not yet
  run).
- **CARA: learning error.** The exact iteration from the random start is below 0.1% by round 19, so the remaining
  gap (0.28% vs 0.15%, mostly player 5) is learning error. It is comparable with the constant start's own
  round-to-round variation (0.12–0.39% over rounds 22–40); one seed cannot separate the two.
- **Four-player CRRA.** The random start is still improving at round 40 (4.65% at round 30). A perturbed start,
  random in shape but at a sensible scale, is as accurate as the constant start and about 3 rounds slower.
- **Gains vanish early.** Both four-player runs with random parts have no significant gain after round 9, when the
  random start was still 11.4% from the FD Nash: gains are second order and are not a convergence test.

---

## Scope and limitations

- **One seed.** Every run uses seed 0 (for the random starts of §6, also one random draw). Ranges over rounds 31–40
  are variation within one run, not across seeds.
- **Monitor states (CARA, linear).** They are simulated under the analytic Nash law and used by the inner stopping
  rule. The analytic solution is never a target, a label or a loss term, but it decides where policy changes are
  measured. Monitor states from the initial profile (as for CRRA) would remove this dependence; that run has not
  been made yet. The archived run summaries describe the benchmark as "evaluation only"; read this as "never a
  training target".
- **Damping theory is local.** It linearizes the constant-strategy best-response map at the Nash point, with a
  fixed active set. It does not cover the feedback-policy algorithm or the basin of attraction (linear, η = 0.55).
- **Approximate best responses.** Each search stops by a stationarity rule or a budget; the acceptance test is a
  safeguard against bad searches, not an optimality certificate.
- **Policy class.** The latent actor's output has no upper bound when executed (for CRRA only the regression
  targets are capped, at a spending rate of 50). The exp actor's output is capped at 50. A convergence theory needs an
  admissible class with bounds or growth limits; with Gaussian initial wealth (CARA), for example, an unbounded
  polynomial tail of the effort can make the expected cost infinite even when sample averages look fine.
- **Gains and probes.** Both come from finite searches. No significant gain is evidence, not a certificate or an
  upper bound on exploitability.
- **Sobolev critic.** Log coordinates change the gradient norm, and the score is frozen within each search (§5).
- **Simulation.** Between events and grid times the action (or spending rate) is frozen: a time-discretization
  error. CRRA wealth stays positive under the exponential update.
- **References.** The FD Nash is a numerical solution (p41 vs p61: 0.99%).

## Code and how to run

```
finite_player_mining/   the package
  fictitious_play.py      damped simultaneous FP driver (rounds, mixtures, acceptance test, reports, resume)
  crra_experiment.py      one best-response search step (critic fit -> targets -> actor fit)
  training.py             critic and actor fits, local Hamiltonian and best-response targets
  networks.py             critic V = g + (T - t) N, latent and exp actors, spending-rate actors
  model.py, simulator.py  the game: costs, initial laws, event-driven simulation (Poisson events, frozen drift)
  sobolev.py              Sobolev critic objective (physical and log coordinates), score networks
  fd_general.py           finite-difference HJB solver (4-player CRRA reference)
scripts/                FD comparison (fp_fd_compare.py), run summaries (summarize_runs.py)
della/                  Slurm submission scripts for Princeton Della
tests/                  143 unit and integration tests
results/                summaries of every run in this README and the FD comparison reports
figures/                the figures above
```

Python 3.11+ with `torch==2.12.0` and `numpy==1.26.3` (`requirements.txt`). Run everything from the repository
root.

```bash
python -m unittest discover -s tests          # 143 tests, about 6 minutes; 2 skip
# a tiny execution check (not an accuracy run)
python -m finite_player_mining.fictitious_play --model crra --players 4 --mode smoke --workers 2 --threads 1 --output /tmp/fp_smoke
# a full 10-player CARA run (one worker process per player)
python -m finite_player_mining.fictitious_play --model cara --players 10 --outer-damping 0.5 --outer-iterations 40 \
    --workers 10 --threads 1 --seed 0 --output /absolute/new/folder
```

Options:
- `--model cara|linear|crra` and `--players 4|10`;
- `--actor exp`, with the fix `--actor-latent-weight 0.03 --exp-near-zero one_sided`, and its start
  `--actor-init constant|perturbed|random` (§6);
- `--sobolev-beta 0.025 --sobolev-coordinates log --score-validation-games 2048 --score-refresh-games 8192`.

Each run writes `report.json`, `fp_summary.md` (a readable summary, as in `results/runs/`) and `checkpoint.pt`. An
interrupted run continues with `--resume`.

On Della: `bash della/submit_damped.sh MODEL PLAYERS ETA ROUNDS /absolute/OUTPUT [SEED] [options]` (one CPU per
player, 12 h limit with a clean pause and `--resume`). For the FD comparison:
`bash della/submit_fp_fd_compare.sh /absolute/OUTPUT RUN [RUN ...]`.

**Provenance.** The code is package `FiniteAgentGames-Clean-DampedFP-PlayerCoords-20261129b` (source hash
`8245105d…4036`) plus the `--actor-init` option of package 30a (`FiniteAgentGames-Clean-DampedFP-RandomInit-20261130a`,
checkpoint version 10) and two small fixes made here: the linear branch of `MiningGame.constant_values` /
`constant_value_gradients` (reference helpers, not used by training; 5 new tests), and a Python 3.11-compatible
f-string in `scripts/summarize_runs.py`. The runs in this README were made with earlier packages:
- 25a / 26a: value-only latent;
- 26b: Sobolev;
- 26d: exp;
- 28a: Sobolev fix;
- 29a: exp loss fix;
- 29b: per-player Sobolev coordinates;
- 23b, 24a, 24b: the averaged, alternating and undamped outer schemes (§3);
- 30a: the perturbed and random starts (§6).

Each package added options only. At every step, the new package with the old options was checked bitwise against
the old package on smoke runs (checkpoints and reports identical). Each run's `fp_summary.md` states its options.

## Glossary

- **Monitor states.** A fixed set of states used by the inner stopping rule and to track policies across rounds;
  simulated under the analytic Nash profile (CARA, linear) or the initial profile (CRRA).
- **Held-out error.** Relative RMSE of efforts against the analytic Nash on 24,000 independent games simulated
  under the Nash profile (64 time steps), pooled over players.
- **Gain** of player $i$ in round $k$: $J_i(\text{mixture})-J_i(\text{new best response})$ against the previous
  profile, on paired games. Summed over players, it is the improvement the searches found: an estimate of (and,
  as searches are finite, typically below) the exploitability of that profile.
- **Best-response residual.** RMS of (new best response − mixture) relative to the mixture: the step an undamped
  scheme would take.
- **Probe.** After the last round, a fresh best-response search per player against the final profile, with a 95%
  interval for the paired cost change. A significant cost reduction would mean the profile is not an equilibrium;
  none is evidence, not proof.
