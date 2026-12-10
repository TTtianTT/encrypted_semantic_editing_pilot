# R7c 复核（LEAD_ROUND25 B87，2026-12-10）

**规程**：两个冷启动子代理，规程同 R7b。
- 只读 B86 编译出的 PDF（110 页）、逐页文字、claims.yaml、numbers.tex 和 predictions_all.json。
- 论断复核另给了两份材料：
  - R7b 审计中非 SUPPORTED 的 37 行（set 1 的 16 行，set 2 的 21 行）；
  - `git diff lead/round24..lead/round25 -- paper/sections paper/main.tex` 的逐词差异。
- 不读计划、报告、LEAD_ROUND*、DECISIONS；不装包，不改论文。
- Python 只在 defq 作业中经 srun 运行：数学 79179（在 E 节中断）、79180（完整重跑）；论断 79181（附注 2 的理想码检查）。
- 报告中没有绝对路径。

## 概要

**论断复核**（全文见 REVIEW_LOG.md 同日条目）
- **R7b set 1 的 16 行**：13 行 SUPPORTED，3 行 SCOPE，没有删除的。
- **R7b set 2 中不与 set 1 重复的 7 行**：
  - 5 行改为 SUPPORTED；
  - S4l 拆成两句，一句 SCOPE，一句 SUPPORTED；
  - S2d′（"tagged commit"）已删除。
- **本轮改过的句子**：58 项（一张表的各行算一项），50 SUPPORTED，5 SCOPE，3 STATUS，0 UNSUPPORTED。
- **合并去重**：60 项，其中 59 项仍在文中，51 SUPPORTED，5 SCOPE，3 STATUS，0 UNSUPPORTED；另有 1 项已删除。
- 所有界都按安全方向舍入。

**数学复核**（下文原文）
- 没有不正确的陈述。四项都"正确，有可修补的缺口"，命题 2(c) 与附注 1 完全正确。
- 最重要的缺口：
  - 附录 C 命题 1 的陈述没有写明 µ 是各码的均值；
  - 附注 2 需要等权读出，且只对 5 ≤ N ≤ 8 成立；
  - 附录 G 的滞后公式只到一阶，漏了收缩项；
  - 第 4 节"共享一个精确映射"一句引错了命题，而且所给条件只是充分条件。

## 数学复核原文（work/math/math.md）

# R7c mathematics re-check

Scope: the statements changed since R7b. These are Proposition 1, Proposition 2(c), Remark 1 and Remark 2 in Appendix C
(pp. 55-58), the ridge paragraph in Appendix G (p. 105), and the "Rank N-1" paragraph of Section 4 (p. 5).

Numerical checks: `work/math/check_theory.py`, run through `run.slurm` (job 79180; CPU, numpy only). Each result is cited
below as [A]-[G], after the section of the script output that produced it.

## Summary of verdicts

| item | statement | verdict |
|---|---|---|
| 1 | App. C Proposition 1 (any code; fixed-vector proof) | correct with a fixable gap (µ must be the mean of the codes, which the statement does not say) |
| 2a | Proposition 2(c), new wording | correct |
| 2b | Remark 1, rewritten error model | correct (all formulas checked exactly) |
| 2c | Remark 2 (cut plane) | correct with a fixable gap (equal weights are needed but not stated; "the cut one is not" holds for a share of starts, not for every chain; "N <= 8" holds only for 5 <= N <= 8) |
| 3 | App. G ridge paragraph | correct with a fixable gap (the ranking and the shrinkage are exact; the lag is a first-order statement and leaves out the radial contraction) |
| 4 | Section 4, Prop. 1 and "why N-1" | correct with fixable gaps (the shared-map claim cites the wrong proposition and gives a condition that is only sufficient; the proof sketch conflates a vector with an operator; the ridge caveat is missing) |

## 1. Proposition 1 (Appendix C, p. 55)

