# R7b 复核（LEAD_ROUND24 B82，2026-12-10）

两个冷启动子代理，规程同 R7：只读 B81 编译的 PDF（109 页）、逐页文字、claims.yaml、numbers.tex、predictions_all.json；论断复核另给了 R7 审计中非 SUPPORTED 的 48 行，以及 `git diff lead/round23..lead/round24 -- paper/sections paper/main.tex` 的逐词差异。不读计划、报告、LEAD_ROUND*、DECISIONS；不安装包，不改论文。
Python 只在作业中运行（defq，srun）：数学 79106、79107、79111；论断 1 个读取表 2 符号的作业。报告中没有绝对路径。

## 概要

**论断复核**（全文见 REVIEW_LOG.md 同日条目）
- R7 的 48 行：31 行改为 SUPPORTED，12 行 SCOPE，4 行 STATUS，1 行已删除；原来的 5 行 UNSUPPORTED 中，2 行改为 SUPPORTED，3 行改为 SCOPE。
- 本轮改过或新增的句子 86 句：65 SUPPORTED，17 SCOPE，3 STATUS，1 UNSUPPORTED。
- 合并去重后正文中仍有 94 句：71 SUPPORTED，18 SCOPE，4 STATUS，1 UNSUPPORTED。
- 唯一的 UNSUPPORTED："(from the tenth round on as a tagged commit)"（第 2 节），论文与台账中没有来源。

**数学复核**（下文 Part A 原文）
- 没有不正确的陈述。
- 命题 1 的新证明、附注 2、附录 D 的岭排序：正确，有可修补的缺口。
- 命题 2(c) 正确；附注 1 正确，但措辞有歧义。

## Part A. 数学复核原文（work/math/math.md）

# R7b mathematical re-check (role: math)

Materials used: `paper.pdf` through `text/page_NNN.txt` (pp. 1-8, 54-58, 89-91, 103-104). Locations checked against the page texts:
main-text "Rank N−1" paragraph and Proposition 1 on p. 5 (lines 107-150), "why N−1" discussion pp. 5-6; Appendix C (Setting,
Lemma 1, Propositions 1-3, Remarks 1-2) on pp. 54-58; D.10 flat-spectrum non-monotonicity on p. 90; ridge ordering on p. 104 (Appendix G,
"Closed-form operators"). Quotes below are verbatim from the page texts (pypdf extraction, so math symbols appear as extracted).

## Numerical checks run (all CPU, via `run.slurm`)

| job | script | what | result |
|---|---|---|---|
| 79107 | `work/math/checks.py` (log `work/logs/r7b-79107.out`) | T1-T7 below | all identities hold to 1e-13 or better; the counterexamples behave as stated below |
| 79111 | `work/math/checks2.py` (log `work/logs/r7b-79111.out`) | actual rank-limited minimisers on ideal 1/k codes, by rank | composes at N−3, N−2, N−1 for N = 7, 8, 12 |

- **T1** (main-text Prop. 1, random codes in general position, N = 5, 7, 12, n = 20): Ω built from the codes satisfies Ω c̃(x) = c̃(x+1)
  to 1e-14; the smallest singular value of Ω−I on S is 0.66 / 0.20 / 0.15 (no fixed vector); the cycle average of a random v ∈ S is
  about 1e-15; ∆⋆ = (Ω−I)P_S with b⋆ = −∆⋆µ is exact (residual 1e-14) and has rank N−1; the best centred fit of rank N−2 has residual
  5.4 / 1.8 / 1.2 (no exact step below N−1). Ω maps the raw DFT plane 1 to itself (leak 1e-14), but it is not orthogonal on S
  (‖BᵀΩᵀΩB − I‖ = 2.3 / 39 / 22), and it does **not** map the Gram-Schmidt-orthonormalised plane 2 to itself (relative leak 0.56 / 0.52 / 0.53).
- **T1b**: ideal code with harmonic 2 missing (N = 7): dim S = 4 = rank (Ω−I)P_S. Codes with a repeated state (c(1) = c(3), N = 6):
  no exact affine successor map exists (residual 1.21).
- **T2** (several worlds, shared c̃, N = 7): offset difference orthogonal to S: ∆⋆ exact (1e-15). Difference neither in S nor orthogonal
  to S: ∆⋆ fails (0.30) but an exact map of rank 6 exists (oblique). Two differences, each not in S, whose difference lies in S: no exact
  affine map at any rank (best unrestricted fit residual 0.34). Offsets far outside S, differences in S: no exact map (0.35).
