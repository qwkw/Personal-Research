# Personal Research

Working papers by **@negvol**.

**[Open the Web Index &rarr;](https://qwkw.github.io/Personal-Research/)** *(rendered HTML with math & figures, plus PDFs)*

## Papers

| Paper | Date | Open |
|---|---|---|
| **Breadth Instead of Brilliance**<br>_How several weak, uncorrelated strategies can pass a prop-firm evaluation as often as one strong one, and what that requires_ | 2026-11-18 | [Read Web](https://qwkw.github.io/Personal-Research/papers/diversification/) · [PDF](papers/diversification/diversification.pdf) (1.8 MB) |
| **Pricing the Prop-Firm Ticket**<br>_Pass rates, funded value and expected value when the strategy is held fixed_ | 2026-10-27 | [Read Web](https://qwkw.github.io/Personal-Research/papers/prop_pricing/) · [PDF](papers/prop_pricing/prop_pricing.pdf) (2.0 MB) |
| **Gamma Walls Have No Directional Insight**<br>_Dealer hedging flow tells you how price behaves near a strike, not which way it goes next_ | 2026-10-27 | [Read Web](https://qwkw.github.io/Personal-Research/papers/gamma_walls/) · [PDF](papers/gamma_walls/gamma_walls.pdf) (1.6 MB) |

## Abstracts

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