**Restatement.** Take codes c(x) = µ + c̃(x), x in Z_N, with S = span{c̃(x)}. Let T(h) = h + Δh + b with rank Δ = r and
T(c(x)) = c(x+1) for all x (cyclic). Then:
- r ≥ dim S;
- Ω := (I+Δ)|_S is a linear map S → S with Ωc̃(x) = c̃(x+1);
- Δ⋆ = (Ω−I)P_S, b⋆ = −Δ⋆µ is exact and has rank dim S;
- Ω exists whenever the codes are in general position.

**Proof, step by step.**
1. "Averaging Δc(x) + b = c(x+1) − c(x) over x and using ∑_x c̃(x) = 0 gives Δµ + b = 0". The right-hand side averages to
   zero because the successor is cyclic. The left-hand side becomes Δµ + b **only if (1/N)∑_x c̃(x) = 0, that is, only if µ
   is the mean of the codes**. Correct under that condition.
2. Δc̃(x) = c̃(x+1) − c̃(x), so I+Δ maps every c̃(x) to c̃(x+1) and hence maps S into S. Correct.
3. "If Ωv = v ... then v = (1/N)∑_{t<N} Ω^t v; this average maps every c̃(x) to (1/N)∑_x c̃(x) = 0 and the c̃(x) span S,
   so v = 0." The averaging operator A = (1/N)∑_t Ω^t is zero on a spanning set, so A = 0 on S, and v = Av = 0. Correct.
   This step again uses the centring.
4. Δ|_S = Ω − I is injective on S, so rank Δ ≥ dim S. Correct.
5. Attainment: T(c(x)) = c(x) + (Ω−I)P_S(µ + c̃(x)) − (Ω−I)P_S µ = µ + Ωc̃(x). Correct. The rank is dim S because Ω−I is
   invertible on S.
6. Well-definedness in general position: the only linear relation is ∑ c̃(x) = 0, and the shift preserves it. Correct.

Numerical check [A], random codes with N ∈ {3, 5, 7, 12} and n = N+3:
- Ω is consistent to 1e-14;
- Ω^N = I on S;
- the smallest |eigenvalue − 1| is between 0.52 and 1.73;
- Δ⋆ is exact to 1e-14 and has rank N−1;
- the best affine fit of rank N−2 leaves a residual between 0.56 and 2.7.

**Hypotheses.**
- **Unstated and used.** The statement says "This holds for any code c(x) = µ + c̃(x), not only the ideal one; S is the span
  of the c̃(x)" (p. 55). Nothing says µ is the mean. For the ideal code, Lemma 1(a) supplies ∑ c̃ = 0, but a general code
  needs it as a hypothesis, and without it the bound is false.
  - Counterexample [A2]: N = 3, c(x) = e_x, µ = 0. Then S = R³, but Δ = P − I (P the cyclic permutation) with b = 0 is
    exact and has rank 2 < 3.
  - Fix: "with µ = (1/N)∑_x c(x)". The main text already says "centred states", so the main-text version is fine on this
    point.
- **Stated and used:** the cyclic successor including the wrap pair; the affine form of T; S = span c̃; general position (it
  gives dim S = N−1 and the existence of Ω).
- **Stated but not needed:** P_S being the *orthogonal* projector. Any projector onto S works for attainment; the
  orthogonal one simply gives the minimum-norm Δ⋆. This is harmless.
- **Notation.** Prop. 1 silently redefines S, P_S and Ω, which the Setting defines for the ideal code (direct sum of planes;
  rotation). "on the ideal code it is the rotation of Lemma 1(b)" (p. 55): the rotation is defined in the Setting, while
  Lemma 1(b) only states that Ω−I is invertible. This is cosmetic.

**Does the statement match the proof?** Yes, once µ is the mean: the proof shows exactly the bound, the existence of Ω
given an exact T, and the attainment. The ideal code really is a special case: the new proof no longer uses Lemma 1(b).

**Verdict: correct with a fixable gap** (state µ = mean).

## 2. Proposition 2(c), Remark 1, Remark 2 (Appendix C, pp. 55-58)

