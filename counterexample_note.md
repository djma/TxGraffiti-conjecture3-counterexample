# A 50-vertex cubic counterexample to a TxGraffiti conjecture

**Status:** computationally rigorous draft, 23 July 2026. Not yet peer reviewed.  
**Discovery and verification:** OpenAI GPT-5.6 Sol in Codex; human attribution to be added after review.

## Abstract

Caro, Davila, and Pepper recorded the following TxGraffiti conjecture in 2019/2022: if $G$ is an $r$-regular graph with $r>0$, then its independent domination number $i(G)$ is at most the minimum cardinality $\mu^*(G)=\gamma_e(G)$ of a maximal matching. Davila, Brimkov, and Pepper highlighted the $r\ge 3$ case as still open in 2025. We give an explicit connected cubic graph $G$ on 50 vertices for which

$$
\gamma_e(G)=15<16=i(G).
$$

The upper and lower bounds for $\gamma_e$ have a short hand proof. The equality $i(G)=16$ consists of an explicit independent dominating set of size 16 and a formula-specific finite lemma checked over all $3^{15}=14{,}348{,}907$ partial assignments. The accompanying bundle includes a dependency-free C++ verifier, a second built-in-only Python verifier, an independent SciPy/HiGHS optimization and $2^{20}$-subset audit, and a direct CNF/LRAT certificate for the nonexistence of an independent dominating set of size at most 15.

## 1. The conjecture

All graphs here are finite, simple, and undirected. An **independent dominating set** is an independent set that dominates every vertex, equivalently a maximal independent set. Its minimum cardinality is $i(G)$. A **minimum maximal matching** has cardinality $\mu^*(G)$, also called the edge domination number $\gamma_e(G)$.

The conjecture appears as Conjecture 15 in Caro--Davila--Pepper (2022), and as Conjecture 3 in Davila--Brimkov--Pepper (2025):

> If $G$ is an $r$-regular graph with $r>0$, then $i(G)\leq\mu^*(G)$.

The graph below is connected and 3-regular, so it disproves both the original statement and the version restricted to the open case $r\geq3$.

## 2. Construction

Consider variables $x_1,\ldots,x_{15}$ and the following 20 clauses. A bar denotes negation.

$$
\begin{array}{ll}
C_1=(x_1,x_9,\bar x_{11}), & C_2=(\bar x_4,\bar x_{10},\bar x_{13}),\\
C_3=(x_1,\bar x_9,\bar x_{14}), & C_4=(x_2,x_6,x_{14}),\\
C_5=(\bar x_5,\bar x_6,x_{15}), & C_6=(x_2,\bar x_3,x_{15}),\\
C_7=(x_3,x_5,\bar x_9), & C_8=(\bar x_6,\bar x_{12},\bar x_{15}),\\
C_9=(\bar x_1,x_5,\bar x_{11}), & C_{10}=(x_4,\bar x_7,\bar x_{15}),\\
C_{11}=(\bar x_2,x_8,\bar x_{12}), & C_{12}=(x_3,x_9,x_{11}),\\
C_{13}=(\bar x_4,\bar x_8,x_{10}), & C_{14}=(x_7,\bar x_8,x_{13}),\\
C_{15}=(x_4,x_7,\bar x_{13}), & C_{16}=(\bar x_2,\bar x_7,x_{14}),\\
C_{17}=(\bar x_3,x_{11},\bar x_{14}), & C_{18}=(x_8,x_{10},x_{12}),\\
C_{19}=(\bar x_{10},x_{12},x_{13}), & C_{20}=(\bar x_1,\bar x_5,x_6).
\end{array}
$$

Each of the 30 signed literals occurs exactly twice.

Define $G$ as follows.

- For each $j\in\{1,\ldots,15\}$, create literal vertices $v_j^-$ and $v_j^+$, representing $\bar x_j$ and $x_j$, and add the edge $v_j^-v_j^+$.
- For each $a\in\{1,\ldots,20\}$, create a clause vertex $c_a$.
- Join $c_a$ to the three literal vertices appearing in $C_a$. There are no other edges.

Thus $G$ has $30+20=50$ vertices and $15+3\cdot20=75$ edges. Every literal vertex has its pair edge and two clause incidences, while every clause vertex has three incidences. Hence $G$ is cubic.

For the machine-readable labeling, $v_j^-$ has ID $2(j-1)$, $v_j^+$ has ID $2(j-1)+1$, and $c_a$ has ID $29+a$. The complete edge list is in **counterexample.json**.

The graph is connected. One quick check is to contract every pair edge $v_j^-v_j^+$. In the resulting variable--clause incidence graph, the clauses

$$
C_1,C_3,C_{12},C_7,C_{20},C_4,C_5,C_8,C_{11},C_{18},C_{19},C_2,C_{15}
$$

successively introduce all 15 variables into one component; every remaining clause is incident with that component. Undoing the contractions preserves connectivity.

