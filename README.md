# Personal Research

Working papers by **@negvol**.

**[Open the Web Index &rarr;](https://qwkw.github.io/Personal-Research/)** *(rendered HTML with math & figures, plus PDFs)*

## Papers

| Paper | Date | Open |
|---|---|---|
| **Discrete States or Continuous Volatility?**<br>_Why regime detectors find persistent regimes in continuous volatility processes, and how to test identifiability_ | 2026-12-14 | [Read Web](https://qwkw.github.io/Personal-Research/papers/regime_identifiability/) · [PDF](papers/regime_identifiability/regime_identifiability.pdf) (1.7 MB) |
| **Memory or Reasoning?**<br>_Identifying temporal contamination in financial language models, and why anonymization and cutoff splits fail_ | 2026-12-14 | [Read Web](https://qwkw.github.io/Personal-Research/papers/llm_temporal_contamination/) · [PDF](papers/llm_temporal_contamination/llm_temporal_contamination.pdf) (1.5 MB) |
| **Mechanical Flows and Market Elasticity**<br>_Identifying demand multipliers from single-stock leveraged ETF rebalancing, and where the natural experiment breaks_ | 2026-12-14 | [Read Web](https://qwkw.github.io/Personal-Research/papers/leveraged_etf_elasticity/) · [PDF](papers/leveraged_etf_elasticity/leveraged_etf_elasticity.pdf) (1.5 MB) |
| **Breadth Instead of Brilliance**<br>_How several weak, uncorrelated strategies can pass a prop-firm evaluation as often as one strong one, and what that requires_ | 2026-11-18 | [Read Web](https://qwkw.github.io/Personal-Research/papers/diversification/) · [PDF](papers/diversification/diversification.pdf) (1.8 MB) |
| **Pricing the Prop-Firm Ticket**<br>_Pass rates, funded value and expected value when the strategy is held fixed_ | 2026-10-27 | [Read Web](https://qwkw.github.io/Personal-Research/papers/prop_pricing/) · [PDF](papers/prop_pricing/prop_pricing.pdf) (2.0 MB) |
| **Gamma Walls Have No Directional Insight**<br>_Dealer hedging flow tells you how price behaves near a strike, not which way it goes next_ | 2026-10-27 | [Read Web](https://qwkw.github.io/Personal-Research/papers/gamma_walls/) · [PDF](papers/gamma_walls/gamma_walls.pdf) (1.6 MB) |

## Abstracts

### Discrete States or Continuous Volatility?
*Why regime detectors find persistent regimes in continuous volatility processes, and how to test identifiability*

@negvol · 2026-12-14 · 6 figures — [Read Web](https://qwkw.github.io/Personal-Research/papers/regime_identifiability/) · [Open PDF](papers/regime_identifiability/regime_identifiability.pdf)

> Working paper. A statistical theory, Monte Carlo benchmark, and historical audit of SPY, TLT, GLD, EURUSD (2000–2014) and SPX 5-minute realized volatility (2006–2014). No trading strategy is tested.

<details>
<summary>Abstract</summary>

Hidden Markov models (HMMs), online change-point detectors, and distributional clustering routinely partition financial returns into "low-volatility" and "high-volatility" regimes with self-transition probabilities near 0.90–0.99. We show that persistent multi-state fits are not evidence of discrete market regimes. Any continuous, autocorrelated volatility process with zero discrete states forces a Gaussian HMM to reject $K=1$ by BIC and generates transition persistence indistinguishable from a true Markov-switching process. Across 40 simulated 5-year paths ($T =$ 1,260 days) per process, BIC selects $K \ge 2$ on 95% of GARCH(1,1) paths, 100% of Heston stochastic-volatility paths, and 100% of rough log-volatility paths ($H=0.12$), with mean self-transition probabilities of 0.978, 0.974, and 0.899 (compared with 0.967 on a true 2-state Markov-switching process). Bayesian online change-point detection (BOCPD) fires 12.4 false change points per 1,000 days on continuous rough volatility, and Wasserstein-1 $k$-means reports cluster persistence of 0.86. As sample length grows from 250 to 3,500 days, true Markov switching locks onto $K^* =$ 2.00, whereas Heston and rough volatility proliferate into $K^* =$ 3.90 and 2.80 quantile bands. Benchmarking six identifiability diagnostics on 90 test paths reveals a sharper limit: on daily returns alone, neither naive HMM log-likelihood (AUROC 0.706, 0% power at 5% false-positive rate) nor a GARCH(1,1) parametric bootstrap (AUROC 0.725, 0% power, because rough volatility also rejects Markovian GARCH 50% of the time) cleanly separates switching from rough volatility. Separation requires either high-frequency log realized-variance bimodality (Hartigan dip AUROC 1.000, 100% power; Sarle BC AUROC 1.000, 100% power) or split-window Viterbi stability (ARI AUROC 0.933, 60% power). On historical daily returns (2000–2014), BIC picks $K^* = 3\text{--}4$ on SPY, TLT, GLD, and EURUSD, yet the GARCH(1,1) bootstrap does not reject a continuous null at 5% on SPY ($p =$ 0.10), TLT ($p =$ 0.10), or EURUSD ($p =$ 0.33), rejecting only on GLD ($p =$ 0.03). Real SPX 5-minute log realized variance (2,239 days, 2006–2014) is unimodal (Hartigan dip 0.0046, Gaussian $p =$ 0.17, Sarle BC 0.385) with rough variogram exponent $\hat{H} =$ 0.17.

**Keywords:** regime switching, hidden Markov models, rough volatility, Heston model, Bayesian online change-point detection, Wasserstein clustering, identifiability, parametric bootstrap

</details>

### Memory or Reasoning?
*Identifying temporal contamination in financial language models, and why anonymization and cutoff splits fail*

@negvol · 2026-12-14 · 5 figures — [Read Web](https://qwkw.github.io/Personal-Research/papers/llm_temporal_contamination/) · [Open PDF](papers/llm_temporal_contamination/llm_temporal_contamination.pdf)

> Working paper. An identification theory, Monte Carlo study, and empirical re-identification audit on 520 US equities (2005-01-04 to 2014-12-31). No live language-model inference is simulated as empirical evidence.

<details>
<summary>Abstract</summary>

Financial forecasting papers evaluate pretrained large language models (LLMs) on historical filings, earnings calls, and news from periods inside the models' pretraining windows. To rule out look-ahead memorization, authors rely on two checks: masking company names and dates (anonymization) or comparing accuracy before and after the model's knowledge cutoff. We show that both checks fail structurally. First, on 20,280 historical stock-quarters across 520 US equities (2005-01-04–2014-12-31), stripping names, tickers, and dates leaves strong numerical fingerprints: a blind nearest-neighbor search on a 5-day return snippet rounded to 0.1% recovers the exact stock and quarter 99.7% of the time (99.6% for a 20-day snippet rounded to 1.0%, and 98.9% for a four-number quarterly summary table). Breaking those fingerprints requires adding 20–50% standard-deviation noise, which degrades the financial signal itself. Second, because pretraining corpora disproportionately cover crashes and blowouts, salience-weighted memorization inflates portfolio Sharpe ratios super-linearly: a zero-skill coin flip ($p_R = 0.50$) that memorizes 5% of historical events earns an annualized Sharpe of 0.39 under uniform memorization, 1.29 under quadratic salience, and 1.77 under top-tail memorization (a 4.6× multiplier). Third, pre-versus-post cutoff splits conflate contamination with market regime shifts: a 4-percentage-point shift in baseline predictability triggers false contamination alarms 27% of the time on a clean model and masks 10% contamination in 5%-detection territory. Fourth, we derive an exact 2×2 factorial counterfactual-anonymization estimator that pairs entity masking with sign-flipped financial prompts. It identifies total contamination $\lambda$, residual fingerprinting $\rho_{\text{reid}}$, and uncontaminated reasoning accuracy $p_R$ in closed form (56.0% vs. true 56% even under 20% contamination and 60% re-identification), and remains unbiased after post-cutoff calibration when flipped prompts incur a fluency penalty. Finally, strictly post-cutoff audits face a severe power barrier: under realistic earnings-date clustering ($D_{\text{eff}} = 3\text{--}6$), distinguishing genuine reasoning ($p_R = 0.53$, IC = 0.06) from noise at 80% power requires 5,146 to 10,292 post-cutoff events, far above the 200–800 samples typical in published studies.

**Keywords:** large language models, temporal contamination, look-ahead bias, entity anonymization, numerical fingerprinting, counterfactual evaluation, financial forecasting, statistical power

</details>

### Mechanical Flows and Market Elasticity
*Identifying demand multipliers from single-stock leveraged ETF rebalancing, and where the natural experiment breaks*

@negvol · 2026-12-14 · 6 figures — [Read Web](https://qwkw.github.io/Personal-Research/papers/leveraged_etf_elasticity/) · [Open PDF](papers/leveraged_etf_elasticity/leveraged_etf_elasticity.pdf)

> Working paper. A structural theory and Monte Carlo identification study. Intraday variance and volume shares are calibrated from 445 SPY 1-minute RTH sessions (2020-01-02 to 2021-10-21). No trading strategy is tested.

<details>
<summary>Abstract</summary>

Estimating the price elasticity of equity demand is difficult because investor flows respond to fundamental news. Daily-reset single-stock leveraged and inverse exchange-traded funds (ETFs) offer a cleaner setting: their end-of-day rebalancing trade is an exact linear function of the day's return and prior-close net assets, $\Delta E_t = \Phi_{t-1} r_t$, where $\Phi_{t-1} = \sum_j \beta_j(\beta_j-1)A_{j,t-1}$. Because $\beta(\beta-1)>0$ for every leveraged long and inverse fund, long and inverse products add rather than offset, and a −2× fund generates three times the rebalancing flow per dollar of assets of a +2× fund. We derive the closing-window equilibrium under inelastic demand and show four structural properties that govern empirical identification. First, because rebalancing depends on the closing price itself, closing returns satisfy a simultaneous fixed point with feedback parameter $\gamma = M_{\text{cl}}\phi$. Naive OLS regressions of closing returns on predicted rebalancing flow overstate $M_{\text{cl}}$ by $1/(1-\gamma)$ (+25.7% at $\gamma=0.20$ and +67.6% at $\gamma=0.40$), while inverting the fixed point cuts bias below 1.8%. Second, closing-window impact conflates Gabaix–Koijen permanent demand inelasticity ($M_{\text{perm}}$) with transient closing-auction inventory pressure; combining the closing regression with overnight reversal recovers both $M_{\text{perm}}$ and the permanent share $\theta$ without bias across 400 simulated panels. Third, two market behaviors break naive identification: anticipatory arbitrage that front-runs 60% of the flow attenuates narrow 15:30–16:00 permanent estimates by 34.0% (removed by widening the cutoff to 14:00), and contrarian daily share creations ($c=-0.4$) pull unadjusted estimates from 6.0 down to 3.95 unless realized creations are controlled. Fourth, finite-sample power is tight: under realistic cross-stock correlation ($\rho=0.30$), a single stock over 250 days has only 68% power to detect $M_{\text{perm}}=5$ at footprint $\phi=2\%$, whereas a 15-stock, 500-day panel reaches 100% power. Conditioning the structural multiplier on pre-close move quintiles separates linear macro inelasticity (flat near 6.03) from square-root microstructure impact (falling from 7.89 in Q1 to 4.11 in Q5).

**Keywords:** inelastic markets, demand elasticity, leveraged ETFs, closing auction, simultaneous feedback, price impact, identification, anticipatory arbitrage

</details>

### Breadth Instead of Brilliance
*How several weak, uncorrelated strategies can pass a prop-firm evaluation as often as one strong one, and what that requires*

@negvol · 2026-11-18 · 7 figures — [Read Web](https://qwkw.github.io/Personal-Research/papers/diversification/) · [Open PDF](papers/diversification/diversification.pdf)

> Working paper. A theory and simulation study on a stylised 50K evaluation sheet. It uses measured correlations and contract sizes of CME futures from 2018–2022 (lab studies E91, E91b and E93), and tests no strategy's edge.

<details>
<summary>Abstract</summary>

A futures prop-firm evaluation asks a trader to make a profit target before losing a drawdown, often within a time limit. We show that, once position size is chosen well, the pass rate depends on the strategy only through its Sharpe ratio multiplied by the square root of the time available. Two consequences follow. First, a basket of $K\) strategies ("legs") with Sharpe $s$ each and average pairwise correlation $\rho$ passes exactly as often as a single strategy with Sharpe $s\sqrt{K/(1+(K-1)\rho)}$: breadth is a perfect substitute for brilliance, and also for time. Second, correlation sets a ceiling of $s/\sqrt\rho$ that no number of legs can pass. On a \$3,000-target, \$2,000-drawdown sheet with an end-of-day trailing floor and 120 sessions, one leg with an annual Sharpe of 1 passes 0.46 of the time against 0.38 at zero edge. Four independent Sharpe-1 legs pass 0.67, as often as one Sharpe-2 leg, and eight pass 0.81. At the average cross-group instrument correlation measured in E91 ($\bar\rho=$ 0.12), eight legs give 0.69. We then attack the equivalence. Explicit simulations of baskets with fat-tailed and negatively skewed legs stay within 0.02 of the Gaussian formula, and baskets of intermittent legs come within 0.02 of it from four legs on, because a sum of independent legs is closer to Gaussian than any one of them. Correlation that rises on stress days costs nothing beyond what it does to the full-sample Sharpe, but a planner who measures correlation on calm days overstates the pass rate by up to 0.15. The binding problems lie elsewhere. On the 50K sheet the whole basket's daily risk budget is about \$250–300, so only micro and small contracts fit (E91b, E93). And breadth diversifies noise, not bias. If legs are kept because they cleared "Sharpe \(\ge 1$" on five years of development data, and each was the best of 20 configurations, a basket of eight that looks like a 0.90 pass is in truth worth 0.46 when one candidate in five is real, and 0.38 when none is. The arithmetic of diversification is as strong as advertised. The evidence it requires is $K$ times harder to produce.

**Keywords:** proprietary trading, evaluation, diversification, Sharpe ratio, breadth, fundamental law of active management, correlation, drawdown, selection bias

</details>

### Pricing the Prop-Firm Ticket
*Pass rates, funded value and expected value when the strategy is held fixed*

@negvol · 2026-10-27 · 8 figures — [Read Web](https://qwkw.github.io/Personal-Research/papers/prop_pricing/) · [Open PDF](papers/prop_pricing/prop_pricing.pdf)

> Working paper. A theory and simulation study on stylised rule sheets, with one test on real MNQ overnight paths from 2018–2022 (Section 7). Industry pass-rate disclosures are used only to calibrate Section 6.3.

<details>
<summary>Abstract</summary>

A futures prop-firm evaluation is a contingent claim. The trader pays a fee, receives a simulated account with a profit target and a drawdown floor, and, on passing, a funded account whose payouts are a share of profits with no liability for losses. We price this claim for a trader whose strategy is fixed (a given daily Sharpe ratio per unit of size) and ask which choices other than the strategy move the pass rate and the expected value. Two identities organise the answer. By Wald's identity, the pass rate equals $(\bar d+\mu\,\mathbb E[\tau])/(T+\bar d)$: an *effective drawdown* $\bar d$ set by the floor rules, plus edge times time in the market. In the funded stage, expected payouts equal edge times expected life plus the drawdown surrendered at the end. Hence at zero edge no strategy shape, win rate or reward:risk choice can lift the pass rate above $D/(T+D)$, and no funded account pays more than the split times the drawdown on average. Every lever works through $\bar d$ or $\mu\,\mathbb E[\tau]$. Size is the main one: a trader without an edge should trade large in the evaluation (bold play), which raises the zero-edge pass rate under end-of-day trailing from 0.27 to 0.40; a trader with an edge should trade small in both stages. Consistency rules remove most of the bold-play lever, and a daily profit stop recovers part of it. On a stylised one-time-fee sheet, a zero-edge ticket is worth \$64 with one size throughout and \$331 sized per stage, and the break-even daily Sharpe is −0.028. Inverting disclosed industry pass rates through the model gives an implied population edge of roughly −0.08 per day, which is how firms that sell positive-value tickets to a zero-edge trader still profit. On 1,215 real MNQ overnight sessions, the Brownian model matches pass rates to within about 0.04 except under consistency rules, where fat tails cost more. The overnight premium (a net daily Sharpe of +0.049) is worth \$247–\$398 per ticket over a coin flip at one contract. Sizing a coin flip per stage recovers \$113–\$196 of that without any edge, and at the 90% lower bound of the drift estimate the premium adds only \$9–\$18.

**Keywords:** proprietary trading, evaluation, barrier option, drawdown, gambler's ruin, bold play, optional stopping, expected value, position sizing

</details>

### Gamma Walls Have No Directional Insight
*Dealer hedging flow tells you how price behaves near a strike, not which way it goes next*

@negvol · 2026-10-27 · 7 figures — [Read Web](https://qwkw.github.io/Personal-Research/papers/gamma_walls/) · [Open PDF](papers/gamma_walls/gamma_walls.pdf)

> Working paper. A theory and simulation study: no market data is used.

<details>
<summary>Abstract</summary>

Options analytics publish "call walls" and "put walls" (the strikes with the most open interest or dealer gamma) and read them as direction: price should turn down at a call wall and up at a put wall. We argue that gamma walls carry no directional insight that a trader can use. The argument starts from the mechanics of delta hedging. Hedging on gamma changes the *second* moment of price, damping or amplifying moves near a strike. It leaves the *first* moment untouched. With prompt hedging, price remains a martingale through a wall: the odds of leaving up or down stay at one half, and a touch carries no expected move. The only drift hedging produces comes from charm net of a convexity term that nearly cancels it. Its sign depends on the dealer's side and on implied minus realized variance, and the wall shows neither. The one first-moment effect that survives is the dealer's delayed re-hedge of the move that made the touch. That effect is public, uninformed, gone within minutes, and can be pre-empted by faster traders. We simulate 40,000 sessions per configuration under three price-impact models. At the dealer gamma implied by Cboe's measured 0DTE positioning, a touch of a long-gamma call wall is followed by under one E-mini tick of expected move, and the odds of a lower price peak at 0.53 and return to 0.50 within about ten minutes. No fade rule clears a 0.5-point round-trip cost. Adding gamma-regime context does not change this. What walls do forecast is volatility and pinning. A literature review finds that every documented hedging effect is of that kind, and that comparable predictable flows have been competed away.

**Keywords:** gamma exposure, dealer hedging, open interest, direction, support and resistance, pinning, 0DTE, price impact

</details>

---

<sub>This index (`README.md` and `index.html`) is generated automatically from `papers/` via `scripts/build_index.py` and GitHub Actions.</sub>