### 2a. Proposition 2(c) (p. 55)

New wording, p. 55: "(it keeps one line ℓ of the fundamental, which can be any line of it, and acts there as I + Pℓ(Ω1−I):
the coordinate along ℓ becomes that of the rotated vector and the one along ℓ⊥ is kept; Remark 2)".

- Under the strict condition e1 < ek, the two copies of e1 are the two smallest. Prop. 2(a) then lets every r-dimensional
  U = (other planes) ⊕ ℓ be optimal, with ℓ any line of plane 1.
- The proof of (a) gives P_U = P_ℓ on plane 1. So on µ_w + S the fundamental's coordinates are mapped by
  I + P_ℓ(Ω1 − I) = (I − P_ℓ) + P_ℓΩ1. That is exactly "ℓ-coordinate of the rotated vector, ℓ⊥-coordinate kept".
- The translation of e1 < ek into a1 sin(π/N) < ak sin(πk/N), and a1² sin²(π/N) < 2a²_{N/2} for the Nyquist line, is
  correct.
- The "only if" direction is correct: a strictly smaller ek moves the lost direction out of the fundamental, and a tie
  admits minimizers that keep the whole fundamental.

Numerical check [B]: ideal codes with W = 4 worlds and offsets orthogonal to S, N ∈ {5, 7, 8, 12}, equal amplitudes.
- σ²/(WN) equals the listed e values exactly.
- At r = dim S − 1, U contains every other plane in full and one line of plane 1.
- The fitted action on plane 1 equals I + P_ℓ(Ω1−I) to 1e-15.
- b = −Δµ̄ holds on every world (minimum-norm fit, A = 0).

**Verdict: correct.**

### 2b. Remark 1 (p. 58)

- The exact maps vanish on S⊥, so they carry errors orthogonal to S unchanged. The stated assumption "assume that later
  steps carry an earlier error forward unchanged" is therefore automatic for the operators the remark names, as the remark
  itself says later.
- One-way error B₊∑_{s<t}Ω^s c̃(x0): correct.
- The plane-k partial sums are bounded by a_k/sin(πk/N), and by a_{N/2} on the Nyquist line: correct.
- The error vanishes at multiples of N/gcd(k,N): correct.
- Alternating chains: each pair adds (B₊ + B₋Ω)c̃(x0), so the error is p times that vector after p pairs. It vanishes for
  all x0 iff B₋Ω = −B₊ on S, because the c̃(x0) span S. Correct.
- The first-order relation to ε(h) = B(h − µ_w): the neglected terms are B e_t, so the relative correction is about t‖B‖.
  Correct.
- The minimum-norm minimizer has A = 0, because the two blocks of Δ have orthogonal row spaces. A general minimizer adds
  P_U Aε. Minimizers cannot create off-S error, because their range and bias lie in U ⊆ S. All correct.

Numerical check [D]: N = 7, random amplitudes, B± with range orthogonal to S.
- The one-way error matches the formula to 1e-14.
- The error is 1e-14 at t = N and 2N.
- The largest error norm is 0.54, under the stated bound of 1.11.
- The alternating error equals p(B₊ + B₋Ω)c̃(x0) to 2e-14 over 10 pairs.

The bound ‖B₊‖∑_k a_k/sin(πk/N) is valid. It could be tightened to ‖B₊‖(∑_k a_k²/sin²(πk/N))^{1/2}, because the plane
sums are orthogonal.

**Verdict: correct.**

### 2c. Remark 2 (pp. 56-57)

**The 2×2 matrix and the fixed point.**
- In the orthonormal basis (ℓ, ℓ⊥), oriented as (u1, v1), the matrix ((cos θ1, −sin θ1), (0, 1)) is correct.
- The recursion x_{t+1} = x_t cos θ1 − y0 sin θ1 has fixed point −y0 sin θ1/(1 − cos θ1) = −y0 cot(θ1/2) = −y0 cot(π/N).
- The distance of the fixed point from the centre is |y0|/sin(π/N).

