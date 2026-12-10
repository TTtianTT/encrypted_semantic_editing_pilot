# R7d 复核（LEAD_ROUND26 B93，2026-12-10）

**规程**：两个冷启动子代理，规程同 R7c。
- 只读 B92 编译出的 PDF（111 页）、逐页文字、claims.yaml、numbers.tex 和 predictions_all.json。
- 论断复核另给了两份材料：
  - R7c 中仍不成立的 8 条，以及 R7c 另提的发现；
  - `git diff lead/round25..lead/round26 -- paper/sections paper/main.tex` 的逐词差异。
- 不读计划、报告、LEAD_ROUND*、DECISIONS；不装包，不改论文。
- Python 只在 defq 作业中经 srun 运行：数学 79262、79267、79273；论断复核没有运行 Python。
- 报告中没有绝对路径。

## 概要

**论断复核**（全文见 REVIEW_LOG.md 同日条目）
- **R7c 的 8 条与 2 项另提发现**：10 句都已改写，没有删除。
  - 8 条中 5 条 SCOPE、3 条 STATUS，全部改为 SUPPORTED；
  - "non-CE cells"改为 SUPPORTED；
  - 表 9 的 sections 列仍为 STATUS：改为印出的节号后，抽查 41 行中 9 行不对或不全。原因在源文件中 `\claim{}` 标记的位置，映射本身无误。
- **本轮改过的句子**：判 38 句，跳过 1 句。36 SUPPORTED，1 STATUS（表 9 sections 列），1 UNSUPPORTED（表 38 表注 λ = rel·tr C/dim，应为 10^rel；已在 B93 提交中修正生成脚本）。
- 去重后共 38 句；所有界都按安全方向舍入；附注 2 的比例与台账 CLtheoryRtwo* 一致（正文中为手写数字）。

**数学复核**（下文原文）
- 没有不正确的陈述，结论都不受影响。
- 附录 C 命题 1 与"Two consequences"、附注 2、第 4 节：正确，有可修补的缺口。附录 G 岭回归段：正确。
- 最重要的问题：
  - 第 5 页"pulls ... up to a_k/sin(πk/N)"：θ_k > π/2 时收敛比为负，第一步可到 a_k√(1+sin θ_k)，最多为所述界的 1.21 倍；而正文下一句用到的正是这种情形（1/k 幅度）。
  - 共享映射的充要条件中，"if"方向需要 Ω 存在（一般位置）。
  - N = 8 的边界：|y₀| = a₁ sin(π/8) 时出现平局，按规则算错；"≤"应改为"<"。整数度的线网格碰不到这些角度，所以 B90 的检查看不到。
  - (i) 的证明漏了"A_k、B_k 在 S 中并构成 S 的基"这一步。

---

## R7d: mathematics re-check

Inputs: paper.pdf / text pages 3, 5, 6, 55-59, 92, 106-107; claims.yaml, numbers.tex (CLtheoryRtwo*, CLtheoryPone*).
Numerical checks: `work/math/check.py`, `check2.py`, `check3.py`, each run through `run.slurm` (jobs 79262 and the two after it; logs under `work/logs/`).

## Summary of verdicts

| item | statement | verdict |
|---|---|---|
| 1 | App. C, Proposition 1; "Two consequences" (i), (ii) | correct with a fixable gap |
| 2 | App. C, Remark 2 (as rewritten) | correct with a fixable gap |
| 3 | App. G, ridge paragraph (+ Table 38) | correct |
| 4 | Sec. 4: proof sketch, Fourier-pair sentence, shared-map condition | correct with a fixable gap |

No result is wrong in a way that changes a conclusion. Problems that remain: a missing hypothesis in (ii), an "up to" bound that holds only in the limit when θ_k > π/2 (the main text applies it in exactly that case), one boundary case of the Remark 2 pattern at N = 8, and some minor precision points. The ranked list is at the end.

---

## 1. Proposition 1 and "Two consequences" (p. 55-56)

