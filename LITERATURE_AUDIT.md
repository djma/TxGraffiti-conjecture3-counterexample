# Literature and status audit

Audit date: 23 July 2026.

## Provenance of the conjecture

- Caro, Davila, and Pepper, [*New Results Relating Independence and Matchings*](https://www.dmgt.uz.zgora.pl/publish/pdf.php?doi=2317), Discussiones Mathematicae Graph Theory 42 (2022), 921–935, states on p. 933:

  > Conjecture 15 (TxGraffiti 2019). If G is an r-regular graph with r > 0, then i(G) ≤ μ*(G).

  DOI: [10.7151/dmgt.2317](https://doi.org/10.7151/dmgt.2317). Preprint: [arXiv:1909.09093](https://arxiv.org/abs/1909.09093).

- Davila, Brimkov, and Pepper, [*In Reverie Together: Ten Years of Mathematical Discovery with a Machine Collaborator*](https://arxiv.org/html/2507.17780#S2.SS3), arXiv:2507.17780v1 (2025), restates the inequality as Conjecture 3, labels it “Open Since 2020,” and says the remaining open case is regular degree at least 3.

- A [live secondary open-problem page](https://www.emergentmind.com/open-problems/independent-domination-vs-minimum-maximal-matching-in-regular-graphs), crawled in July 2026, also still listed the conjecture as open. This is corroboration, not primary authority.

The numbering differs across versions: Conjecture 15 in the published 2022 paper and Conjecture 3 in the 2025 open-problems paper are the same statement.

## Targeted searches

Searches covered exact phrases and notation variants involving:

- “Conjecture 15,” “Conjecture 3,” and TxGraffiti;
- independent domination, minimum maximal matching, edge domination, saturation number, μ*, and γe;
- i(G) ≤ μ*(G), i(G) > μ*(G), regular graph, cubic graph, counterexample, disproof, and resolution;
- title, DOI, citation, order-50, and values 16 versus 15 variants;
- web-, arXiv-, and journal-indexed results through the audit date.

No prior proof, disproof, or counterexample to the exact statement was located.

## Adjacent literature checked

- Baste, Fürst, Henning, Mohr, and Rautenbach, [*Domination versus edge domination*](https://doi.org/10.1016/j.dam.2020.05.030), Discrete Applied Mathematics 285 (2020), concerns γ(G) ≤ γe(G), not independent domination i(G), and therefore does not resolve this conjecture.
- [*Minimum Maximal Matchings in Cubic Graphs*](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v29i2p36/pdf), Electronic Journal of Combinatorics 29(2) (2022), gives bounds on the minimum maximal matching number, not this comparison.
- Zverovich, [*Satgraphs and independent domination. Part 1*](https://doi.org/10.1016/j.tcs.2005.08.038), Theoretical Computer Science 352 (2006), uses a related literal-pair/clause-incidence representation.
- Ahadi and Dehghan, [*(2/2/3)-SAT problem and its applications in dominating set problems*](https://arxiv.org/abs/1605.01319), DMTCS 21(4) (2019), uses twice-positive/twice-negative formulas in regular independent-domination reductions. Its gadgets and target problem differ from the 50-vertex construction here.

The SAT-graph representation idea is therefore not claimed as new. The apparently new contribution is this explicit graph and its use to refute the TxGraffiti inequality.

As a current-search sanity check, the search did surface a 2026 disproof of the *different* TxGraffiti harmonic-index conjecture: Türker Bıyıkoğlu, [MATCH Commun. Math. Comput. Chem. 96(3), 1097–1099](https://match.pmf.kg.ac.rs/electronic_versions/Match96/n3/match96n3_1097-1099.pdf). No analogous resolution surfaced for independent domination versus minimum maximal matching.

## Priority conclusion

The best-supported wording is:

> We found an apparently new explicit counterexample; no prior resolution was located after targeted searches through 23 July 2026.

Search absence is not proof of priority. An unindexed preprint, thesis, talk, private communication, graph-database entry, or unpublished computation may exist. Contacting the conjecture’s authors and obtaining expert review are recommended before making an unconditional priority claim.