Numerical check [C]: three (ℓ, x0) pairs at N = 12. The limit point and the distance match to 4 decimals, and the largest
distance along the chain equals the limit distance, which supports "up to".

**"outside it when |y0| > a1 sin(π/N)".** This is correct, and in fact holds in both directions (iff).
- Nit: "off the circle" fails in the equality case |y0| = a1 sin(π/N), where the limit lies on the circle.
- Nit: "converges geometrically, with ratio cos θ1": the ratio is negative for N = 3, and for N = 4 the chain arrives in one
  step.

**The score term.** "2λ1⟨P1(h−µ), P1(c(y) − c(y′))⟩": the score difference expands to this because all codes have norm a1 in
the plane. Correct. With several worlds, µ should read µ_w.

**"with equal amplitudes and N = 12 the frozen chain is correct at every step and the cut one is not ... while for N ≤ 8
freezing the fundamental can cost more than cutting it" (p. 57).** Tested [C, F]: ideal code with all harmonics present,
180 lines ℓ, every start, chains of 20N steps.

1. **Equal weights are needed and not stated.**
   - Remark 2 works with "the readout of Proposition 3", whose weights λk are arbitrary.
   - The frozen-chain claim holds for equal weights only, which is the nearest-code readout used in D.10 and the case
     analysed on p. 58.
   - With equal amplitudes, N = 12 and λ1 = 4 (other weights 1), the frozen chain fails at step 4 [C].
   - Add "and equal weights (the nearest-code readout)".
2. **"the cut one is not" is true for the cell, not for every chain.** At N = 12 with equal amplitudes and weights:
   - the frozen chain is correct from every start;
   - the cut chain is correct at every step for 36% of the (ℓ, x0) pairs;
   - every line ℓ has some start that composes, and no line composes from every start;
   - every start with |y0| ≤ a1 sin(π/N) (limit inside or on the circle) composes, against 23% of the others [F].
   
   So the cut fit fails as an operator (R_2N ≈ 0.36), while many individual chains survive. Suggested wording: "the cut chain
   fails from every start whose limit point lies far enough outside the circle (about two thirds of the starts)".
3. **"for N ≤ 8": true only for 5 ≤ N ≤ 8.**
   - For N = 5-8 the frozen chain fails from every start, while the cut chain composes for 13%, 33%, 23% and 25% of the
     (ℓ, x0) pairs.
   - For N = 3 and 4 both fail from every start; for N = 4 this agrees with p. 58.
   - The p. 58 claim (frozen chain never fails for N ≥ 9, fails for every N ≤ 8) is reproduced exactly: 1.00 for N = 9-12
     and 0.00 for N = 3-8.

**"The same holds for whichever two-dimensional plane changes strictly least, with θk in place of θ1".**
- This is correct: the argument of Prop. 2(c) uses only the strict minimum.
- The formulas are written as cot(π/N) and sin(π/N). Substituting θk for θ1 only gives the right result if they are read as
  cot(θ1/2) and sin(θ1/2). Writing them that way would make the substitution literal.
- "a Nyquist line that changes least is dropped whole instead" is correct.

**For reference [C].** With the 14 measured spectra of Table 28 on ideal codes with equal weights, the frozen fundamental at
rank N−3 fails from every start in 13 of 14 cells (Gemma 3 month composes). The cut fundamental at N−2 composes for at most
17% of (ℓ, x0) pairs. The non-monotone pattern is therefore specific to flat spectra, as D.10 says.

**Verdict for 2c: correct with a fixable gap** (weights; scope of "the cut one is not"; N ≤ 8 → 5 ≤ N ≤ 8).

## 3. Appendix G, ridge paragraph (p. 105)

**Ranking.** With X^TX/n = ∑_k v_k P_k on an ideal slot code (v_k = a_k²/d_k):
- B̂ = ∑_k s_k P_k(Ω−I)^T with s_k = v_k/(v_k+λ);
- C^{1/2}B̂ has squared singular values v_k²/(v_k+λ) · 4 sin²(πk/N) = e_k v_k/(v_k+λ), counted d_k times;
- offsets orthogonal to S change nothing, because their cross-covariance with the update is zero.