- **T3** (Remark 2, ideal codes, nearest-code readout with equal weights, one-way chains of 2N steps, 36 lines ℓ × all start states):
  fixed point −y₀ cot(π/N) and constant ℓ⊥-coordinate confirmed (error < 1e-12); the cut map is a minimiser (objective equals the
  Ky Fan value to 1e-15). Success rate at rank dim S / dim S−1 (cut) / dim S−2 (frozen):
  N = 12 equal amplitudes 1.00 / 0.36 / 1.00; N = 7 equal 1.00 / 0.23 / 0.00; N = 8 equal 1.00 / 0.25 / 0.00;
  N = 12 with the BART-base month spectrum of Table 27: 1.00 / 0.03 / 0.00; N = 7 with BART-base weekday: 1.00 / 0.05 / 0.00.
  Share of (line, start) pairs whose limit lies *inside* the circle of radius a₁: 0.16-0.29. With a ridge-shrunk cut map (factor 0.9)
  the fixed point is unchanged. The readout identity of Remark 2 holds with µ ≠ 0 (−4.676684 both sides).
  (The 1/k row of that log is not meaningful: there the fundamental is not the plane a minimiser cuts; see checks2.)
- **T4** (Prop. 2(c) "if and only if", 400 random amplitude profiles, N ∈ {5, 6, 7, 8, 12}): the direction lost at r = dim S−1 lies in
  the fundamental exactly when e₁ < e_k for all other k ∈ K, in 400/400.
- **T5** (ridge RRR of Appendix G on ideal slot codes, 5 worlds with offsets orthogonal to S, λ ∈ {0, 0.01, 0.1, 0.5}): the squared
  singular values of C^{1/2}B̂ equal the multiset {e_k v_k/(v_k+λ)} to 1e-14; the fitted update on a retained plane is
  s_k(Ω_k − I) with s_k = v_k/(v_k+λ) (to 1e-15), i.e. retained planes are shrunk, not rotated exactly.
- **T5b**: per-step phase lag of I + s(Ω_k − I) is ≈ (1−s) sin θ_k; for N = 12, s = 0.95 the lag over 2N steps is 0.60 rad, more than
  half the state spacing (0.26 rad); for s = 0.99 it is 0.12 rad.
- **T6** (Table 27 spectra): the fundamental has the smallest e_k in 14/14 measured rows and in 0/3 of the 1/k reference rows (the least
  plane is k = 3, 3, 5 for N = 7, 8, 12); the fundamental is the unique largest amplitude in 12/14 (T5Gemma compass8: a₄ = 0.65 > a₁;
  Gemma 3 month: a₁ = a₂ = 0.53, a tie). Ratio min_{k>1} e_k / e₁ ranges 1.33-3.12. The ridge ranking e_k v_k/(v_k+λ) stops naming the
  fundamental as the plane to drop once λ/v₁ exceeds 0.134 (Mistral weekday†), 0.147 (Mistral month†), 0.164 (BART-base month),
  0.328 (T5Gemma compass8), 0.477 (BART-base weekday); 1.15-39 for the others; never for BART-base hour and compass8.
- **T7** (Remark 1): max over k, x₀, t of |partial sum in plane k| / (a_k / sin(πk/N)) = 1.0000 (bound attained, never exceeded);
  first-order alternating error grows exactly linearly in the number of pairs.
- **checks2** (79111): on ideal 1/k codes the actual minimisers cut or drop a high harmonic (k = 3 for N = 7, 8; k = 5 for N = 12) and
  compose at N−3, N−2 and N−1 (1.00 each), at N−4 only for N = 12.

---

## Item 1. Main-text Proposition 1, its proof, the one-map remark, and the "why exactly N−1" paragraph

**Verdict: correct with a fixable gap** (the proposition and proof are correct; the one-map sentence is incorrect as worded; the
appendix statement no longer matches the main text; one use of Proposition 2 is outside its hypotheses).

**Statement (p. 5).** Let c(x) = µ + c̃(x), x ∈ Z_N, with µ the mean, S = span{c̃(x)}, P_S its orthogonal projector, and Ω: S → S linear
with Ω c̃(x) = c̃(x+1). If T(h) = h + ∆h + b satisfies T(c(x)) = c(x+1) for all x (cyclically), then rank ∆ ≥ dim S (= N−1 in general
position), and ∆⋆ = (Ω−I)P_S, b⋆ = −∆⋆µ attain it.