### Motivation for the construction

In a cubic graph, one matching edge can dominate at most five edges. A 75-edge graph with a maximal matching of 15 edges therefore forces the edge-domination lower bound to be tight. The 15 literal-pair edges provide that matching, while 20 independent degree-three clause vertices fill the unmatched side. Requiring each signed literal to occur twice makes the graph cubic. The remaining task is to choose the clauses so that every independent dominating set needs more than 15 vertices.

## 3. The edge domination number

**Proposition 1.** $\gamma_e(G)=15$.

**Proof.** Let

$$
M=\{v_j^-v_j^+:1\leq j\leq15\}.
$$

The only vertices unmatched by $M$ are the 20 clause vertices, and they form an independent set. Therefore $M$ is maximal and $\gamma_e(G)\leq15$.

Conversely, every maximal matching is an edge-dominating set. In a cubic graph an edge and all edges adjacent to it form a set of at most

$$
1+2(3-1)=5
$$

edges. Since $G$ has 75 edges, every edge-dominating set, and hence every maximal matching, has at least $75/5=15$ edges. Thus $\gamma_e(G)=15$. $\square$

## 4. The independent domination number

### 4.1 A size-16 witness

The following set is independent and dominating:

$$
\begin{split}
D_0=\{&v_1^-,v_2^-,v_3^+,v_4^+,v_5^-,v_7^+,v_8^+,\\
&c_1,c_2,c_3,c_4,c_6,c_8,c_{13},c_{17},c_{19}\}.
\end{split}
$$

In the numeric labeling this is

$$
\{0,2,5,7,8,13,15,30,31,32,33,35,37,42,46,48\}.
$$

Direct inspection, or either supplied verifier, checks independence and domination. Hence $i(G)\leq16$.

### 4.2 The finite lemma

A partial assignment $\alpha\in\{*,0,1\}^{15}$ leaves some variables unassigned; let $U(\alpha)$ be that set. Let $T(\alpha)$ be the set of clauses not already satisfied by an assigned literal. Call $\alpha$ **bilateral** if, for every $x_j\in U(\alpha)$, both $x_j$ and $\bar x_j$ occur among the clauses in $T(\alpha)$.

**Lemma 2 (formula-specific finite lemma).** Every bilateral partial assignment satisfies

$$
|T(\alpha)|\geq |U(\alpha)|+1.
$$

This lemma is an exact finite statement about the 20 displayed clauses. The dependency-free verifier enumerates each of the $3^{15}$ partial assignments exactly once, forms $T(\alpha)$, tests bilaterality using integer bit masks, and checks the inequality. Of the 14,348,907 assignments, 939,975 are bilateral. The minimum of $|T|-|U|$ is 1. Broken down by $t=|U|$:

| $t$ | bilateral assignments | minimum $|T|$ |
|---:|---:|---:|
| 0 | 32,768 | 1 |
| 1 | 68,864 | 2 |
| 2 | 105,066 | 3 |
| 3 | 131,296 | 4 |
| 4 | 141,302 | 5 |
| 5 | 134,321 | 6 |
| 6 | 114,282 | 7 |
| 7 | 87,592 | 8 |
| 8 | 60,260 | 9 |
| 9 | 36,402 | 10 |
| 10 | 18,335 | 11 |
| 11 | 7,151 | 12 |
| 12 | 1,967 | 14 |
| 13 | 338 | 16 |
| 14 | 30 | 18 |
| 15 | 1 | 20 |

The complete source is **verify_counterexample.cpp**; **verify_bilateral_deficiency.py** is a separately written built-in-only implementation, and **bilateral_deficiency.json** records its full histogram.

### 4.3 Reduction from independent domination to the lemma

**Proposition 3.** $i(G)\geq16$.

**Proof.** Let $D$ be any independent dominating set. Since $v_j^-$ and $v_j^+$ are adjacent, $D$ contains at most one literal vertex for each variable. Define a partial assignment $\alpha$ by assigning $x_j=0$ if $v_j^-\in D$, assigning $x_j=1$ if $v_j^+\in D$, and leaving $x_j$ unassigned if neither literal vertex belongs to $D$. Let $U=U(\alpha)$.

Exactly $15-|U|$ literal vertices belong to $D$. Moreover, a clause vertex $c_a$ belongs to $D$ if and only if no selected literal occurs in $C_a$:

- if a selected literal occurs in $C_a$, independence excludes $c_a$ from $D$;
- if none occurs and $c_a\notin D$, then $c_a$ has no neighbor in $D$, contradicting domination.

Consequently, the clause vertices in $D$ are exactly those indexed by $T(\alpha)$.

For each $x_j\in U$, neither $v_j^-$ nor $v_j^+$ is selected. Their pair edge cannot dominate either endpoint from $D$, so domination forces a selected clause neighbor of $v_j^-$ and a selected clause neighbor of $v_j^+$. Hence both signed literals occur in $T(\alpha)$, and $\alpha$ is bilateral. Lemma 2 now gives