So "it ranks plane k by e_k v_k/(v_k+λ) instead of e_k" is exact.

Numerical check [E], N = 12, BART-month amplitudes, W = 6:
- the singular values equal the prediction to 4 decimals at λ = 0, 0.001, 0.01 and 0.05;
- at λ = 0.05 plane 3 is dropped before the fundamental, while Prop. 2's order is 1, 3, 2, ...;
- so "the plane given up first can differ from the one Proposition 2 names" is confirmed, and so is "favours planes of large
  amplitude".

**Shrinkage.** The update on a retained plane is s_k(Ω_k − I), so the state map is (1−s_k)I + s_kΩ_k. "shrinks every retained
plane by v_k/(v_k+λ)" is correct if "plane" means the plane's *update*; read literally, it is the state that would be shrunk.
"no ridge fit is exact" is correct for λ > 0. "For λ → 0 this is the reduced-rank regression of Proposition 2, not a
truncation of the singular values of B̂" is correct: it is the minimum-norm (A = 0) minimizer.

**"a chain lags by about (1 − vk/(vk + λ)) sin θk per step in plane k".** The eigenvalues are 1 − s + s e^{±iθ}. To first
order in ε = 1 − s:
- the angle per step is θ − ε sin θ, which is the stated lag;
- the modulus is about 1 − ε(1 − cos θ). That is a **radial contraction the paragraph does not mention**.

How the omission matters:
- For θ_k ≥ π/2 the contraction is at least as large as the lag.
- On the Nyquist line the formula gives zero lag, while the line is multiplied by 1 − 2s_k each step.
- The formula is only first order. Measured at λ = 0.01 [E]:

  | plane | lag | formula | contraction |
  |---|---|---|---|
  | k = 5 | 0.137 | 0.091 | 0.333 |
  | k = 3 | 0.219 | 0.182 | 0.162 |

  At λ = 0.001 the lag matches the formula to 3 decimals.

Because 1 − s_k = λ/(v_k+λ) is largest for the weakest planes, the ridge degrades the weak planes first, not the
fundamental. One consequence for the main text: on an ideal code a rank-(N−1) ridge chain with 1 − s1 = 0.009 already fails
at step 36 = 3N from every start [G]. So the locked composition at 10N implies that the chosen λ is tiny relative to the
weakest v_k, which would make the ridge caveats moot for the slot fits. Reporting λ/v_k would settle this.

**"For fits on all tokens neither statement applies as such."** Fine.

**Verdict: correct with a fixable gap.** The ranking and the shrinkage are exact. The lag needs "to first order in
λ/(v_k+λ)" and the matching contraction, by about (1 − s_k)(1 − cos θ_k) per step.

## 4. Section 4 (p. 5)

**Proposition 1 as stated in the main text.**
- The main text says "centred states", so the gap of item 1 does not arise here. Its statement agrees with the appendix.
- **Ω and the raw planes.** "it advances each harmonic plane k, before orthonormalization, by the angle 2πk/N" is true in the
  coordinates of the raw DFT pair (p_k, q_k) = (∑_x c̃(x)cos θ_k x, ∑_x c̃(x)sin θ_k x), because Ω ĉ_k = e^{iθ_k}ĉ_k.
  - Numerical check [A]: the residual is about 1e-15 for random codes.
  - It is not a Euclidean rotation: in random codes cos(p,q) reaches 0.62 and |q|/|p| reaches 1.7.
  - After Gram-Schmidt, Ω no longer preserves plane 2: 42-58% of Ω applied to the orthonormalized plane 2 lies outside it
    [A].
  - Appendix C proves the claim only for ideal codes. A one-line proof for general codes, and a sentence noting that
    Props. 2-3 (orthogonal, Ω-invariant planes) therefore apply to the orthonormalized measured planes only approximately,
    would close this.