**Step check.**
- Existence of Ω in general position: the only linear relation among the c̃(x) is Σ_x c̃(x) = 0, which is shift-invariant, so defining Ω
  on the basis c̃(0..N−2) is consistent (Ω c̃(N−1) = −Σ_{x<N−1} c̃(x+1) = c̃(0)). Correct (T1).
- "Averaging the N equations gives ∆µ + b = 0, so ∆ equals Ω− I on S": correct; the c̃(x) span S.
- "a vector of S that Ω fixes equals its own average over the cycle, which is zero": correct, but the reason the average is zero is
  not given. It needs one clause: the averaging operator (1/N)Σ_t Ω^t sends each c̃(x) to the mean of the centred codes, 0, and the
  c̃(x) span S. Then Ω−I is injective on S, maps S into S, hence onto S, and rank ∆ ≥ dim S. Correct (T1: smallest singular value of
  Ω−I on S is 0.15-0.66 on random codes; cycle average ~1e-15).
- Attainment: ∆⋆c(x) + b⋆ = (Ω−I)c̃(x), rank dim S. Correct.
- Observation (not an error): general position is not needed for the bound. If an exact T exists at all, (I+∆) maps S into S and sends
  c̃(x) to c̃(x+1), so Ω exists and the argument goes through; general position is needed only for dim S = N−1 and for an exact T to
  exist. Without it an exact step may not exist at all (T1b: a repeated state).

**Problems.**
1. *The one-map remark is wrong as worded.* p. 5: "One map serves all worlds when their offsets lie outside S (Proposition 2)." What
   matters is the offset **differences**, not the offsets, and "outside S" (not in S) is not enough. Proposition 2 assumes "offsets µw
   whose differences are orthogonal to S" (p. 55) and worlds that share u_k, v_k, a_k. T2 gives the counterexamples: two offset
   differences that are each outside S but differ by a vector in S admit no exact shared affine map at any rank; offsets far outside S
   with differences in S admit none either; a difference that is outside S but not orthogonal to it breaks ∆⋆ = (Ω−I)P_S, although an
   oblique map of the same rank works. The exact condition for some shared exact map is that the worlds share c̃ and the span of the
   offset differences meets S only in 0; for ∆⋆ with the orthogonal P_S it is that the differences be orthogonal to S. (Appendix D.10,
   p. 89, uses the same loose wording, "offsets outside the span".)
2. *Main-text and appendix statements disagree in scope.* The main text states Proposition 1 "for N codes in general position" and cites
   "(Appendix C)", but Appendix C's Proposition 1 (p. 55) is stated in the Setting of an ideal harmonic code with orthonormal planes ("r≥ dim S,
   which is N− 1 when every harmonic is present"), and its proof uses Lemma 1(b) for that code ("by Lemma 1(b), maps S onto S"). The
   general-position statement and its fixed-vector argument appear only in the main text. Fix: state the appendix proposition for an
   arbitrary code with the main-text proof, and keep the ideal code as the special case.
3. *Ω and "harmonic plane k".* p. 5: "it advances harmonic plane k by the angle 2πk/N." For a code in general position this holds for
   the raw DFT planes span(Re ĉ_k, Im ĉ_k), on which Ω is *similar* to a rotation by 2πk/N (an elliptical rotation in the Euclidean
   metric; Ω is not orthogonal on S, T1). It does not hold for the planes the paper uses ("so we orthonormalize them in order of k",
   p. 5): Ω does not map an orthonormalised plane to itself (T1: relative leak about 0.5 on random codes; smaller on the measured codes,
   whose plane cosines are at most 0.45-0.80). The deduction "So an exact step must move every harmonic plane" is unaffected (Ω−I has no
   fixed vector in S), but the sentence should name the raw DFT planes.

**Uses in the "why exactly N−1" paragraph (pp. 5-6).**
- "So an exact step must move every harmonic plane" and "N− 1 is also the dimension of the affine span ... the bound is elementary": within
  Proposition 1. "The bound alone does not force it, since a chain survives an inexact step as long as the readout does": correct, and an
  honest limit on the proposition.
