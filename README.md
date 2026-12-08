# Finite-player mining games: damped fictitious play with neural best responses

Approximate Nash equilibria of an $`N`$-player continuous-time mining game with CARA, risk-neutral (linear) and CRRA
utilities, all computed with the same algorithm. CARA and linear are checked against the analytic Nash, four-player
CRRA against a finite-difference (FD) solution of the HJB system.

**Method** ([§1](#1-method))

1. Damped simultaneous fictitious play, $`\eta=0.5,`$ 60 rounds: all players best-respond to the same profile and move
   together. Its fixed points are the Nash equilibria, and a linearization at the Nash point gives the damping threshold.
2. Best responses by a model-based actor–critic: the critic evaluates the current policy by Monte Carlo regression
   on realized costs, and the actor moves halfway to the pointwise minimizer of the Hamiltonian.
3. Exponential actor $`a=e^f`$ from a random start: positive and smooth, with a nonzero gradient at every effort level.
4. Sobolev critic: fitted on values and, through a score-based identity, on gradients.

**Results** ([§2](#2-results))

- Ten players, CARA and linear: the relative effort error against the analytic Nash on held-out games is 0.341% and
  0.423%, and the set of active miners is right in 99.995% and 99.983% of the states.
- Four players, CRRA with a low-wealth penalty: 2.39% against the FD equilibrium, whose own error is about 1.9%, and
  2.0–3.5% over six equilibrium structures. The Sobolev critic helps here: with a value-only critic the error is 4.70%.
- Ten players, CRRA: no significant gain in the last ten rounds; final probes find cost reductions of about
  $`2\times10^{-3}`$ for two of the ten miners.

**Contents.** [§0 Game](#0-the-game) · [§1 Method](#1-method) · [§2 Results](#2-results) ·
[Results index](results/README.md)

---

## 0. The game

- $`N`$ miners with wealth $`X_i(t),`$ $`t\in[0,T],`$ $`T=1\text{.}`$ Miner $`i`$ chooses an effort $`a_i(t,X)\ge0,`$ a feedback on time
  and the whole wealth vector, and pays for it: $`dX_i=-c_i\,a_i\,dt\text{.}`$
- Blocks arrive at rate $`\lambda=2;`$ each goes to miner $`i`$ with probability $`a_i/\sum_j a_j`$ and raises the winner's
  wealth by $`r=0.5\text{.}`$
- Each miner minimizes $`\mathrm{E}[g_i(X_i(T))]\text{.}`$

| Utility | Terminal cost $`g_i(x)`$ | Initial wealth | Reference solution |
|---|---|---|---|
| CARA | $`e^{-\gamma_i x}/\gamma_i`$ | $`N(1,0.5^2)`$ | analytic Nash |
| linear | $`-x`$ | $`N(1,0.5^2)`$ | analytic Nash |
| CRRA | $`-\tilde U_i(x),`$ below | lognormal, mean 1, sd 0.5 | FD solution (four players) |

CRRA uses the power utility of Li, Reppen and Sircar with a low-wealth penalty:

```math
\tilde U_i(x)=\frac{x^{1-\gamma_i}-1}{1-\gamma_i}-M\Big(\frac{(L-x)_+}{L}\Big)^4,\qquad \gamma_i\in(0,1),\quad M=10,\quad L=0.2\text{.}
```

Above $`L`$ it is the power utility; below $`L`$ the quartic term makes ending poor costly (why the penalty, its
properties and how much it changes the game: §2.2). The simulator holds the
spending rate $`u_i=c_ia_i/X_i`$ fixed over each time step, $`X_i\leftarrow X_ie^{-u_i\Delta t},`$ so wealth stays
positive.

The games of §2:

| Utility | Players | Costs $`c_i`$ | Risk aversions $`\gamma_i`$ | Active miners at the reference equilibrium |
|---|---|---|---|---|
| CARA | 10 | 0.2 to 0.3, evenly spaced | 0.25 to 0.75, evenly spaced | 1–6 (analytic Nash) |
| linear | 10 | 0.2 to 0.3, evenly spaced | none | 1–7 (analytic Nash) |
| CRRA | 10 | 0.2 to 0.3, evenly spaced | 0.2 to 0.8, evenly spaced | no reference solution (§2.4) |
| CRRA (game C) | 4 | 0.2, 0.3, 0.25, 0.65 | 0.2, 0.4, 0.6, 0.8 | 1–3 (FD equilibrium); miner 4 barely mines, effort RMS $`10^{-4}`$ |

In the ten-player games costs and risk aversions both rise with the miner's index, so costlier miners are more risk
averse. §2.3 adds five other four-player CRRA games.

Under CARA and linear utility the Nash equilibrium is constant in time and wealth: it is the equilibrium of a static
contest. With $`\theta_i=\gamma_ic_i/(\lambda(1-e^{-\gamma_ir}))`$ (CARA) or $`\theta_i=c_i/(\lambda r)`$ (linear),

```math
a_i^*=A\,(1-\theta_iA)_+,\qquad A=\sum_ja_j^*=\frac{m-1}{\sum_{j\ \text{active}}\theta_j},
```

where the $`m`$ active miners are those with $`\theta_iA<1\text{.}`$ The Nash efforts:

| Miner | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8–10 | Total $`A`$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CARA | 0.976 | 0.812 | 0.644 | 0.472 | 0.297 | 0.117 | 0 | 0 | 3.32 |
| linear | 0.975 | 0.825 | 0.675 | 0.525 | 0.375 | 0.225 | 0.075 | 0 | 3.67 |

## 1. Method

### 1.1 Overview

![Algorithm flowchart](figures/fig1_algorithm_flowchart.png)

### 1.2 Best response of player $`i`$

Against frozen rivals, repeat steps 1–4:

**1. Critic.** $`V_i(t,x)=g_i(x_i)+(T-t)\,N_i(t,x),`$ fitted on the realized terminal costs of fresh games with the loss
of §1.4.

**2. Hamiltonian.** With $`G_{ii}=\partial_{x_i}V_i,`$ $`Z_{ij}=V_i(x+re_j)-V_i(x)`$ and rival efforts frozen,

```math
H_i(a)=-c_i\,a\,G_{ii}+\lambda\,\frac{a\,Z_{ii}+E}{a+B},\qquad B=\sum_{j\ne i}a_j,\quad E=\sum_{j\ne i}a_jZ_{ij}\text{.}
```

With $`p=-c_iG_{ii}`$ and $`Q=\lambda(E-B\,Z_{ii})=\lambda\sum_{j\ne i}a_j(Z_{ij}-Z_{ii}),`$ splitting the fraction gives

```math
H_i(a)=p\,a+\lambda Z_{ii}+\frac{Q}{a+B},\qquad H_i'(a)=p-\frac{Q}{(a+B)^2},\qquad H_i''(a)=\frac{2Q}{(a+B)^3}\text{.}
```

When $`B,p,Q>0,`$ $`H_i`$ is convex and its stationary point solves $`(a+B)^2=Q/p,`$ so $`\hat a=\sqrt{Q/p}-B;`$ the
minimizer over $`a\ge0`$ is $`\max(\hat a,0)\text{.}`$

**3. Target.** $`q=\max(0,(1-\alpha)\,a+\alpha\,\hat a)`$ with $`\alpha=0.5\text{:}`$ halfway to the stationary
point, cut at zero. It never increases $`H_i,`$ which is convex in $`a,`$ and it is a preconditioned projected
policy-gradient step:

```math
q=\max\big(0,\,a-\alpha\,\kappa(a)\,\partial_aH_i(a)\big),\qquad \kappa(a)=\frac{(a+B)^2}{p\,(a+\hat a+2B)}>0\text{.}
```

Rows with $`Q\le0,`$ $`p\le0`$ or no active rival are handled separately.

**4. Actor.** Fit the actor to the targets (§1.3).

Let $`J_i(\pi)=\mathrm{E}[g_i(X_i(T))]`$ under the profile $`\pi`$ and $`V_i^\pi`$ its value, with the rivals frozen.
For any other policy $`\pi_i'`$ of player $`i`$ (profile $`\pi'`$),

```math
J_i(\pi')-J_i(\pi)=\mathrm{E}\int_0^T\Big[H_i\big(t,X^{\pi'}_t,\pi_i';V_i^\pi\big)-H_i\big(t,X^{\pi'}_t,\pi_i;V_i^\pi\big)\Big]\,dt,
```

where $`H_i(t,x,a;V)`$ is the Hamiltonian of step 2 at the state $`(t,x),`$ computed from $`V\text{.}`$ So lowering $`H_i`$ at
every state lowers the cost, and the target does that. To first order this is the policy gradient:
$`\delta J_i/\delta\pi_i(t,x)=\partial_aH_i(t,x,\pi_i(t,x);V_i^\pi)`$ in the $`L^2`$ product weighted by the state
density. The actor takes a damped policy-improvement step instead of a small gradient step, because the scale of
$`\partial_aH_i`$ varies strongly across states.

The search stops when the policy on the monitor states stops moving (last 5 inner rounds against the 5 before,
relative to the round-to-round noise; 20–100 inner rounds in the first outer round, 10–60 later). The new best
response is then accepted unless it costs more than the previous one by more than $`\max(3\,\mathrm{SE},\,0.1\%)`$ on
4,096 paired games, or a cost explodes.

### 1.3 Actor

Each player's actor is a network $`f_i(t,x)`$ whose output is the log of the effort:

```math
a_i(t,x)=\exp\big(\min(f_i(t,x),\log 50)\big)\text{.}
```

So the effort is positive without a projection, and since $`\partial a/\partial f=a>0,`$ a player whose effort has
fallen still gets a gradient. The cap at 50 is a numerical safeguard against $`e^f`$ blowing up early in training; it
does not bind near equilibrium (the Nash efforts of §0 are below 1). Under CRRA the network outputs the log of the
spending rate $`u_i=c_ia_i/X_i`$ (§0) instead, with the same cap. The effort error below stays in effort; in $`\ell`$
the efforts inside the logarithms become spending rates.

**Random start.** The initial $`f_i`$ is a network at its random initialization. For seed 0 the ten players' mean
initial efforts range from 0.32 to 3.54 (total 11.8; the Nash totals are 3.32 for CARA and 3.67 for linear).

**Loss.** The actor is fitted to the targets $`y`$ (the $`q`$ of §1.2, step 3) on the states of fresh games:

```math
L(f)=\frac{(a(f)-y)^2}{\sigma^2}+0.03\,\ell(f),
```

where $`\sigma`$ is the RMS (root mean square, §1.6) of the targets (at least 0.05) and, with the target clipped to
$`[10^{-4},50]`$ inside the logarithm,

```math
\ell(f)=(f-\log y)^2\ \text{ if } y>10^{-3},\qquad \ell(f)=\big[f-\log10^{-3}\big]_+^2\ \text{ if } y\le10^{-3}\text{.}
```

- The first term is the effort error, the quantity the game sees; dividing by $`\sigma^2`$ puts it on the same scale for
  every player and round. Its gradient in $`f`$ is $`2(a-y)\,a/\sigma^2,`$ which vanishes as $`a\to0,`$ so on its own it
  starves a player whose effort has fallen.
- The second term is the error on the log scale, a relative error: $`(\log a-\log y)^2\approx((a-y)/y)^2\text{.}`$ Its
  gradient $`2(f-\log y)`$ does not shrink with $`a,`$ so it pulls such a player back; its small weight keeps it
  secondary elsewhere.
- A target at zero (step 3 cuts at zero) has no logarithm. For $`y\le10^{-3}`$ the one-sided term therefore only asks
  for $`a\le10^{-3},`$ the activity threshold of §1.6.

### 1.4 Critic

The critic's residual $`R=(T-t)N`$ has label $`Y-g\text{:}`$ the realized terminal cost minus the terminal cost at the current
state. The best response uses the critic's derivatives, so the loss is $`\mathrm{MSE}+\beta S,`$ $`\beta=0.1,`$ with

```math
S=\mathrm{E}\big[\,|\nabla R|^2+2\,(Y-g)\,(\Delta R+\nabla R\cdot s)\,\big],\qquad s=\nabla_x\log p_t(x)\text{.}
```

Integration by parts (exact score, vanishing boundary terms) gives $`S=\mathrm{E}|\nabla R-\nabla h|^2-\mathrm{E}|\nabla h|^2`$
with $`h=\mathrm{E}[Y-g\mid t,x]\text{:}`$ over an unrestricted function class the minimizer is the same as for the MSE, and the
term adds gradient information.

The score is learned per player by implicit score matching, refitted at the start of each search on 8,192 games,
validated on 2,048 independent games (best network kept) and frozen during the search.

### 1.5 Outer iteration

In round $`k+1`$ every player computes a best response to the same frozen profile $`\pi^k,`$ in parallel, and then

```math
\pi_i^{k+1}=(1-\eta)\,\pi_i^k+\eta\,\mathrm{BR}_i^{k+1},\qquad \eta=0.5\text{.}
```

The mixture is stored exactly as an ensemble of past best responses (members below weight $`10^{-4}`$ dropped, at most
14). For every $`\eta`$ the fixed points are the Nash equilibria.

Linearization at the Nash point (fixed active set):
- The best-response Jacobian has $`J_{ij}=d_i`$ for $`j\ne i`$ and $`J_{ii}=0,`$ with $`d_i=\frac{2\phi_i-1}{2(1-\phi_i)}`$ and $`\phi_i`$
  the equilibrium share. With ten players its spectral radius is 1.96 (CARA) and 2.46 (linear), with a negative leading
  eigenvalue, so the undamped iteration oscillates.
- The damped eigenvalues are $`1-\eta+\eta\mu\text{:}`$ locally stable iff $`\eta<2/(1-\mu_{\min})`$ (CARA 0.676, linear
  0.578), fastest at $`\eta^{\ast}=0.574`$ (CARA) and 0.503 (linear). At $`\eta=0.5`$ the local rate is 0.735 and 0.741.
- Near the Nash point, best-response errors are amplified by $`\eta/(1-\rho_\eta)=1/(1-\mu_{\max})\approx1.9`$ for
  $`\eta\le\eta^{\ast}\text{.}`$

### 1.6 Evaluation

RMS is the root mean square over a set of states (and players, where pooled):
$`\mathrm{RMS}(v)=\sqrt{\tfrac{1}{n}\sum_{j=1}^{n}v_j^2}\text{.}`$ The relative RMSE of efforts $`a`$ against a
reference $`a^{\mathrm{ref}}`$ is $`\mathrm{RMS}(a-a^{\mathrm{ref}})/\mathrm{RMS}(a^{\mathrm{ref}})\text{.}`$

- **Monitor states** (stopping rule and per-round summaries): 512 games under a fixed constant profile (effort 0.32
  per player with ten players, 0.8 with four; under CRRA the constant spending rate with that effort at the median
  initial wealth), 32 times each.
- **Held-out error**: relative RMSE of the efforts against the analytic Nash, pooled over players, on 24,000 games
  simulated under the Nash profile with 128 time steps. **Active set**: share of these states where exactly the Nash
  miners have effort above $`10^{-3}\text{.}`$
- **FD reference** (four-player CRRA): the HJB system solved by finite differences in log wealth, 61 points per miner
  and 128 time steps; its own error is extrapolated from the 31- and 41-point solutions. The error is the relative RMSE
  of the efforts on 64,000 query states (4,000 games under the FD equilibrium, at 16 times), pooled over the miners
  whose FD effort RMS is above 0.01.
- **Gain** (each round): $`J_i(\pi^k)-J_i(\mathrm{BR}_i^{k+1},\pi_{-i}^k)`$ on 4,096 paired games, what player $`i`$
  saves by switching to its new best response, the rivals fixed. It is significant if the search was accepted and the
  gain exceeds $`\max(3\,\mathrm{SE},\,0.1\%\,|J_i|)\text{.}`$
- **Final probes**: a fresh best-response search $`\pi_i'`$ against the final profile $`\pi;`$ its gain
  $`\Delta_i=J_i(\pi)-J_i(\pi_i',\pi_{-i})`$ on 24,000 paired games, with a 95% interval. At a Nash equilibrium
  $`\Delta_i\le0;`$ a significant $`\Delta_i>0`$ shows that the profile is exploitable.

**Best-response change.** In round $`k+1`$ the new best response of player $`i`$ is compared with the player's current
strategy, as efforts on the monitor states:

```math
\varepsilon_i^{k+1}=\frac{\mathrm{RMS}\big(\mathrm{BR}_i^{k+1}-\pi_i^k\big)}{\max\big(\mathrm{RMS}(\mathrm{BR}_i^{k+1}),\,0.05\big)}\text{.}
```

It is zero at a Nash equilibrium, where every strategy is a best response to the others. The same ratio for the
strategy itself, with $`\pi_i^{k+1}`$ in place of $`\mathrm{BR}_i^{k+1},`$ is about $`\eta`$ times as large, since
$`\pi_i^{k+1}-\pi_i^k=\eta\,(\mathrm{BR}_i^{k+1}-\pi_i^k)`$ (§1.5).

## 2. Results

Seed 0 (unless marked) and the settings of §1, 60 rounds.

### 2.1 Ten players, CARA and linear

| | CARA | linear |
|---|---|---|
| held-out error | **0.341%** | **0.423%** |
| monitor states: round 1 / first round below 5% / below 1% / rounds 51–60 mean (range) | 139% / 10 / 14 / 0.34% (0.24–0.45%) | 132% / 27 / 33 / 0.38% (0.31–0.46%) |
| active set | 99.995% | 99.983% |
| final probes, active miners: largest gain (none significant) | $`6.7\times10^{-5}`$ | $`2.5\times10^{-4}`$ |
| acceptance-test rejections | 0 | 0 |
| training / final evaluation | 8.7 h / 0.5 h | 11.3 h / 0.5 h |

![Error per round](figures/fig2_error_per_round.png)

- Error: relative RMSE of the efforts, pooled over players (§1.6). By player: CARA P1–P6 0.13, 0.17, 0.18, 0.26,
  1.46, 1.28%; linear P1–P7 0.45, 0.17, 0.34, 0.48, 0.54, 1.19, 1.75%.
- The inactive miners (CARA P7–P10, linear P8–P10) have mean effort below $`2\times10^{-6};`$ their probe gains,
  significant for some, are below $`10^{-6}\text{.}`$ Costs are of order 1.
- Both runs follow the exact iteration down to about 1% (rounds 14 and 33) and then level off (rounds 51–60: 0.34%
  and 0.38% on average), while the exact iteration keeps falling (below 0.1% by rounds 19 and 41): the remaining error
  is learning error of the best responses.

### 2.2 Four players, CRRA

Game C, miners 1–3 pooled (§1.6), each run against the FD equilibrium of its own game.

#### Without the penalty

| | final error vs FD | rounds 51–60 mean (range) |
|---|---|---|
| Sobolev critic, seed 0 / seed 1 | 6.22% / 5.84% | 5.53% (4.84–6.22%) / 6.19% (5.77–6.78%) |
| value only | 1.75% | 2.21% (1.75–2.71%) |

The FD's own error is about 1.3%. The Sobolev critic fails because of low wealth:

- With $`\gamma_i<1`$ the utility of zero wealth is finite, $`U_i(0)=-1/(1-\gamma_i),`$ so low wealth is reached in
  equilibrium: in 3.58% of the FD equilibrium's games some miner ends below 0.2, and miner 1 still mines at wealth
  0.05 (effort 0.36).
- Near zero the marginal utility $`U_i'(x)=x^{-\gamma_i}`$ blows up and the score of the wealth distribution behaves
  like $`1/x,`$ so the low-wealth samples dominate the noise of the Sobolev term: at a coarse FD equilibrium the largest
  1% of the samples carry 82–91% of its second moment.

#### The penalty

The penalized utility of §0,

```math
\tilde U_i(x)=U_i(x)-M\Big(\frac{(L-x)_+}{L}\Big)^4,\qquad U_i(x)=\frac{x^{1-\gamma_i}-1}{1-\gamma_i},\qquad M=10,\quad L=0.2,
```

changes only the terminal condition $`g_i=-\tilde U_i\text{:}`$ the dynamics, the Hamiltonian and the targets of §1.2 are
unchanged. Its properties:

```math
\tilde U_i(x)=U_i(x)\ \text{ for } x\ge L,\qquad \tilde U_i(0)=-\frac{1}{1-\gamma_i}-M\in[-15,-11.25],
```

```math
\tilde U_i'(x)=x^{-\gamma_i}+\frac{4M}{L^4}\,(L-x)_+^3>0,\qquad \tilde U_i''(x)=-\gamma_i\,x^{-\gamma_i-1}-\frac{12M}{L^4}\,(L-x)_+^2<0\text{.}
```

So $`\tilde U_i`$ stays increasing and concave, and its slope at zero gains $`4M/L=200\text{.}`$ Since $`(L-x)^4`$ has a zero of
order four at $`L,`$ $`\tilde U_i`$ has three continuous derivatives there: the value stays smooth and the gradient that the
critic learns has no jump. $`L=0.2`$ is close to the 0.1% quantile of initial wealth (0.208). $`M`$ and $`L`$ were fixed
before any run, and the FD reference solves the same penalized game.

#### How much the penalty changes the game

FD equilibrium with the penalty against FD equilibrium without it, on the same 64,000 query states:

- The efforts of miners 1–3 differ by 4.87%. 84% of the squared difference comes from miner 1 at wealth below 0.5
  (54% from $`[0.2,0.5),`$ 30% from $`[0.05,0.2)`$). At wealth 0.5 and above, 87% of the states, the efforts differ by
  0.76%, 3.82% and 1.78% for miners 1–3.
- With the penalty the equilibrium stops mining below wealth about 0.18.
- Some miner ends below $`L`$ in 2.25% of the games (3.58% without the penalty); miner 1 ends below 0.1 in none (0.5%
  without).
- Each miner's own wealth is in the penalty zone $`[0.05,0.2)`$ in at most 0.4% of the evaluation states.

#### With the penalty

The FD's own error is about 1.9%.

| | Sobolev critic | value only ($`\beta=0`$) |
|---|---|---|
| error vs FD | **2.39%** | 4.70% |
| per round: first round below 5% / below 3% / rounds 51–60 mean (range) | 10 / 20 / 2.53% (2.29–2.92%) | 10 / – / 4.32% (4.14–4.70%) |
| final probes, miners 1–3 | none significant | none significant |
| acceptance-test rejections | 2 of 240 | 2 of 240 |
| training | 3.6 h | 2.2 h |

![CRRA error per round](figures/fig3_crra_error_per_round.png)

- The ranking is reversed: without the penalty value only is better; with it the Sobolev critic is about twice as
  accurate.
- The Sobolev critic gains at wealth 0.5 and above, where the two games are close: miner 2 from 7.20% to 2.82%, miner
  3 from 10.54% to 1.85%. The penalty does not just remove hard states.
- Value only is off mostly for miner 1 at wealth 0.2–0.5, just above $`L\text{:}`$ 13.5% there, against 4.0% for the Sobolev
  critic.
- By player (Sobolev critic): P1–P3 2.32, 3.11, 2.17%. Miner 4 barely mines in both the profile and the FD
  equilibrium (absolute error RMS 0.0001).
- Some miner ends below $`L`$ in 2.35% of 4,000 games under the Sobolev profile and 3.20% under value only.

![Effort against own wealth](figures/fig4_crra_effort_slices.png)

Effort of miners 1–3 against their own wealth, the other miners at the median initial wealth, at $`t=0`$ (top) and
$`t=0.875`$ (bottom). With the penalty the FD equilibrium stops mining below wealth about 0.18; without it, miner 1
still mines at wealth 0.05. The Sobolev profile follows the FD equilibrium above $`L;`$ value only mines too much for
miner 1 at $`t=0`$ near wealth 0.25.

### 2.3 Six equilibrium structures

Four-player CRRA with the penalty, Sobolev critic. Error of the final profile against each game's FD equilibrium,
pooled over the FD-active miners (FD effort RMS above 0.01).

| Game | Risk aversions | Costs | FD-active miners | Error vs FD | FD's own error | Rounds 51–60 mean (range) |
|---|---|---|---|---:|---:|---|
| A | 0.5 each | 0.25 each | 1–4 | 1.97% | 0.6% | 1.92% (1.77–2.11%) |
| B | 0.2, 0.4, 0.6, 0.8 | 0.2 each | 1–4 | 3.04% | 1.3% | 3.02% (2.74–3.37%) |
| C | 0.2, 0.4, 0.6, 0.8 | 0.2, 0.3, 0.25, 0.65 | 1–3 | 2.39% | 1.9% | 2.53% (2.29–2.92%) |
| D | 0.2, 0.4, 0.6, 0.8 | 0.2, 0.25, 1.2, 1.2 | 1–2 | 3.52% | 2.0% | 3.24% (2.94–3.52%) |
| E | 0.2, 0.4, 0.6, 0.8 | 0.2, 0.3, 0.25, 0.35 | 1–4 (4 marginal) | 2.60% | 1.9% | 2.56% (2.29–2.92%) |
| F | 0.5 each | 0.2, 0.24, 0.28, 0.32 | 1–4 | 2.38% | 0.9% | 2.35% (2.18–2.74%) |

- D: miners 3 and 4 barely mine in both the profile and the FD equilibrium (absolute error RMS 0.0003).
- E: miner 4 alone is at 17.9%; for this miner the 41- and 61-point FD solutions themselves differ by 12%.
- Final probes: the only significant gain for a miner that mines is miner 2 in A, $`5\times10^{-4}\text{.}`$

### 2.4 Ten players, CRRA

No FD reference: the checks are the gains and best-response changes per round, the acceptance tests (§1.2)
and the final probes (§1.6).

| | with the penalty | without the penalty |
|---|---|---|
| significant gains, rounds 51–60 | none | none |
| largest best-response change $`\max_i\varepsilon_i,`$ rounds 51–60 | 27% | 107% |
| largest change of the strategy itself (§1.6), rounds 51–60 | 13.5% | 43% |
| rejected searches (fresh critics) | 9 of 600 (0) | 10 of 600 (4) |
| final probes: significant gains ($`10^{-3},`$ 64 / 128 steps) | P2 2.4 / 2.6, P6 1.9 / 2.1 | P5 2.9 / 2.9, P8 2.5 / 2.2 |
| training | 14.3 h | 14.0 h |

With the penalty the other eight miners' probe intervals (95%) contain zero.

![Ten-player CRRA: change per round and final probes](figures/fig5_crra10_rounds_probes.png)

Left: the largest best-response change $`\max_i\varepsilon_i^k`$ in each round (§1.6). Right: each miner's final probe,
the gain $`\Delta_i`$ of a fresh best-response search against the final profile (§1.6), with its 95% confidence
interval (filled where the interval excludes zero).