- **The proof sketch.** "a vector of S that Ω fixes equals its average over the cycle, and that average vanishes on every
  c̃(x), which span S, so Ω−I maps S onto itself" (p. 5).
  - "that average" refers to a vector, but what vanishes on every c̃(x) is the averaging *operator* (1/N)∑_t Ω^t.
  - The step "so the fixed vector is 0, Ω−I is injective on S, hence onto" is skipped.
  - The idea is right; the wording conflates the vector and the operator.
- **The shared map.** "Worlds that share c̃ share one exact map when their offset differences are orthogonal to S
  (Proposition 2)" (p. 5).
  - True: Δ⋆ annihilates offset differences orthogonal to S.
  - But Proposition 2 assumes r < dim S and is about rank-limited fits, and the appendix's Proposition 1 does not state the
    multi-world case. The citation should be Prop. 1 plus one added line.
  - The condition is only sufficient. An exact shared map exists iff the span of the offset differences meets S only in 0.
    In [A3], an offset difference with 40% of its norm in S defeats Δ⋆ (error 1.69), yet another rank-dim S map is exact
    (error 1e-14).

**"Why exactly N−1".**
- "On an ideal code, a least-squares fit short of rank keeps the planes in order of their one-step change per dimension
  (Proposition 2)": correct, given a strict gap.
- "at rank N−2 it keeps one line of the plane that changes least": this needs every harmonic present (dim S = N−1), a strict
  minimum, and that plane being two-dimensional. A Nyquist line is dropped whole, as Remark 2 says; the main text omits
  that.
- "pulls that plane's coordinates up to ak/sin(πk/N) from the centre": correct; it matches Remark 2 with θk.
- "With amplitudes decaying as 1/k that plane is a high harmonic of small ak": correct. The least-e plane is k = 3 for N = 7
  and 8, and k = 5 for N = 12 [C].
- **Which 14 combinations.** Table 28 lists 8 encoder-decoder cells, plus Gemma 2, Gemma 3 and Mistral-Small without control
  tokens, each with weekday and month. That makes 14, and matches the parenthesis on p. 5.
- **"it is the fundamental in 14 of the 14".** Recomputed from the printed Table 28 amplitudes, the fundamental is the
  strict minimum of e_k in 14/14, and the least-squares α spans 0.04-0.60 [C]. Both match.
- **"the largest amplitude in 13 of them, one a tie".** It is the largest in 12 cells, plus a tie in Gemma 3 month (0.53 and
  0.53 at two decimals). The one exception is T5Gemma compass8, where the Nyquist line is larger (0.65 against 0.51). The
  sentence is consistent with the table; naming the exception would remove the ambiguity of "13 of them, one a tie".
- **The ridge caveat is missing.** This ranking is the unpenalized e_k. The S-RRR fits are ridge fits, which rank by
  e_k v_k/(v_k+λ) (item 3), and that ranking can move the fundamental later. D.10 (p. 91) carries this caveat ("with the
  ridge of our fits the plane given up first can differ"); the main text does not. Either add it, or report the chosen
  λ/v_k, or report the measured plane ratio ρ_k at rank N−2 of the actual fits.
- **Simulation counts and labels.** "8 of these combinations with the 1/k spectrum and in none with the measured one", "12,
  all but Gemma 3", and "(descriptive, measured after the first simulation missed; Appendix D.10)" agree with D.10 (p. 91:
  "this check is post hoc") and with the ledger CL77 (InvKNtwoAllSeeds = 8, MeasNtwoAnySeed = 0, MeasMatch = 12).
- "fail below N−1 in all of them and compose at N−1 in all but Gemma 3" agrees with p. 91 (18 runs, 16 compose at N−1).

**Verdict: correct with fixable gaps.**

## Ranked problems for the authors

