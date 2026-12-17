# Finite-player mining games: damped fictitious play with neural best responses

Approximate Nash equilibria of the $`N`$-player continuous-time mining game of Li, Reppen and Sircar, with CARA,
risk-neutral (linear) and CRRA utilities. The main setting is the numerical example of their paper: initial wealth
$`N(90,5^2)`$ and a 90-day horizon. CARA is checked against the analytic Nash, four-player CRRA against a
finite-difference (FD) solution of the HJB system.

**Method** ([§1](#1-method))

1. [Damped simultaneous fictitious play](#16-outer-iteration), $`\eta=0.5`$ (0.3 for ten players in the paper's
   setting), 60 rounds: all players best-respond to the same profile and move together. Its fixed points are the Nash
   equilibria.
2. [Best responses by a model-based actor–critic](#12-best-response-of-player-i): the critic evaluates the current
   strategy by Monte Carlo regression on realized costs, and the actor moves halfway to the pointwise minimizer of the
   Hamiltonian.
3. [Exponential actor](#13-actor): the network $`f`$ gives the effort $`a=e^f,`$ positive and smooth, with a nonzero
   gradient at every effort level; it starts at its random initialization.
4. [Scaled Sobolev critic](#14-critic): the known terminal cost plus a network correction multiplied by the marginal
   value of wealth, so that the network's error is measured in wealth under every utility. Since the best response uses
   the critic's slope in wealth, the critic is fitted on gradients as well as values; an integration-by-parts identity
   with the score of the simulated wealth distribution makes this possible without gradient labels.
5. [Wealth inputs on the scale of the game](#15-wealth-inputs): every network reads $`(x-90)/40,`$ scaled to the range
   that wealth covers over the 90 days rather than to the initial spread 5.

**Results** ([§2](#2-results))

- Four players, the paper's setting, no low-wealth penalty: 0.26% (identical miners) and 0.35% (heterogeneous miners)
  against the analytic Nash under CARA; 0.37% and 0.32% against the FD solution under CRRA. The FD solution has its own
  error: with 41 instead of 61 grid points per miner it changes by 0.11% (game A) and 0.38% (game B).
- With the inputs scaled by the initial spread 5 instead of 40, the errors are 1.13% and 2.39% under CARA and 0.56%
  and 0.64% under CRRA ([§2.2](#22-the-wealth-input-scale)).
- Ten players, the paper's setting, CARA: 0.40% against the analytic Nash with $`\eta=0.3,`$ with the right active set
  in every state ([§2.3](#23-ten-players-the-papers-setting)). With $`\eta=0.5`$ the iteration alternates between two
  profiles and ends at 2.40%.

**Contents.** [§0 Game](#0-the-game) · [§1 Method](#1-method) · [§2 Results](#2-results) ·
[Results index](results/README.md)

---

## 0. The game

- $`N`$ miners with wealth $`X_i(t),`$ $`t\in[0,T].`$ Miner $`i`$ chooses an effort $`a_i(t,X)\ge0,`$ the computing power
  (hash rate) it mines with, as a feedback on time and the whole wealth vector. This rule is its strategy $`\pi_i;`$ the
  strategies of all miners form the profile $`\pi\text{.}`$
- Blocks arrive at rate $`\lambda;`$ each goes to miner $`i`$ with probability $`a_i/\sum_j a_j,`$ so miner $`i`$ wins blocks at
  rate $`\lambda a_i/\sum_j a_j\text{.}`$
- Wealth pays for the computing at $`c_i`$ per unit of effort and time and rises by $`r`$ with each block won:
  $`dX_i=-c_i\,a_i\,dt+r\,dN_i,`$ where $`N_i`$ counts the blocks miner $`i`$ has won.
- Each miner minimizes $`\mathrm{E}[g_i(X_i(T))]\text{.}`$ Initial wealth is $`N(90,5^2),`$ independent across miners.

| Utility | Terminal cost $`g_i(x)`$ | Reference solution |
|---|---|---|
| CARA | $`e^{-\gamma_i x}/\gamma_i`$ | analytic Nash |
| linear | $`-x`$ | analytic Nash |
| CRRA | $`-(x^{1-\gamma_i}-1)/(1-\gamma_i),`$ $`\gamma_i\in(0,1)`$ | FD solution (four players) |

Under CRRA wealth must stay positive, so between blocks the simulator holds the spending rate $`u_i=c_ia_i/X_i`$ (the
share of wealth spent per unit of time) fixed over each time step and sets
$`X_i\leftarrow X_ie^{-u_i\Delta t}\text{.}`$ To first order this is the Euler step
$`X_i\leftarrow X_i-c_ia_i\Delta t,`$ but wealth never reaches zero.

### The paper's setting

The numerical example of [Li, Reppen and Sircar (2024)](https://doi.org/10.1287/mnsc.2023.4798).

**Same as the paper** (the parameters of its Figure 1):

- initial wealth $`N(90,5^2)`$
- reward $`r=3`$ per block
- horizon $`T=90`$ days
- cost $`c=2\times10^{-5}`$ per unit of hash rate and time
- blocks per miner: 0.1427 a day on average (in the paper, one block every $`K^{-1}=0.007`$ days among $`M+1=1001`$ miners)
- power (CRRA) utility with $`\gamma=0.8`$ (game A)

**Different:**

- 4 miners (10 in §2.3) instead of the paper's mean field of 1001
- a CARA version of each game, with absolute risk aversion $`\gamma_i/90`$ (the CRRA miner's at wealth 90), which has an
  analytic Nash

The paper's time unit is a day: its block interval $`K^{-1}=0.007`$ is about 10 minutes. In the code, time is measured
in units of 90 days and effort in units of $`10^4,`$ so $`T=1,`$
$`c=2\times10^{-5}\cdot10^4\cdot90=18`$ and the four miners together find $`\lambda=4\cdot90\cdot0.1427=51.4`$ blocks per unit
of time.

Game A uses the paper's miners; game B changes only the costs and risk aversions.

| Game | Costs $`c_i`$ | Risk aversions $`\gamma_i`$ (CRRA) | Nash efforts (CARA) |
|---|---|---|---|
| A, the paper's miners | 18 each | 0.8 each | 1.584 each |
| B, heterogeneous | 18, 27, 22.5, 58.5 | 0.2, 0.4, 0.6, 0.8 | 2.125, 0.908, 1.502, 0 |

In game B miner 4 does not mine, in the analytic Nash and in the FD equilibrium.

Under CARA and linear utility the Nash equilibrium is constant in time and wealth. It is the equilibrium of a static
contest in which miner $`i`$ maximizes its share of the blocks minus $`\theta_i`$ times its effort,
$`a_i/\sum_ja_j-\theta_ia_i,`$ with

```math
\theta_i=\frac{c_i}{\lambda v_i},\qquad v_i=r\ \ \text{(linear)},\qquad v_i=\frac{1-e^{-\gamma_ir}}{\gamma_i}\ \ \text{(CARA)}\text{.}
```

$`\theta_i`$ is the cost of one unit of effort as a share of the value of all blocks: $`c_i`$ per unit of time against
$`\lambda v_i,`$ where $`v_i`$ is what one block is worth to miner $`i\text{:}`$ the reward $`r`$ when risk neutral
and less under CARA. The equilibrium is

```math
a_i^*=A\,(1-\theta_iA)_+,\qquad A=\sum_ja_j^*=\frac{m-1}{\sum_{j\ \text{active}}\theta_j},
```

where the $`m`$ active miners are those with $`\theta_iA<1\text{.}`$

### Other games

Block rate $`\lambda=2,`$ reward $`r=0.5,`$ $`T=1,`$ initial wealth $`N(90,5^2)\text{:}`$ ten players with costs 0.2 to 0.3, evenly spaced
(CARA with risk aversions 0.25 to 0.75, evenly spaced: 6 active miners; linear: 7 active miners), and a four-player CRRA
game C with costs 0.2, 0.3, 0.25, 0.65 and risk aversions 0.2, 0.4, 0.6, 0.8. Here wealth barely moves over the game.

## 1. Method

### 1.1 Overview

![Algorithm flowchart](figures/fig1_algorithm_flowchart.png)

### 1.2 Best response of player $`i`$

Against frozen rivals, repeat steps 1–4:

**1. Critic.** $`V_i(t,x)=g_i(x_i)+w_i(x_i)\,(T-t)\,N_i(t,x),`$ fitted on the realized terminal costs of fresh games with
the loss of §1.4.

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
policy-gradient step (policy is the reinforcement-learning word for strategy):

```math
q=\max\big(0,\,a-\alpha\,\kappa(a)\,\partial_aH_i(a)\big),\qquad \kappa(a)=\frac{(a+B)^2}{p\,(a+\hat a+2B)}>0\text{.}
```

Rows with $`Q\le0,`$ $`p\le0`$ or no active rival are handled separately.

**4. Actor.** Fit the actor to the targets (§1.3).

Let $`J_i(\pi)=\mathrm{E}[g_i(X_i(T))]`$ under the profile $`\pi`$ and $`V_i^\pi`$ its value, with the rivals frozen.
For any other strategy $`\pi_i'`$ of player $`i`$ (profile $`\pi'`$),

```math
J_i(\pi')-J_i(\pi)=\mathrm{E}\int_0^T\Big[H_i\big(t,X^{\pi'}_t,\pi_i';V_i^\pi\big)-H_i\big(t,X^{\pi'}_t,\pi_i;V_i^\pi\big)\Big]\,dt,
```

where $`H_i(t,x,a;V)`$ is the Hamiltonian of step 2 at the state $`(t,x),`$ computed from $`V\text{.}`$ So lowering $`H_i`$ at
every state lowers the cost, and the target does that. To first order this is the policy gradient:
$`\delta J_i/\delta\pi_i(t,x)=\partial_aH_i(t,x,\pi_i(t,x);V_i^\pi)`$ in the $`L^2`$ product weighted by the state
density. The actor takes a damped policy-improvement step instead of a small gradient step, because the scale of
$`\partial_aH_i`$ varies strongly across states.

The search stops when the actor's efforts on the monitor states stop moving (last 5 inner rounds against the 5 before,
relative to the round-to-round noise; 20–100 inner rounds in the first outer round, 10–60 later). The new best
response is then accepted unless it costs more than the previous one by more than $`\max(3\,\mathrm{SE},\,0.1\%)`$ on
4,096 paired games, or a cost explodes.

### 1.3 Actor

Each best response is a strategy represented by a network, the actor $`f_i(t,x),`$ whose output is the log of the effort:

```math
a_i(t,x)=\exp\big(\min(f_i(t,x),\log 50)\big)\text{.}
```

So the effort is positive without a projection, and since $`\partial a/\partial f=a>0,`$ a player whose effort has
fallen still gets a gradient. The cap at 50 is a numerical safeguard against $`e^f`$ blowing up early in training; it
does not bind near equilibrium (the Nash efforts of §0 are below 3). Under CRRA the network outputs the log of the
spending rate $`u_i=c_ia_i/X_i`$ (§0) instead, with the same cap. The effort error below stays in effort; in $`\ell`$
the efforts inside the logarithms become spending rates.

**Random start.** The initial $`f_i`$ is a network at its random initialization. In game B (CARA, seed 0) the four
miners' mean initial efforts are 0.96, 0.81, 0.71 and 1.39.

**Loss.** The actor is fitted to the targets $`y`$ (the $`q`$ of §1.2, step 3) on the states of fresh games:

```math
L(f)=\frac{(a(f)-y)^2}{\sigma^2}+0.03\,\ell(f),
```

where $`\sigma`$ is the RMS (root mean square, §1.7) of the targets (at least 0.05) and, with the target clipped to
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
  for $`a\le10^{-3},`$ the activity threshold of §1.7.

### 1.4 Critic

The critic is the terminal cost plus a correction scaled by the marginal value of terminal wealth:

```math
V_i(t,x)=g_i(x_i)+w_i(x_i)\,(T-t)\,N_i(t,x),\qquad w_i(x)=\frac{g_i'(x)}{g_i'(\bar x)}=\begin{cases}1&\text{linear,}\\e^{-\gamma_i(x-\bar x)}&\text{CARA,}\\(x/\bar x)^{-\gamma_i}&\text{CRRA,}\end{cases}
```

with $`\bar x=90,`$ the median initial wealth. Every regression is on $`(V_i-Y)/w_i,`$ with $`Y`$ the realized terminal
cost, so the error is measured in units of terminal wealth. A positive weight that depends only on the state does not
change the minimizer $`\mathrm{E}[Y\mid t,x];`$ it changes which states the network fits first.

**Why the scaling.** Under CARA $`g_i(x+\xi)=g_i(x)\,e^{-\gamma_i\xi},`$ so with $`\xi_i=X_i(T)-x_i`$ the residual of
the regression at a state with own wealth $`x_i`$ carries the factor $`g_i(x_i)\text{:}`$

```math
V_i-Y=g_i(x_i)\,\big(\mathrm{E}[e^{-\gamma_i\xi_i}\mid t,x]-e^{-\gamma_i\xi_i}\big)\text{.}
```

Dividing by $`w_i(x_i)=e^{-\gamma_i(x_i-\bar x)}`$ removes it exactly:

```math
\frac{V_i-Y}{w_i(x_i)}=\frac{e^{-\gamma_i\bar x}}{\gamma_i}\,\big(\mathrm{E}[e^{-\gamma_i\xi_i}\mid t,x]-e^{-\gamma_i\xi_i}\big)\text{.}
```

- Unscaled ($`w_i=1`$), the fit goes to the low-wealth states. The noise of the regression and any relative error of the
  critic carry the factor $`g_i(x_i),`$ so the loss $`\mathrm{E}[(V_i-Y)^2]`$ weights each state by
  $`g_i(x_i)^2\propto e^{-2\gamma_i x_i}\text{:}`$ two states 10 apart in wealth differ in weight by $`e^{20\gamma_i},`$ which
  is $`e^{15}`$ at $`\gamma_i=0.75\text{.}`$ The gradient comes almost only from the low-wealth states, and the others are
  barely fitted.
- The best response needs the critic accurate relative to the marginal value at every state, since it depends on value
  differences relative to it ($`Q/p`$ in §1.2). With risk aversions 0.25 to 0.75 at wealth 90 (§2.4), the unscaled
  ten-player CARA run does not converge: 22.2% against 0.30% scaled.
- Scaled, the wealth level enters only through the law of $`\xi_i,`$ which does not depend on wealth when no strategy
  does, so the errors of all states are on the same scale. Beyond CARA, to first order a change $`\xi`$ in terminal
  wealth changes the cost by $`g_i'(x_i)\xi,`$ so $`(V_i-g_i)/w_i`$ is a constant times the expected change in wealth.
- Under CRRA the marginal value explodes near zero wealth: in the earlier version (§2.5) the unpenalized game C falls
  from 6.22% to 1.61%.

The residual $`R=(T-t)N_i`$ has label $`\tilde Y=(Y-g_i)/w_i\text{.}`$ The best response uses the critic's derivatives, so the
loss is $`\mathrm{MSE}+\beta S,`$ $`\beta=0.1,`$ with

```math
S=\mathrm{E}\big[\,|\nabla R|^2+2\,\tilde Y\,(\Delta R+\nabla R\cdot\psi)\,\big],\qquad \psi=\nabla_x\log p_t(x)\text{.}
```

Integration by parts (exact score, vanishing boundary terms) gives $`S=\mathrm{E}|\nabla R-\nabla h|^2-\mathrm{E}|\nabla h|^2`$
with $`h=\mathrm{E}[\tilde Y\mid t,x]\text{:}`$ over an unrestricted function class the minimizer is the same as for the MSE, and
the term adds gradient information.

The score $`\psi`$ is learned per player by implicit score matching, refitted at the start of each search on 8,192
games, validated on 2,048 independent games (best network kept) and frozen during the search.

### 1.5 Wealth inputs

Every network (actors, critics, scores) reads each wealth standardized,

```math
z=\frac{x-\bar x}{s},\qquad \bar x=90,\qquad s=40,
```

and under CRRA also $`(\log x-\log\bar x)\,\bar x/s\text{.}`$ The first layer is affine, so $`s`$ only sets the units of
the inputs: the networks can represent the same functions, and derivatives, block jumps and scores are taken in
physical wealth. What $`s`$ changes is training. The initialization and the Adam steps are the same in every unit, so
with a small $`s`$ the networks start out steep in wealth and fit the randomness of block arrivals as wiggles in wealth.

$`s`$ is fixed before training, one value for every network and miner and for every game of a setting. The initial law
gives the center $`\bar x=90`$ but not $`s\text{:}`$ its spread, 5, is much narrower than the range that wealth covers
during the game. The following rule needs no reference solution and gives the scale used here.

1. Run a few rounds with a wide provisional scale, simulate games under the resulting profile and measure $`D,`$ the
   largest distance from $`\bar x`$ of the 5–95% band of any miner's wealth at any time. After 5 rounds, with each
   miner at its mean effort, 4,000 games give $`D=31`$ in game A and 57 in game B (32 and 61 under the analytic CARA
   Nash). The provisional scale must be wide: with a narrow one the random initial strategies are extreme (miner 4 of
   game B starts at effort 6.6).
2. Take $`s\approx D/1.5,`$ so that the inputs stay within about $`\pm1.5,`$ with the largest $`D`$ of the setting:
   $`s=40\text{.}`$ Game A alone would give about 20. With $`s=5`$ the inputs of game B reach 12.
3. Check the choice where a reference exists. Comparing 5, 25 and 40 for every network against the analytic Nash
   (CARA) and the FD solution (CRRA), 40 is best in both games, 25 next and 5 far behind (§2.2). Without a reference,
   the best-response change of §1.7, averaged over rounds 41–60, points the same way: 1.90% (game A) and 12.25% (game
   B) with $`s=5,`$ 0.45% and 0.44% with $`s=40`$ (CARA).

Another game of this family can follow the same steps. Its CARA version always has the analytic Nash of §0 and a
similar range of wealth (game B: $`D=61`$ under both utilities), so step 3 is always available. In the other games of
§0 wealth barely moves ($`D\approx9`$), so $`s\approx6,`$ and they use $`s=5\text{.}`$

With $`s=5`$ in the paper's setting the critic is off where the best response reads it. Fitted alone, with every player
at the CARA Nash profile of game B, its best-response targets in the first 9 days are off by 3.8% and its slope in own
wealth by 3.9%; with $`s=40`$ by 0.56% and 0.41%.

### 1.6 Outer iteration

In round $`k+1`$ every player computes a best response to the same frozen profile $`\pi^k,`$ in parallel, and then

```math
\pi_i^{k+1}=(1-\eta)\,\pi_i^k+\eta\,\mathrm{BR}_i^{k+1},\qquad \eta=0.5\text{,}
```

and $`\eta=0.3`$ for ten players in the paper's setting (below). The mixture is stored exactly as an ensemble of past
best responses (members below weight $`10^{-4}`$ dropped, at most 14 with $`\eta=0.5`$ and 24 with $`\eta=0.3`$). For
every $`\eta`$ the fixed points are the Nash equilibria.

Linearization at the Nash point (fixed active set):
- The best-response Jacobian has $`J_{ij}=d_i`$ for $`j\ne i`$ and $`J_{ii}=0,`$ with $`d_i=\frac{2\phi_i-1}{2(1-\phi_i)}`$ and $`\phi_i`$
  the equilibrium share. For the ten-player games of §0 its spectral radius is 1.96 (CARA) and 2.46 (linear), with a
  negative leading eigenvalue, so the undamped iteration oscillates.
- The damped eigenvalues are $`1-\eta+\eta\mu\text{:}`$ locally stable iff $`\eta<2/(1-\mu_{\min})`$ (CARA 0.676, linear
  0.578), fastest at $`\eta^{\ast}=0.574`$ (CARA) and 0.503 (linear). At $`\eta=0.5`$ the local rate is 0.735 and 0.741.
- Near the Nash point, best-response errors are amplified by $`\eta/(1-\rho_\eta)=1/(1-\mu_{\max})\approx1.9`$ for
  $`\eta\le\eta^{\ast}\text{.}`$

**Choosing $`\eta\text{.}`$** If no active miner has half of the total effort, every eigenvalue $`\mu`$ is real and lies in
$`[1-n/2,\,1/2)`$ for $`n`$ active miners, with the lower end for identical miners. The damped iteration is then
locally stable for $`\eta<4/n,`$ whatever the costs and risk aversions, so $`\eta<4/N`$ suffices for every active set
and needs no reference solution. Learned best responses add errors, and an error that flips sign every round is
amplified by $`\eta/|1+q|`$ with $`q=1-\eta+\eta\mu_{\min},`$ so $`\eta`$ should stay clearly below $`4/N\text{.}`$ With
ten players, in the worst case $`\mu_{\min}=-4,`$ $`q=-1.5`$ at $`\eta=0.5`$ (unstable) and $`q=-0.5`$ at
$`\eta=0.3,`$ which amplifies such errors by 0.6; hence $`\eta=0.3\text{.}`$ With four players $`4/N=1,`$ and
$`\eta=0.5`$ gives $`q=0`$ in the worst case.

The analytic Nash of the ten-player game in the paper's setting confirms the choice: there $`\mu_{\min}=-2.46,`$ so
the exact iteration is stable for $`\eta<0.578,`$ and an error that flips sign every round is amplified by 1.85 at
$`\eta=0.5`$ and by 0.31 at $`\eta=0.3`$ (§2.3). The ten-player games of §2.4 also converge with $`\eta=0.5\text{:}`$
their learned best responses are more accurate.

### 1.7 Evaluation

RMS is the root mean square over a set of states (and players, where pooled):
$`\mathrm{RMS}(v)=\sqrt{\tfrac{1}{n}\sum_{j=1}^{n}v_j^2}\text{.}`$ The relative RMSE of efforts $`a`$ against a
reference $`a^{\mathrm{ref}}`$ is $`\mathrm{RMS}(a-a^{\mathrm{ref}})/\mathrm{RMS}(a^{\mathrm{ref}})\text{.}`$

- **Monitor states** (stopping rule and per-round summaries): 512 games under a fixed constant profile (effort 0.8
  per player with four players, 0.32 with ten; under CRRA the constant spending rate with that effort at the median
  initial wealth), 32 times each.
- **Error against the analytic Nash** (CARA, linear): relative RMSE of the efforts, pooled over players, on 24,000
  games simulated under the Nash profile with 64 time steps (with 128 steps the errors change by at most 0.03
  percentage points). **Active set**: share of these states where exactly the Nash miners have effort above
  $`10^{-3}\text{.}`$
- **Error against FD** (four-player CRRA): the HJB system solved by finite differences in log wealth on $`[50,230]`$
  (§2.4: its own grid), 61 points per miner and 128 time steps. Its own error: the difference between the 41- and
  61-point solutions, and an extrapolation from the 31-, 41- and 61-point solutions. The error is the relative RMSE of
  the efforts on 64,000 query states (4,000 games under the FD equilibrium, at 16 times), pooled over the miners whose FD
  effort RMS is above 0.01.
- **Spread across games**: at each time, the 5–95% range of a miner's effort over 2,000 games simulated under the
  learned profile, as a share of its Nash effort. The Nash effort under CARA does not depend on wealth, so at the Nash
  point the spread is zero.
- **Final probes**: a fresh best-response search $`\pi_i'`$ against the final profile $`\pi;`$ its gain
  $`\Delta_i=J_i(\pi)-J_i(\pi_i',\pi_{-i})`$ on 24,000 paired games, with a 95% interval. At a Nash equilibrium
  $`\Delta_i\le0;`$ a significant $`\Delta_i>0`$ shows that the profile is exploitable.

**Best-response change.** In round $`k+1`$ the new best response of player $`i`$ is compared with the player's current
strategy, as efforts on the monitor states:

```math
\varepsilon_i^{k+1}=\frac{\mathrm{RMS}\big(\mathrm{BR}_i^{k+1}-\pi_i^k\big)}{\max\big(\mathrm{RMS}(\mathrm{BR}_i^{k+1}),\,0.05\big)}\text{.}
```

It is zero at a Nash equilibrium, where every strategy is a best response to the others.

## 2. Results

Seed 0 and the settings of §1, 60 rounds.

### 2.1 Four players, the paper's setting

| | CARA, game A | CARA, game B | CRRA, game A | CRRA, game B |
|---|---|---|---|---|
| reference | [analytic Nash](#the-papers-setting), effort 1.584 each | [analytic Nash](#the-papers-setting), efforts 2.125, 0.908, 1.502, 0 | [FD solution](#17-evaluation) | [FD solution](#17-evaluation) |
| error | **0.26%** | **0.35%** | **0.37%** | **0.32%** |
| FD: 41 against 61 points | – | – | 0.11% | 0.38% |
| error, mean of rounds 41–60 | 0.24% | 0.38% | 0.42% | 0.46% |
| first round with error below 1% | 7 | 8 | 4 | 11 |
| error by miner | 0.30%, 0.26%, 0.29%, 0.18% | 0.36%, 0.42%, 0.30%, N/A | 0.28%, 0.56%, 0.33%, 0.25% | 0.37%, 0.37%, 0.19%, N/A |
| active set right | 100% | 100% | – | – |
| largest best-response change, round 60 | 0.28% | 0.46% | 0.60% | 0.15% |
| training | 7.3 h | 7.5 h | 8.1 h | 7.9 h |

- Reference: the analytic Nash is the exact equilibrium of the CARA game, from the formula of §0; each miner uses the
  same effort at every time and wealth. The FD solution is the CRRA equilibrium computed by finite differences on a
  grid (§1.7).
- Error: the relative RMSE of the efforts against the reference (§1.7), pooled over the miners and, by miner, for
  miners 1–4 in order. In game B miner 4 does not mine, so it has no relative error (N/A): under CARA its effort is at
  most $`10^{-3}`$ in every evaluation state, under CRRA its effort RMS is below $`10^{-4}\text{.}`$
- Per-round rows: the profile after each round, CARA on the monitor states and CRRA on the FD query states.
- The FD solution has its own error: extrapolated from the 31-, 41- and 61-point solutions, the 61-point solution of
  game B is about 0.5% off, more than the measured error.

![Error per round](figures/fig2_error_per_round.png)

- Under CARA the runs follow fictitious play with exact best responses (dotted) and level off at about 0.3%; the
  remaining error is learning error of the best responses.
- Under CRRA the error is largest at low wealth but below 0.5% in every own-wealth quartile: from low to high wealth
  0.48%, 0.43%, 0.38%, 0.30% (game A) and 0.43%, 0.38%, 0.34%, 0.27% (game B).
- Final probes (§1.7) find no significant gain for any miner in either CARA game.

![Effort and wealth along simulated games, CRRA, game B](figures/fig4_effort_wealth_crra_gameB.png)

Effort (top) and wealth (bottom) of each miner along games simulated under the learned profile of CRRA game B: 5–95%
band and median over 2,000 games, five of the games in colour (the same in both rows), and the FD equilibrium's
median effort (dashed). Wealth moves by tens over the 90 days (miner 1 ends between 99 and 151 in 90% of the games),
and the learned median effort stays within 0.6% of the FD median at every time; miner 4's effort stays below
$`2\times10^{-7}\text{.}`$

The effort and wealth figure for the other three games:

![Effort and wealth along simulated games, CRRA, game A](figures/effort_wealth_crra_gameA.png)

![Effort and wealth along simulated games, CARA, game A](figures/effort_wealth_cara_gameA.png)

![Effort and wealth along simulated games, CARA, game B](figures/effort_wealth_cara_gameB.png)

### 2.2 The wealth input scale

Error with every network (actor, critic and score) reading wealth scaled by 5 (the initial spread), 25 or 40: final,
and in brackets the mean over rounds 41–60. The runs with only the critics widened are in the
[results index](results/README.md).

| Input scale | CARA, game A | CARA, game B | CRRA, game A | CRRA, game B |
|---|---|---|---|---|
| 5 | 1.13% (1.34%) | 2.39% (3.36%) | 0.56% (0.63%) | 0.64% (0.86%) |
| 25 | 0.30% (0.34%) | 0.51% (0.57%) | 0.41% (0.46%) | 0.40% (0.67%) |
| 40 | **0.26% (0.24%)** | **0.35% (0.38%)** | **0.37% (0.42%)** | **0.32% (0.46%)** |

- With 40 the runs also converge much faster: the error first falls below 1% at rounds 7 and 8 (CARA) and 4 and 11
  (CRRA), against 57 and never, and 29 and 42, with 5. Under CARA part of this comes from the random initial actor,
  which starts closer to the equilibrium with the wide scale.
- With 5 the networks fit the randomness of block arrivals as wiggles in wealth. Under CARA the Nash effort does not
  depend on wealth, yet in game B a miner's effort in the first 9 days varies across simulated games by 14.3% with 5
  and by 0.67% with 40. Under CRRA, whose equilibrium does depend on wealth, the wide scale still lowers the error in
  every own-wealth quartile, most at low wealth.

![Effort along simulated games, game B, input scale 5 and 40](figures/fig3_trajectories_gameB.png)

Each miner's effort along 2,000 simulated games of game B: median and 5–95% band at each time; grey: input scale 5,
blue: 40. Top: CARA, as deviation from the Nash effort, which is the same in every game. Bottom: CRRA, as deviation
from the FD equilibrium's median at that time; dotted, the FD equilibrium's own band.

### 2.3 Ten players, the paper's setting

CARA only: costs 18 to 27 and $`\gamma_i`$ from 0.2 to 0.8, both evenly spaced, with absolute risk aversion
$`\gamma_i/90`$ as in §0; the ten miners together find $`\lambda=10\cdot90\cdot0.1427=128.4`$ blocks per unit of time. In
the Nash equilibrium miners 1–7 mine (total effort 15.6, miner 7 only 0.27) and miners 8–10 do not, but they would
enter if the others' total effort fell by 2.4%, 6.3% and 9.8%.

Errors against the analytic Nash (§1.7), with the wealth inputs scaled by 40:

| | critics only, $`\eta=0.5`$ | every network, $`\eta=0.5`$ | every network, $`\eta=0.3`$ |
|---|---|---|---|
| error | 18.02% | 2.40% | **0.40%** |
| error of the profile one round earlier | 15.41% | 3.16% | 0.41% |
| error of the last best responses | 35.06% | 6.27% | 0.39% |
| active set right | 10.8% | 60.6% | **100%** |
| final probes, significant gains | all ten miners (largest 1.7) | miners 4–9 (largest 0.14) | miners 8–10 only, below $`2\times10^{-8}`$ |
| training | 98.3 h | 100.3 h | 81.8 h |

- With $`\eta=0.5`$ the iteration alternates between two profiles. With only the critics widened, the total effort
  jumps between about 14 and 18 every round (Nash 15.6), and the best responses of miners 8–10 switch between mining and
  not mining; with every network widened the swing shrinks but has not died out after 60 rounds. Fresh best responses
  still gain.
- With $`\eta=0.3`$ the error stays at 0.3–0.4% from round 32 on (monitor states), and the final profile, the profile
  one round earlier and the last best responses agree. With 128 time steps the error is 0.39%. The largest gain of a
  fresh best response is $`4.4\times10^{-3}`$ (miner 6, not significant).
- Fictitious play with exact best responses converges at both values of $`\eta\text{.}`$ The errors of the learned best
  responses change sign with the total effort from round to round, and the damped iteration amplifies an error that
  flips sign every round by 1.85 at $`\eta=0.5`$ and by 0.31 at $`\eta=0.3`$ (§1.6).
- With input scale 5 and $`\eta=0.5`$ the error is 1.66%: miners 8–10 stop mining early and the iteration does not
  alternate.
- Runs of this game are slow: with $`\eta=0.3`$ a round takes 1.4 h on average, against 7–8 min in §2.1. The simulator
  evaluates every miner's strategy, a mixture of up to 24 actors (§1.6), at each block to decide who wins it, and a game
  here has about 128 blocks instead of 2.

![Effort along simulated games, ten players, eta 0.3](figures/effort_ten_players_eta03.png)

Each miner's effort along 2,000 games simulated under the learned profile with $`\eta=0.3`$ and every network at input
scale 40: 5–95% band and median at each time, five of the games in colour (the same games in every panel), and the
analytic Nash effort (dashed). Each panel of a mining miner is centred on its Nash effort and spans at least ±2% of it.
Miners 8–10 do not mine; their panels are in units of $`10^{-7}\text{.}`$

### 2.4 Other games with initial wealth $`N(90,5^2)`$

Block rate 2 and reward 0.5 (§0), input scale 5.

| Game | Players | Error | Reference | With the critic unscaled ($`w_i=1`$) |
|---|---|---:|---|---:|
| CARA | 10 | 0.30% | analytic Nash | 22.2% |
| linear | 10 | 0.33% | analytic Nash | same ($`w_i=1`$) |
| CRRA, game C | 4 | 0.40% | FD (41 against 61 points: 0.21%) | 0.38% |

With risk aversions 0.25 to 0.75 at wealth 90, the CARA terminal cost and its slope change by orders of magnitude across
the states. Unscaled, the regression fits only the low-wealth states, and the ten-player run does not converge (18.9–25.9%
over rounds 41–60).

### 2.5 Earlier version: initial wealth $`N(1,0.5^2)`$

The previous version of this repository used initial wealth $`N(1,0.5^2)`$ (lognormal under CRRA), block rate 2,
reward 0.5, an unscaled critic and, under CRRA, a low-wealth penalty $`-M((L-x)_+/L)^4`$ added to the utility, with
$`M=10`$ and $`L=0.2,`$ because the unscaled Sobolev critic failed at low wealth. Its runs are listed in the
[results index](results/README.md).

| Game | Unscaled critic | Scaled critic | FD's own error (extrapolated) |
|---|---:|---:|---:|
| CARA, 10 players | 0.341% | 0.30% | – |
| linear, 10 players | 0.423% | same | – |
| CRRA, game C, no penalty | 6.22% (value only: 1.75%) | 1.61% | about 1.3% |
| CRRA, game C, penalty | 2.39% (value only: 4.70%) | – | about 1.9% |

With the scaled critic the penalty is not needed: on the unpenalized game C the error falls from 6.22% to 1.61%.