**Statement.** Take any code c(x) = µ + c̃(x) with µ the mean of the N codes, so Σ_x c̃(x) = 0, and let S = span{c̃(x)}. If T(h) = h + Δh + b satisfies T(c(x)) = c(x+1) for all x (cyclically), then rank Δ ≥ dim S. A linear Ω: S → S with Ω c̃(x) = c̃(x+1) then exists, and (Δ*, b*) = ((Ω−I)P_S, −Δ*µ) attains the bound. Ω exists whenever the codes are in general position (dim S = N−1).

**Proof check.**
- Averaging Δc(x) + b = c(x+1) − c(x) over x gives Δµ + b = 0, because the right side averages to 0 and the mean of c is µ. This step is where "µ is the mean" is used. It follows that Δc̃(x) = c̃(x+1) − c̃(x). Ω := (I+Δ)|_S sends each c̃(x) to c̃(x+1) ∈ S, so by linearity it sends S into S. Correct.
- Fixed points. If Ωv = v then v = (1/N)Σ_{t<N} Ω^t v, which is trivial. The average sends c̃(x) to (1/N)Σ_t c̃(x+t) = 0. The c̃(x) span S, so the average is 0 on S and v = 0. Hence Ω−I is injective on S, and rank Δ ≥ rank Δ|_S = dim S. Correct.
- Attainment. T*(c(x)) = c(x) + (Ω−I)P_S(µ + c̃(x)) − (Ω−I)P_Sµ = µ + Ωc̃(x) = c(x+1), and rank Δ* = dim S by injectivity. Correct.
- Existence in general position. The only relation among the c̃(x) is the all-ones relation, and the shift preserves it, so Ω is well defined. Correct. "General position" is not defined anywhere in the paper. The proof uses "the N points are affinely independent (n ≥ N−1)", and the paper should say so.
- Numerical check (check.py). Random codes with N ∈ {3,5,7,8,12} and n ∈ {N−1, N+5}: Ω exists (shift residual ≤ 2e-13), Δ* is exact (≤ 4e-13) with rank dim S = N−1, σ_min(Ω−I|_S) > 0, and the best affine fit of rank dim S−1 has residual > 0. As a counterexample outside general position, N = 6 random points in R^3 give shift residuals 2.3-3.0, so no Ω exists and no exact affine map exists at any rank.

**(i) Ω in Fourier-pair coordinates.** Expanding c̃(x+1) gives
Σ_k cos(θ_k x)[A_k cos θ_k + B_k sin θ_k] + sin(θ_k x)[B_k cos θ_k − A_k sin θ_k].
Comparing with Ωc̃(x) = Σ_k ΩA_k cos + ΩB_k sin gives the stated formulas. In the basis (A_k, B_k) the matrix of Ω is [[cos, −sin],[sin, cos]], the rotation by +θ_k. The Nyquist case (θ = π, B = 0) gives ΩA = −A, which is correct. Numerically the formulas hold to ≤ 6e-14 in all ten cases above.

Gaps, all one-liners:
- (a) Ω is defined only on S. The proof needs A_k, B_k ∈ S, which holds because they are combinations of the c̃(x).
- (b) "these functions of x form a basis": without the constant they form a basis only of the mean-zero functions. That is enough here, since both sides have mean zero, but the text should say so.
- (c) "in the coordinates of its Fourier pair" needs A_k and B_k to be linearly independent. In general position this holds: the N−1 vectors {A_k, B_k} span S, which has dimension N−1, so they form a basis. Neither the statement nor the proof says this.
- (d) The hypothesis is stronger than needed. The argument works whenever Ω exists. For 0 < θ_k < π, B_k = cA_k ≠ 0 would force c² = −1, so a nonzero pair is always independent. Distinct eigenvalue pairs e^{±iθ_k} then make the sum direct.
- (e) The planes span{A_k, B_k} are not orthogonal. After the Gram–Schmidt orthonormalization of App. G, Ω is block upper triangular, not block-diagonal rotations. The main text on p. 5 correctly says "before orthonormalization". The sentence on p. 3 does not (problem 5).