- "Short of rank, a least-squares fit on the slot keeps the planes in order of their one-step change per dimension (Proposition 2); at
  rank N− 2 it keeps one line of the plane that changes least": this is stated about the real slot fits, but Proposition 2 and Remark 2
  hold for an ideal code with orthonormal planes, a centred code shared across worlds, offset differences orthogonal to S and λ = 0. The
  real S-RRR fits are ridge fits with "λ ... chosen per rank on an inner split" (p. 104), their planes are "not exactly orthogonal
  (cosines up to 0.45 ... and 0.80" (p. 5), and on Gemma 3 the offsets inside the span are large (Table 29: 0.26 and 0.44 chords). With
  λ > 0 the ranking is e_k v_k/(v_k+λ) (Item 4), and T6 shows that on three of the fourteen measured spectra it stops naming the
  fundamental once λ/v₁ exceeds 0.13-0.16. The paper does not report the selected λ, so the reader cannot tell whether the real N−2 fits
  cut the fundamental. Fixable: write "on an ideal code" and report λ/v_k for the S-RRR fits at N−2 and N−1 (T5b suggests λ must be tiny
  at N−1 for the chains to compose over 2N steps, which would make the ordering bias negligible there).
- "With amplitudes decaying as 1/k that plane is a high harmonic": correct (T6: k = 3, 3, 5 for N = 7, 8, 12). On ideal 1/k codes the
  actual minimisers then compose at N−2 and N−3 (checks2), consistent with the paper's simulation and with Remark 2's last sentence
  (pull-off factor 1/sin(πk/N) ≈ 1.04 for k = 5, N = 12).
- "which makes the fundamental the plane that changes least in 14 of the 14 combinations (0 under 1/k) and the largest in 13": reproduced
  from Table 27 (T6), with "largest in 13" counting the Gemma 3 month tie a₁ = a₂ = 0.53. The "14" are not the "16 model–domain
  combinations" two sentences earlier (Table 27 has the Mistral rows without control tokens and no Qwen3 rows); the main text should say
  which fourteen.
- "as Proposition 2 predicts for slot fits when the fundamental changes least" (all-token fits) and "as Proposition 3 predicts when the
  fundamental carries most of the readout's distance": correctly hedged as analogies and conditions; Proposition 3(c) needs λ₁δ₁(t) ≥ Λ¬1(t)
  ("most" = at least half), which is what the sentence says.

## Item 2. Remark 2 (a cut plane), p. 56

**Verdict: correct with a fixable gap.**

**Statement.** Under Proposition 2(c)'s condition, at r = dim S−1 every minimiser keeps an arbitrary line ℓ of the fundamental and acts on the
fundamental as I + P_ℓ(Ω₁−I); in (ℓ, ℓ⊥) coordinates [[cos θ₁, −sin θ₁], [0, 1]]; y_t = y₀, x_{t+1} = x_t cos θ₁ − y₀ sin θ₁ → −y₀ cot(π/N);
the limit lies up to a₁/sin(π/N) ≈ a₁N/π from the centre; the fundamental's contribution to a score difference is
2λ₁⟨P₁(h−µ), P₁(c(y)−c(y′))⟩; a cut fundamental can weigh up to 1/sin(π/N) times as much as a frozen one; a chain can fail at dim S−1
and succeed at dim S−2.

**Step check.**
- Action on the fundamental: U = (other planes) ⊕ ℓ and the other planes are orthogonal to plane 1, so P_U(Ω−I) on plane 1 is P_ℓ(Ω₁−I);
  on µ_w + S the bias and the offset terms cancel by Proposition 2(a). Correct. Every line gives a minimiser (Ky Fan tie), verified (T3).
- Matrix: Ω₁ has the same matrix Rot(θ₁) in every positively oriented orthonormal basis, so I + diag(1,0)(Rot−I) = [[cos, −sin],[0,1]].
  Correct.
- Fixed point: x* = −y₀ sin θ₁/(1−cos θ₁) = −y₀ cot(θ₁/2) = −y₀ cot(π/N); ratio cos θ₁ (|cos θ₁| < 1 for N ≥ 3; for N = 4 one step).
  Correct (T3, error < 1e-12). The fixed point does not depend on a ridge shrinkage of the step (T3, factor 0.9), which makes the remark
  more robust than stated.
- Distance |y₀|/sin(π/N) ≤ a₁/sin(π/N); 1/sin(π/N) ≈ N/π (2.31 vs 2.23 at N = 7; 3.86 vs 3.82 at N = 12). Correct.
- Readout identity: correct with µ the chain's own world offset (verified to 6 decimals); "the codes of a plane all have the same norm
  there" is right for the centred codes.
- Conclusion "a chain can fail at rank dim S− 1 where it succeeds at dim S− 2": true on ideal codes. T3, N = 12 equal amplitudes and
  equal weights: 1.00 at dim S−2, 0.36 at dim S−1. So D.10's non-monotonicity (p. 90) is already a property of the ideal code, and
  Remark 2 does account for it.

**Gaps.**
1. "tends to a point up to a1/ sin(π/N)≈ a1N/π from the centre, far outside the circle of radius a1": the limit lies outside the circle only
   when |y₀| > a₁ sin(π/N). When the start code lies near ℓ the chain goes to a point near the centre, inside the circle. This happens for
   16-29% of (line, start) pairs in T3. The conclusion "off the code" holds in both cases; "far outside" does not.
2. The remark supports "can fail" with "the simulation of Appendix D.10 shows this with equal amplitudes at N = 12", which is the
   simulation of non-ideal codes (calibrated departures). An ideal-code check (T3) shows the mechanism directly and should be cited or
   added. The effect also depends on N: with equal amplitudes at N = 7 and 8 the order is reversed (frozen 0.00, cut 0.23 and 0.25),
   because the frozen chain fails for N ≤ 8 (p. 57). "can" is accurate, but neither Remark 2 nor the main text ("at a cost that grows
   with that plane's share of the code", p. 5) should suggest that cutting a plane always costs more than freezing it.
3. "The same holds for whichever two-dimensional plane changes least, with θk in place of θ1": correct (fixed point −y₀ cot(πk/N), factor
   1/sin(πk/N)), but it needs the analogue of Proposition 2(c)'s strict condition for plane k (only the fundamental's case is proved). Adding
   that the factor 1/sin(πk/N) is near 1 for high harmonics would explain directly why 1/k codes compose below N−1 (checks2).
4. Main text p. 5, "at a cost that grows with that plane's share of the code": Remark 2 quantifies the pull-off (|y₀|/sin(πk/N), with
   |y₀| ≤ a_k) and the readout contribution (∝ λ_k), not a "share of the code". The phrase is a heuristic; it should name the quantity.

## Item 3. Proposition 2(c) and Remark 1

**Proposition 2(c), p. 55. Verdict: correct (wording gap).**
- Restatement: for 1 ∈ K, |K| ≥ 2, at r = dim S−1 every minimiser keeps all planes but one direction of the fundamental, the kept line
  arbitrary, iff e₁ < e_k for all other k ∈ K (⇔ a₁ sin(π/N) < a_k sin(πk/N) for 1 < k < N/2, and a₁² sin²(π/N) < 2a²_{N/2} for the Nyquist
  line); then at r = dim S−2 ≥ 1 the fundamental is frozen; equal amplitudes satisfy the condition.
- Proof (iv) checked. ⇐: the two copies of e₁ are the two smallest, so U must contain every other plane and lies in S (tie at the bottom ⇒
  any line). ⇒: a strictly smaller e_k puts the lost direction in plane k; a tie lets some minimiser keep the whole fundamental. The
  inequalities follow from e₁ = 2a₁² sin²(π/N), e_k = 2a_k² sin²(πk/N), e_{N/2} = 4a²_{N/2}; the singular values N e_k in (iii) are right
  (Nyquist: 2a√N, squared 4a²N). dim S−2 ≥ 1 since dim S ≥ 3. Equal amplitudes: sin(π/N) < sin(πk/N) for 1 < k < N/2, and sin² < 2.
  T4: 400/400.
- Gap: "it keeps one line of the fundamental, which can be any line of it, and acts there as a projection of the rotation". The map on the
  fundamental is I + P_ℓ(Ω₁−I): it replaces the ℓ-coordinate by that of the rotated vector and keeps the ℓ⊥-coordinate. "a projection of the
  rotation" can be read as P_ℓΩ₁, which would zero the ℓ⊥-coordinate and is wrong. Use Remark 2's formula.

**Remark 1, p. 58. Verdict: correct (minor ambiguity).**
- Error model: ϵ±(x) = B±c̃(x) with range ⊥ S, evaluated at the exact state, and carried forward unchanged. Under it the formulas are exact
  identities. One-way: B₊Σ_{s<t}Ω^s c̃(x₀); per-plane partial sums ≤ a_k/sin(πk/N) (T7: ratio 1.0000, attained); zero at multiples of
  N/gcd(k,N) in plane k. Alternating: (B₊ + B₋Ω)c̃(x₀) per pair, zero for all x₀ iff B₋Ω = −B₊ on S. Bound ‖B₊‖Σ a_k/sin(πk/N): valid (by the
  triangle inequality; the orthogonality of the planes gives the sharper ‖B₊‖(Σ a_k²/sin²(πk/N))^{1/2}).
- Carry-forward claims: exact operators vanish on S⊥ (correct); a minimiser with A = 0 does too; a general minimiser adds ∆ϵ = P_U Aϵ (since
  ϵ ⊥ S). Correct. "Minimizers cannot themselves create errors B±, since their range lies in S": correct (the bias −∆µ̄ is also in U).
- Ambiguity: "evaluating each new error at the exact state ... neglects terms of order ‖B±‖‖ϵ‖". If the error depends only on the centred
  code, as defined, nothing is neglected (an error ⊥ S does not change the S-component). The neglected term B±ϵ appears only if the real
  error map acts on the whole latent, ϵ(h) = B±(h − µ_w). Say so. "valid while t‖B±‖≪ 1" is the right order for the cumulative neglect in
  both chain types.

## Item 4. Ridge ordering e_k v_k/(v_k+λ), p. 104

**Verdict: correct with a fixable gap.**

**Statement.** With C = XᵀX/n + λI, B̂ = C⁻¹XᵀY/n and B̂_r = B̂V_rV_rᵀ (V_r the top-r right singular vectors of C^{1/2}B̂), the fit ranks
plane k by e_k v_k/(v_k+λ), v_k the input variance per dimension.

**Check.** The procedure is the standard penalised reduced-rank regression (the right singular vectors of C^{1/2}B̂ are those of the
augmented design [X; √(nλ) I]B̂). On the ideal slot code with offsets orthogonal to S, C and B̂ are block-diagonal in the planes, isotropic
within each plane, with v_k = a_k²/d_k and B̂ on plane k equal to (v_k/(v_k+λ))(Ω_k−I)ᵀ; the squared singular values of C^{1/2}B̂ are then
4 sin²(πk/N) v_k²/(v_k+λ) = e_k v_k/(v_k+λ), for the Nyquist line too. Confirmed to 1e-14 (T5). λ → 0 gives the minimum-norm minimiser
(A = 0) of Proposition 2, and "favours planes of large amplitude" and "a bias against the locked test" are right in direction: the ridge
protects the large-amplitude fundamental, against the prediction that it is given up first.

**Gaps.**
1. *Hypotheses unstated, and attached to the wrong fit.* The formula needs the ideal-code setting (orthonormal planes, isotropic within a
   plane, offset differences ⊥ S, slot only). The sentence sits in the paragraph on RRR-r "over all tokens", where the planes are not
   eigen-directions of C and the formula does not apply as written. Write "on the ideal slot code of Proposition 2".
2. *Shrinkage omitted.* With λ > 0 each retained plane's update is s_k(Ω_k−I), s_k = v_k/(v_k+λ) (T5), so no ridge fit is exact at any
   rank and Proposition 2(b)'s "rotates these planes exactly" fails. The per-step phase lag is ≈ (1−s_k) sin θ_k (T5b), so for a chain to
   compose over 2N steps λ must be small compared with v_k (for N = 12, s = 0.95 already lags 0.60 rad over 2N steps against a half-spacing of
   0.26 rad). This should be stated: it bounds λ at ranks where the S-RRR fits compose, and it makes the ordering bias small there.
3. *λ not reported.* T6: with the measured spectra, the ridge ranking names a plane other than the fundamental once λ/v₁ exceeds 0.134
   (Mistral weekday), 0.147 (Mistral month) or 0.164 (BART-base month). Whether the real N−2 fits cut the fundamental, which is the premise
   of the main-text explanation, therefore depends on the selected λ per rank. Report λ/v_k (or s_k) for S-RRR at N−2 and N−1.

---

## Ranked problems that still need the authors' attention

1. **p. 5**, "One map serves all worlds when their offsets lie outside S (Proposition 2)." Incorrect as worded. The condition is on offset
   *differences*, and "outside S" does not suffice (T2: differences each outside S whose difference lies in S admit no exact shared map at any
   rank). State it as: the worlds share the centred code and the offset differences are orthogonal to S (for ∆⋆), or more generally span a
   subspace meeting S only in 0. Same wording on p. 89, "offsets outside the span".
2. **p. 5 vs p. 55.** The main text states Proposition 1 "for N codes in general position" and cites "(Appendix C)". Appendix C's Proposition 1
   is for the ideal harmonic code ("which is N− 1 when every harmonic is present") and its proof uses Lemma 1(b) ("by Lemma 1(b), maps S
   onto S"). Restate and prove the appendix version for arbitrary codes (the main-text fixed-vector argument), with the ideal code as a case.
3. **p. 5**, "Short of rank, a least-squares fit on the slot keeps the planes in order of their one-step change per dimension (Proposition
   2); at rank N− 2 it keeps one line of the plane that changes least". This is stated about the real fits, which are ridge fits with "λ ...
   chosen per rank" (p. 104), on non-orthogonal planes. Proposition 2 and Remark 2 assume the ideal code and λ = 0. Qualify ("on an ideal
   code") and report the selected λ/v_k: with the measured spectra the ridge ranking stops naming the fundamental at λ/v₁ ≈ 0.13-0.16 in three
   combinations (T6).
4. **p. 104**, "With λ > 0 it ranks plane k by ekvk/(vk + λ) instead of ek, where vk is the plane's input variance per dimension". This is
   correct only on the ideal slot code (it is placed in the all-token RRR paragraph). It also omits that every retained plane is shrunk by
   v_k/(v_k+λ), so no ridge fit is exact and the chain lags ≈ (1−s_k) sin θ_k per step (T5, T5b).
5. **p. 5**, "it advances harmonic plane k by the angle 2πk/N". True for the raw DFT planes (as a rotation up to similarity, not an orthogonal
   one), not for the planes after "we orthonormalize them in order of k". Ω does not preserve the orthonormalised planes (T1).
6. **p. 56**, "tends to a point up to a1/ sin(π/N)≈ a1N/π from the centre, far outside the circle of radius a1". The limit is outside the
   circle only when |y₀| > a₁ sin(π/N); for 16-29% of (line, start) pairs it is inside, near the centre (T3). "off the code" is right; "far
   outside" is not in general.
7. **p. 56**, "the simulation of Appendix D.10 shows this with equal amplitudes at N = 12". Better to cite an ideal-code check: on the ideal
   code the frozen rank composes (1.00) and the cut rank does not (0.36) (T3). Note that the order reverses for N ≤ 8 (frozen 0.00, cut
   0.23-0.25). Also "The same holds for whichever two-dimensional plane changes least" needs the strict-minimum condition of Proposition 2(c)
   for that plane.
8. **p. 55**, Proposition 2(c), "and acts there as a projection of the rotation". The action is I + P_ℓ(Ω₁−I) (new ℓ-coordinate = that of the
   rotated vector, ℓ⊥-coordinate kept), not P_ℓΩ₁. Reword.
9. **p. 5**, proof, "a vector of S that Ω fixes equals its own average over the cycle, which is zero". Add why the average is zero: the
   operator (1/N)Σ_t Ω^t annihilates every c̃(x), and these span S.
10. **p. 58**, Remark 1, "neglects terms of order ‖B±‖‖ ϵ‖". Under the stated model, errors that depend only on the centred code, nothing is
    neglected. The neglected term exists if the error map acts on the whole latent; define ϵ(h) = B±(h − µ_w) explicitly.
11. **pp. 5-6**, "fail one rank below in all 16 model–domain combinations" followed by "the fundamental the plane that changes least in 14
    of the 14 combinations ... and the largest in 13". Say which fourteen (Table 27: Mistral without control tokens, no Qwen3), and that
    "13" counts the Gemma 3 month tie a₁ = a₂ = 0.53.
12. **p. 5**, "at a cost that grows with that plane's share of the code". Name the quantity Remark 2 actually bounds: the pull-off
    |y₀|/sin(πk/N) with |y₀| ≤ a_k, weighted by λ_k in the readout.

## Part B. 论断复核

原文追加在 REVIEW_LOG.md 的"2026-12-10，R7b 复核（LEAD_ROUND24 B82）"条目中。