1. **The centring of µ is missing from the general Proposition 1** (p. 55). The statement reads "This holds for any code
   c(x) = µ + c̃(x), not only the ideal one; S is the span of the c̃(x)." The proof uses ∑_x c̃(x) = 0, and without it the
   bound is false: c(x) = e_x with µ = 0 has an exact map of rank 2 < dim S = 3. Add "µ = (1/N)∑_x c(x)".
2. **Remark 2 has three scope problems** (p. 57). The sentence reads "with equal amplitudes and N = 12 the frozen chain is
   correct at every step and the cut one is not, as in the simulation of Appendix D.10, while for N ≤ 8 freezing the
   fundamental can cost more than cutting it."
   - It needs equal weights: with λ1 = 4 the frozen chain fails at step 4.
   - The cut chain composes for 36% of (line, start) pairs, including every start with |y0| ≤ a1 sin(π/N). It fails as a
     cell, not chain by chain.
   - "N ≤ 8" holds only for 5 ≤ N ≤ 8; for N = 3 and 4 both chains always fail.
3. **The ridge lag is first order only and omits the contraction** (p. 105). The sentence reads "a chain lags by about
   (1− vk/(vk + λ)) sin θk per step in plane k". The step map (1 − s_k)I + s_kΩ_k also contracts by about
   (1 − s_k)(1 − cos θ_k) per step. That is the dominant effect for θ_k ≥ π/2 and the only one on the Nyquist line, whose
   factor is 1 − 2s_k. At λ = 0.01 and k = 5: lag 0.137 against the formula's 0.091, contraction 0.333. "shrinks every
   retained plane" should say that the plane's *update* is shrunk.
4. **The shared-map claim cites the wrong proposition and gives only a sufficient condition** (p. 5). The sentence reads
   "Worlds that share c̃ share one exact map when their offset differences are orthogonal to S (Proposition 2)." Proposition 2
   is about r < dim S; the exact multi-world case follows from Prop. 1's Δ⋆ and is stated nowhere in Appendix C. The
   necessary and sufficient condition is that the span of the offset differences meets S only in 0.
5. **The main text applies the unpenalized ranking to ridge fits without the caveat** (p. 5). The passage reads "it is the
   fundamental in 14 of the 14 combinations measured". That ranking is by e_k, while the fits rank by e_k v_k/(v_k+λ). D.10
   carries the caveat; Section 4 does not. Report λ/v_k or the fitted plane ratios at rank N−2.
6. **The main-text proof sketch is loose** (p. 5). The sentence reads "a vector of S that Ω fixes equals its average over the
   cycle, and that average vanishes on every c̃(x), which span S, so Ω−I maps S onto itself". It conflates the averaged
   vector with the averaging operator, and skips "hence v = 0, so Ω−I is injective, hence onto".
7. **The raw-plane claim needs a proof and a qualification** (p. 5). The sentence reads "it advances each harmonic plane k,
   before orthonormalization, by the angle 2πk/N". This is true in the coordinates of the raw DFT pair, but it is not a
   Euclidean rotation, and Appendix C proves it only for ideal codes. Gram-Schmidt destroys the invariance for k ≥ 2.
8. **Missing qualifiers in the rank N−2 sentence** (p. 5). The sentence reads "at rank N−2 it keeps one line of the plane
   that changes least". It needs all harmonics present, a strict minimum, and a two-dimensional plane; a least-changing
   Nyquist line is dropped whole.
9. **Cosmetic.**
   - "on the ideal code it is the rotation of Lemma 1(b)" (p. 55): the rotation is defined in the Setting.
   - Prop. 1 reuses S, P_S and Ω from the Setting without saying they are redefined.
   - "off the circle" (p. 56) is false at |y0| = a1 sin(π/N).
   - "with θk in place of θ1" (p. 57): write the formulas as cot(θ1/2) and sin(θ1/2).
   - "the largest amplitude in 13 of them, one a tie" (p. 5): name the exception, T5Gemma compass8, where the Nyquist line
     is larger.
   - s_k is the one-step change on p. 5 but the distance to the source s_k(t) on p. 107.