$$
|D|=(15-|U|)+|T(\alpha)|\geq(15-|U|)+(|U|+1)=16.
$$

Thus $i(G)\geq16$. $\square$

Combining the size-16 witness with Proposition 3 gives $i(G)=16$.

## 5. Independent verification

The result was checked along four substantially different paths.

1. **Standalone exhaustive verifier.** A C++20 program with no external libraries constructs the graph from the 20 clauses, checks simplicity, cubicity, connectivity, the 15-edge maximal matching, and the 16-vertex witness, then checks all $3^{15}$ partial assignments. It reports zero forbidden witnesses.
2. **Independent raw-edge audit.** A separate Python program parses the JSON edge list, reconstructs all adjacencies, confirms 50 vertices, 75 distinct edges, degree sequence $3^{50}$, and connectivity. SciPy 1.15.2 with HiGHS 1.8.0 solves the standard binary independent-domination MILP to optimum 16 and returns a different 16-vertex witness.
3. **Different exact enumeration.** The same independent audit examines all $2^{20}=1{,}048{,}576$ possible sets of selected clause vertices and 377,947 residual assignment trials. It finds no independent dominating set of size at most 15.
4. **Direct SAT certificate.** The raw graph is encoded as an 850-variable, 1,695-clause CNF asserting an independent dominating set of size at most 15. CaDiCaL 3.0.1 returns UNSAT and generates the supplied LRAT trace. A separate built-in-only checker verifies all 68,963 ordered-RUP additions and derives the empty clause. The uncompressed CNF and trace have SHA-256 digests

       62f4846e7158241a0ee65e845c032466fad0399b1c8b90c23806d3e09199a107  ids_le15.cnf
       2e3c7ae3f9aa71ae911495c54cb4f1f2119ea3e82c005a53f5bcc5acec74e446  ids_le15.lrat

The canonical graph JSON has SHA-256 digest

    9942c669906060093925b23388043f59617269c59f9a78d382cf1dc65f4015c3  counterexample.json

Unsatisfiability of the displayed 15-variable formula *alone* would not prove Proposition 3, because an independent dominating set may mix literal and clause vertices. The bilateral finite lemma, the independent $2^{20}$ audit, and the direct graph CNF all account for such mixed sets.

## 6. Status and priority caveat

A targeted search through 23 July 2026 found no prior proof, disproof, or counterexample to this exact conjecture. The 2025 open-problems paper calls it open, and a live secondary tracker crawled in July 2026 still does so. Closely related SAT graph representations occur in earlier work, including Zverovich (2006) and Ahadi--Dehghan (2019); the literal-pair/clause-incidence idea is therefore not claimed as new. The apparent novelty is this explicit instance and its application to $i(G)\leq\mu^*(G)$.

Absence from targeted web, arXiv, and journal-index searches is not proof of priority. An unindexed preprint, thesis, talk, private communication, or unpublished computation may exist. The appropriate public wording before expert confirmation is:

> We found an apparently new explicit counterexample; no prior resolution was located after targeted searches through 23 July 2026.

The next step should be independent review by graph theorists and contact with the conjecture's authors before making an unconditional priority claim.

## References

1. Y. Caro, R. Davila, and R. Pepper, *New Results Relating Independence and Matchings*, Discussiones Mathematicae Graph Theory **42** (2022), 921--935. [doi:10.7151/dmgt.2317](https://doi.org/10.7151/dmgt.2317); [arXiv:1909.09093](https://arxiv.org/abs/1909.09093). Conjecture 15 appears on p. 933.
2. R. Davila, B. Brimkov, and R. Pepper, *In Reverie Together: Ten Years of Mathematical Discovery with a Machine Collaborator*, arXiv:2507.17780 (2025), Section 2.3. [HTML](https://arxiv.org/html/2507.17780#S2.SS3).
3. A. Ahadi and A. Dehghan, *(2/2/3)-SAT problem and its applications in dominating set problems*, Discrete Mathematics & Theoretical Computer Science **21**(4) (2019). [arXiv:1605.01319](https://arxiv.org/abs/1605.01319).
4. I. E. Zverovich, *Satgraphs and independent domination. Part 1*, Theoretical Computer Science **352** (2006), 47--56. [doi:10.1016/j.tcs.2005.08.038](https://doi.org/10.1016/j.tcs.2005.08.038).

## AI disclosure

The candidate, proof reduction, exhaustive verifiers, independent audits, and this draft were produced in an OpenAI Codex session using GPT-5.6 Sol. Multiple independent agent contexts audited the construction and specifically searched for proof shortcuts that might be invalid. One such shortcut--trying to derive the needed partial-assignment inequality from formula unsatisfiability alone--was rejected; it is not used here. No human expert or journal referee has yet certified the result.