**(ii) Shared map.**
- Necessity is correct. In each world, averaging gives Δµ_w + b = 0, so Δ vanishes on D = span{µ_w − µ_w'}. Δ = Ω−I is injective on S, so D ∩ S = {0}.
- Sufficiency is correct given Ω. Set Δ = Ω−I on S and 0 on a complement containing D (one exists because D ∩ S = 0). Then b = −Δµ_w does not depend on w, and the rank is dim S.
- **Missing hypothesis.** Sufficiency needs Ω to exist, for example in general position, which (i) assumes but (ii) does not repeat. Without Ω, no exact map exists even for one world, while D ∩ S = {0} can hold trivially. Example: one world, or worlds with D ⊥ S, with the N = 6 code in R^3 above.
- Numerical check: with D = span of a difference that has a component in S but does not lie in S, there is an exact shared map of rank 6 (residual 2e-14). With D ⊂ S the residual is 4.4. With D spanned by three differences whose span meets S nontrivially although no single difference lies in S, the residual is 3.2. These confirm the condition is on the span, not on the individual differences.

**Verdict: correct with a fixable gap** (the hypothesis in (ii); independence in (i)).

---

## 2. Remark 2 (p. 57)

**Formulas.**
- Under Prop. 2(c), at r = dim S − 1 we have Δ|_S = P_U(Ω−I)|_S with U = (other planes) ⊕ ℓ. On the fundamental this is I + P_ℓ(Ω_1 − I), with no mixing between planes. In (ℓ, ℓ⊥) coordinates oriented as (u_1, v_1), I + P_ℓ(R−I) = [[cos θ_1, −sin θ_1],[0, 1]]. Correct.
- The recursion x_{t+1} = x_t cos θ_1 − y_0 sin θ_1 has fixed point −y_0 sin θ/(1−cos θ) = −y_0 cot(θ/2), and x_t − x* = cos^t θ_1 (x_0 − x*). Correct. Simulated: x_500 agrees with −y_0 cot(θ_1/2) to 6 digits for N = 3, 4, 5, 7, 12.
- The distance of the limit from the centre is √(y_0² cot² + y_0²) = |y_0|/sin(θ_1/2). The limit lies outside the circle of radius a_1 iff |y_0| > a_1 sin(θ_1/2). Correct, as a statement about the limit point. The bound a_1/sin(θ_1/2) ≈ a_1N/π is also correct.
- N = 4: cos θ_1 = 0, so convergence takes one step. Correct.
- **Negative ratio.** For the fundamental this happens only at N = 3, with ratio −1/2: convergence is geometric and alternates in sign, so the formula is correct. The transient behaves differently, though. For cos θ ≥ 0, x_t lies between x_0 and x*, so ‖(x_t, y_0)‖ ≤ max(a_1, |y_0|/sin(θ/2)): the "up to a_1/sin(θ_1/2)" bound holds along the whole chain, and if the limit is inside the circle the whole trajectory stays inside. For cos θ < 0 the first step can go further out. The largest singular value of the step matrix is √(1+|sin θ|). Simulated maximum norm over starts and steps, as a ratio to 1/sin(θ/2): 1.00 for θ ≤ 90°, then 1.079 at 100°, 1.183 at 120° (N = 3), 1.207 at 135°, 1.183 at 150°, 1.167 at 154.3°.
- **Substituting θ_k for θ_1.** The fixed point, the ratio cos θ_k and the limit distance |y_0|/sin(θ_k/2) remain literally valid, and so does the Prop. 2(c) analogue: if e_k is strictly least, the two copies of e_k are the two smallest entries. Three things do not carry over:
  - (a) "for N = 4 in one step" becomes "when 4k = N";
  - (b) "≈ a_1N/π" does not carry over, since a_k/sin(πk/N) is not ≈ a_kN/(πk) unless k ≪ N;
  - (c) for k > N/4 the ratio is negative and the trajectory exceeds a_k/sin(θ_k/2) by up to 21%, so "A cut fundamental can therefore weigh up to 1/sin(θ_1/2) times as much as a frozen one" does not transfer by substitution.

  This is not hypothetical. Under the 1/k spectrum that the main text uses next, the least plane is k = 3 at N = 7 (θ = 154°), k = 3 at N = 8 (135°) and k = 5 at N = 12 (150°), all with negative ratio. Nor does the numerical pattern transfer: under 1/k, with equal weights, the cut chain of the least plane composes from 100% of (line, start) pairs at N = 7 and N = 12, as does the frozen one (check.py). "The same holds" must therefore mean only the dynamics.
- **N = 3.** Here K = {1} and |K| = 1, so the condition of Prop. 2(c) ("|K| ≥ 2") fails, and the frozen rank dim S − 2 = 0 lies outside Prop. 2 (r ≥ 1). The conclusions still hold: at r = 1 every minimizer keeps a line of the fundamental by a tie, and r = 0 is the identity, whose chain fails. But the case is outside "Under the condition of Proposition 2(c)", and the paper should say so.

**Readout terms.** In the score difference, −λ_1‖P_1(h−µ_w) − P_1c̃(y)‖² + λ_1‖P_1(h−µ_w) − P_1c̃(y')‖²:
- ‖P_1(h−µ_w)‖² cancels;
- ‖P_1c̃(y)‖ = ‖P_1c̃(y')‖ = a_1, so those terms cancel too;
- what remains is 2λ_1⟨P_1(h−µ_w), P_1(c_w(y) − c_w(y'))⟩, with µ_w cancelling inside the second factor.

Correct, including the use of µ_w (world w's mean) rather than µ̄. The factor 1/sin(θ_1/2) follows by Cauchy–Schwarz for N ≥ 4 along the whole chain, and for all N in the limit.

**Numerical pattern (re-simulated, check.py / check2.py).** Setup: every harmonic present, a_k = 1, equal weights, lines φ = j·π/180 (j = 0..179), every start, 20N steps, ties counted as errors (tolerance 1e-9 and 0 give the same result).

| N | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|
| frozen share | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| cut share (mine) | 0 | 0 | .128 | .328 | .226 | .250 | .294 | .350 | .338 | .361 |
| cut share (paper) | 0 | 0 | .128 | .328 | .226 | .250 | .294 | .350 | .338 | .361 |
| inside-band share | 0 | 0 | .315 | .967 | .789 | 1 | 1 | 1 | 1 | 1 |
| outside-band share | 0 | 0 | 0 | 0 | 0 | 0 | .086 | .182 | .190 | .228 |

All ten quoted shares and the ledger's inside-band shares are reproduced exactly. The pattern holds: frozen composes from every start for N ≥ 9 and from none for N ≤ 8; cut composes from some pairs for N = 5..12 and from none for N = 3, 4. With a half-degree-offset grid the shares move in the third decimal (.122, .333, .226, .244, .289, .344, .338, .356), so they depend on the grid. That is harmless, but "180 lines" should name the grid (integer degrees).

**Boundary case at N = 8.** The claim is "every start with |y0| ≤ a1 sin(θ1/2) when N ≥ 8". A fine sweep (7200 lines) shows every pair strictly inside the band composes for N = 8..12. At N = 8 with |y_0| = a_1 sin(π/8) exactly (relative angle 22.5° + 45°m), however, the chain fails: an exact tie at step 4 (margin 0.0) for one orientation, and a tie approached in the limit (margin 1.4e-10 at step 71) for the other. Ties count as errors, so the "≤" claim is false at equality for N = 8. The integer-degree grid never hits 22.5° + 45°m, so the authors' check could not see it. With the half-degree grid the N = 8 inside-band share is 0.957 (16 boundary pairs). For N = 9, 10, 12 the boundary is on my grid and composes. Fix: write "<", or "≤ when N ≥ 9".

**Conclusions.**
- "the outcome depends on N, the amplitudes and the weights" is correct: frozen versus cut reverses between N ≤ 8 and N ≥ 9, and under 1/k both compose.
- "For N ≥ 9 a cut fit thus fails as an operator where a frozen one composes" is correct: cut shares are below 1 and frozen shares are 1.
- "for 5 ≤ N ≤ 8 cutting the fundamental costs less than freezing it" is correct: cut shares are positive and frozen shares are 0.

**Verdict: correct with a fixable gap** (the N = 8 boundary; the scope of the θ_k substitution; N = 3 outside the stated condition).

---

## 3. Appendix G, ridge paragraph (p. 106; Table 38 p. 107)

**Per-step action.** Ideal code, offset differences ⊥ S, input covariance v_k I on plane k:
- the ridge solution is B = (Ω−I)Σ(Σ+λI)^{-1}, which is γ_k(Ω_k − I) on plane k and 0 off S;
- each step is therefore (1−γ_k)I + γ_kΩ_k with γ_k = v_k/(v_k+λ). Exact.
- Simulated (N = 7, 8, 12; 5 worlds; offsets ⊥ S; λ = 0.05): the deviation from (1−γ)I + γΩ is ≤ 1e-15 and leakage off the plane is ≤ 8e-16.
- Ranking: the squared singular values of C^{1/2}B̂ equal e_kv_k/(v_k+λ) to 6 digits in all three cases, because e_k = 4v_k sin²(πk/N) both for 2-D planes (v = a²/2) and for the Nyquist line (v = a²). The statement "ranks plane k by e_kv_k/(v_k+λ)" is exact, and v_k/(v_k+λ) increases with v_k, so the ridge favours large-amplitude planes.
- "For λ → 0 this is the reduced-rank regression of Proposition 2" is correct (the minimum-norm limit, A = 0).

**Lag and radius.** Write z = ε + (1−ε)e^{iθ} with ε = 1−γ:
- |z|² = 1 − 2ε(1−ε)(1−cos θ), so |z| = 1 − ε(1−cos θ) + O(ε²);
- arg z = θ − ε sin θ + O(ε²).

Both first-order claims are correct. The radius formula is exact iff (1−cos θ)² = 2(1−cos θ), that is iff θ = π. So "exact on a Nyquist line (θ_k = π, no lag)" is correct, and it is the only exact case. There z = −(1−2ε). Numerically, at γ = 0.9988 exact and first-order values agree to 1e-6. At γ = 0.7 and θ = 90° they differ by 0.10 rad in lag, so the formulas are first-order, as stated.

**Numbers against Table 38.**
- λ ≤ 0.03% of v_1: the maximum λ/v_1 is 2.8e-4. Consistent.
- 1−γ ≤ 0.12%: the minimum γ_min is 0.9988, rounded down. Consistent.
- Fundamental ranked last: column "1st" = 1 in all 16 rows × 4 fits = 64. Consistent.
- The ordering changes only for λ ≥ 0.18 v_1: the minimum λ*/v_1 is 0.18 (Mistral weekday). Consistent.
- "fit" column = 1 in all rows, so the claim of 32 of 32 is consistent.

Cross-checks:
- (a) λ*/v_1 recomputed from the Table 28 amplitudes under the ideal-code model (check3.py) gives 0.48/0.42, 0.16/0.19, ∞/∞, ∞/∞, 6.1/13.5, 3.9/3.0, 5.4/4.4, 0.33/0.33, 1.65/1.87, 1.15/1.10, 39/∞, 2.7/2.4, 0.13/0.18, 0.15/0.22 (mine/Table 38). This is the same order everywhere, and the smallest value is still about 400 times the largest λ/v_1.
- (b) 1−γ_min ≈ (λ/v_1)(v_1/v_min). For Gemma 3 month, Table 28 gives v_6/v_1 = 0.23, against the 0.22 implied by Table 38. Consistent.
- (c) The effect on chains at worst, 1−γ = 0.0012 (check.py):
  - over 10N = 120 steps the cumulative lag is ≤ 0.144 rad, against a state spacing of ≥ 0.52 rad on every plane;
  - the radius falls to 0.75 on a Nyquist line, but a radius shrink of a correctly rotated plane cannot change the readout's argmax, because all codes of a plane have the same norm.
  - So "neither effect is visible" is supported. It is an inference, not a measurement, and one sentence with this argument would make it checkable.

**Does the conclusion follow?**
- "Ridge negligible, ranking unchanged": yes, by a factor of at least 600.
- "The real fits give up the fundamental in 32 of 32": what is measured is that the fit's output span captures the fundamental least, with a share of 0.55–0.80 against ≥ 0.91 for the other planes. An ideal cut (Remark 2) would keep exactly 0.5. The data support "cut / captured least". "Give up" suggests the plane is dropped whole, which at rank N−2 is the frozen case, not the cut. This is wording only (problem 7).
- The 64-of-64 "ordering" rests on per-dimension energies from a particular plane construction. On Gemma 3 month the locked spectrum test, on shared orthonormalized planes, found the Nyquist line changing less (App. D.10, p. 92). The direct output-span measurement is the evidence that carries the claim.

**Verdict: correct.** The formulas are exact or first-order exactly as claimed, and the numbers are internally consistent and support the conclusion.

---

## 4. Section 4, main text (p. 3, 5, 6)

- **Proof sketch** (p. 5): "Averaging the N equations gives ∆µ + b = 0, so ∆ equals Ω− I on S. If Ωv = v ... then v = 1/N Σ Ω^t v, and this average of the powers of Ω sends every ˜c(x), and so all of S, to 0; hence v = 0, Ω− I is injective on S and rank ∆≥ dim S." This is correct and matches App. C. It needs µ to be the mean of the N codes. The main text only says "Write the clean slot code as c(x) = µ+˜c(x), with centred states spanning a subspace S". "Centred" implies it, but the averaging step depends on it, and App. C now states it explicitly.
- **Fourier-pair sentence** (p. 5): "in the coordinates of each harmonic plane's Fourier pair, before orthonormalization, it is the rotation by 2πk/N (Appendix C)". This is correct and agrees with (i), including the qualification. However, p. 3 says "a state write must depend on the source: by Proposition 1 (Section 4) it rotates every harmonic plane of the slot code". Proposition 1 gives injectivity of Ω−I, so every Ω-invariant plane moves. The rotation is consequence (i), and only in non-orthonormal Fourier-pair coordinates. "moves every harmonic plane" would be accurate. p. 5 "So an exact step must move every harmonic plane" is correct.
- **Shared-map condition** (p. 5): "Worlds that share ˜c share one exact map if and only if their offset differences span a space that meets S only at 0, as when they are orthogonal to S (Appendix C)." This agrees with (ii) and carries the same missing hypothesis: Ω must exist, for example in general position. Prop. 2, used next, assumes the special case of differences orthogonal to S, which is consistent.
- **Rank N−2 sentence** (p. 5): "at rank N− 2 it keeps one line of the plane that changes least, and the step pulls that plane's coordinates up to ak/ sin(πk/N) from the centre (Remark 2, Appendix C)". There are three problems:
  - (a) "rank N−2 = dim S − 1" needs every harmonic present.
  - (b) If the least plane is a Nyquist line it is dropped whole, not cut (Remark 2's last sentence).
  - (c) "up to" holds for the limit, and for the whole trajectory only when θ_k ≤ π/2. The next sentence, "With amplitudes decaying as 1/k that plane is a high harmonic of small ak", is exactly the case θ_k ∈ (135°, 154°], where the first step reaches a_k√(1+sin θ_k), 17–21% beyond a_k/sin(πk/N).

  The appendix results are used within their hypotheses for the fundamental, which is what the measured spectra give (14 of 14 combinations), so no conclusion changes.
- **Ridge sentence** (p. 5-6): "their ridge is negligible (λ at most 0.03% of the fundamental's input variance), and at rank N− 2 they give up the fundamental in 32 of 32 fits". This agrees with App. G and Table 38, subject to the wording note on "give up".

**Verdict: correct with a fixable gap.**

---

## Ranked problems still needing the authors' attention

1. **"Up to" is wrong in the case the main text applies it to.** p. 5: "the step pulls that plane's coordinates up to ak/ sin(πk/N) from the centre". p. 57: "The same holds for whichever two-dimensional plane changes strictly least, with θk in place of θ1".
   - For θ_k > π/2 (k > N/4: the ratio cos θ_k is negative) the first step reaches a_k√(1+sin θ_k), up to 1.21 × a_k/sin(θ_k/2).
   - This is precisely the 1/k case named in the next sentence on p. 5: k = 3 of N = 7, k = 3 of N = 8, k = 5 of N = 12.
   - In that case "can therefore weigh up to 1/ sin(θ1/2) times as much" and "for N = 4 in one step" do not carry over by substitution, and neither does the N ≥ 9 / N ≤ 8 pattern: under 1/k both the cut and the frozen chain compose from every pair.
   - Fix: say "tends to a point at distance |y0|/sin(θk/2) ≤ ak/sin(θk/2)", and restrict "the same holds" to the limit and ratio formulas.
2. **Missing hypothesis in the shared-map equivalence.** p. 56: "(ii) Worlds w with codes µw + ˜c(x) share one exact map if and only if the differences µw− µw′ span a space D with D∩ S ={0}". p. 5: "Worlds that share ˜c share one exact map if and only if their offset differences span a space that meets S only at 0".
   - The "if" direction needs Ω to exist (general position, or the ideal code).
   - Counterexample: 6 codes in R^3 admit no exact map, even with D = {0}.
3. **N = 8 boundary.** p. 57: "among them every start with |y0|≤ a1 sin(θ1/2) when N≥ 8".
   - At equality and N = 8 the chain ties: margin 0 at step 4 for one orientation, and a tie in the limit for the other. Ties count as errors, so it fails.
   - The 1°-grid of "180 lines" never hits that boundary (22.5° + 45°m).
   - Fix: "<", or "≤ for N ≥ 9", and name the grid.
4. **The (i) proof omits the step that makes the "coordinates" exist.** p. 55: "Ω acts on each harmonic plane as the rotation by θk = 2πk/N in the coordinates of its Fourier pair ... which are unique because these functions of x form a basis".
   - It should add that A_k, B_k ∈ S, and that in general position the N−1 vectors {A_k, B_k} are a basis of S.
   - The functions form a basis of the mean-zero functions only, since the constant is omitted.
   - Optionally: (i) holds whenever Ω exists.
5. **Attribution and orthonormalization on p. 3.** "by Proposition 1 (Section 4) it rotates every harmonic plane of the slot code".
   - Rotation is consequence (i), and only in the non-orthonormal Fourier-pair coordinates. On the orthonormalized planes used for measurement, Ω is block-triangular.
   - Suggest "moves every harmonic plane".
6. **Undefined terms in the main text.** p. 5: "Write the clean slot code as c(x) = µ+˜c(x), with centred states" does not say that µ is the mean of the N codes, although the averaging step in the proof sketch needs it. "General position" is not defined anywhere: it should say affinely independent, n ≥ N−1.
7. **"Give up" versus "cut".** p. 106: "so the real fits give up the fundamental in 32 of 32". p. 6: "at rank N− 2 they give up the fundamental in 32 of 32 fits".
   - What is measured is that the fundamental is captured least: 0.55–0.80 of it is retained, against 0.5 for an ideal cut. By Remark 2 that is a cut, not the plane being dropped.
   - Also, "In our slot fits neither effect is visible" is inferred. A one-line bound would make it checkable: over 10N steps at 1−γ = 0.12% the lag is ≤ 0.14 rad against a spacing of ≥ 0.52 rad, and a radius shrink cannot move the argmax.
8. **N = 3 is outside the stated hypotheses.** p. 57: "Under the condition of Proposition 2(c)", applied in "from none for N = 3 and 4". N = 3 has K = {1}, which violates |K| ≥ 2, and the "frozen" rank 0 is outside Prop. 2. The conclusion is still right (a tie keeps a line; rank 0 is the identity), but the paper should say so. At N = 3 the transient also exceeds the 1/sin(θ1/2) factor: 1.366 against 1.155.
