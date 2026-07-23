// Independent, exhaustive verifier for the 50-vertex TxGraffiti counterexample.
//
// It uses no SAT/SMT library.  The 3^15 partial assignments encode every
// possible choice of at most one literal from each matched pair.  See the
// accompanying proof for why the two tested conditions are equivalent to an
// independent dominating set of size at most 15.

#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <queue>
#include <set>
#include <utility>
#include <vector>

using Mask = std::uint32_t;

struct Clause {
  Mask negative = 0;
  Mask positive = 0;
};

int main() {
  constexpr int k = 15;
  constexpr int m = 20;
  constexpr int n = 2 * k + m;
  constexpr Mask all = (Mask{1} << k) - 1;

  // A positive integer j denotes x_(j-1), and -j denotes not-x_(j-1).
  constexpr int raw[m][3] = {
      {1, 9, -11},    {-4, -10, -13}, {1, -9, -14},   {2, 6, 14},
      {-5, -6, 15},   {2, -3, 15},    {3, 5, -9},     {-6, -12, -15},
      {-1, 5, -11},   {4, -7, -15},   {-2, 8, -12},   {3, 9, 11},
      {-4, -8, 10},   {7, -8, 13},    {4, 7, -13},    {-2, -7, 14},
      {-3, 11, -14},  {8, 10, 12},    {-10, 12, 13},  {-1, -5, 6},
  };

  std::array<Clause, m> clauses{};
  std::array<int, 2 * k> occurrences{};
  for (int a = 0; a < m; ++a) {
    Mask variables = 0;
    for (int p = 0; p < 3; ++p) {
      const int literal = raw[a][p];
      const int v = std::abs(literal) - 1;
      const bool positive = literal > 0;
      if (v < 0 || v >= k || (variables & (Mask{1} << v))) {
        std::cerr << "malformed clause " << a << '\n';
        return 2;
      }
      variables |= Mask{1} << v;
      (positive ? clauses[a].positive : clauses[a].negative) |= Mask{1} << v;
      ++occurrences[2 * v + (positive ? 1 : 0)];
    }
  }
  if (!std::all_of(occurrences.begin(), occurrences.end(), [](int d) { return d == 2; })) {
    std::cerr << "the formula is not (2,2)-regular\n";
    return 2;
  }

  // Construct the graph directly and check simplicity, cubicity, connectivity,
  // the advertised maximal matching, and the size-16 upper-bound witness.
  std::set<std::pair<int, int>> edge_set;
  auto add_edge = [&](int u, int v) {
    if (u > v) std::swap(u, v);
    if (u == v || !edge_set.emplace(u, v).second) {
      std::cerr << "loop or duplicate edge\n";
      std::exit(2);
    }
  };
  for (int v = 0; v < k; ++v) add_edge(2 * v, 2 * v + 1);
  for (int a = 0; a < m; ++a) {
    for (int p = 0; p < 3; ++p) {
      const int literal = raw[a][p];
      const int v = std::abs(literal) - 1;
      const int sign = literal > 0 ? 1 : 0;
      add_edge(2 * v + sign, 2 * k + a);
    }
  }
  std::array<std::vector<int>, n> adj;
  for (auto [u, v] : edge_set) {
    adj[u].push_back(v);
    adj[v].push_back(u);
  }
  if (edge_set.size() != 75 ||
      !std::all_of(adj.begin(), adj.end(), [](const auto& xs) { return xs.size() == 3; })) {
    std::cerr << "graph is not cubic with 75 edges\n";
    return 2;
  }
  std::array<bool, n> seen{};
  std::queue<int> bfs;
  seen[0] = true;
  bfs.push(0);
  while (!bfs.empty()) {
    int u = bfs.front();
    bfs.pop();
    for (int v : adj[u]) {
      if (!seen[v]) {
        seen[v] = true;
        bfs.push(v);
      }
    }
  }
  if (!std::all_of(seen.begin(), seen.end(), [](bool x) { return x; })) {
    std::cerr << "graph is disconnected\n";
    return 2;
  }
  // The 15 pair edges are a matching; the remaining 20 vertices are independent,
  // so it is maximal.  The line-graph edge bound 75/5 proves no smaller maximal
  // matching exists in a cubic graph.
  for (int a = 0; a < m; ++a) {
    for (int b = a + 1; b < m; ++b) {
      if (edge_set.contains({2 * k + a, 2 * k + b})) {
        std::cerr << "the advertised matching is not maximal\n";
        return 2;
      }
    }
  }

  constexpr int witness_raw[16] = {0, 2, 5, 7, 8, 13, 15, 30,
                                   31, 32, 33, 35, 37, 42, 46, 48};
  std::array<bool, n> in_witness{};
  for (int v : witness_raw) in_witness[v] = true;
  for (auto [u, v] : edge_set) {
    if (in_witness[u] && in_witness[v]) {
      std::cerr << "size-16 witness is not independent\n";
      return 2;
    }
  }
  for (int v = 0; v < n; ++v) {
    bool dominated = in_witness[v];
    for (int u : adj[v]) dominated = dominated || in_witness[u];
    if (!dominated) {
      std::cerr << "size-16 witness fails to dominate vertex " << v << '\n';
      return 2;
    }
  }

  std::array<std::uint64_t, k + 1> total{}, cover_complete{}, small_unhit{}, violations{};
  std::array<int, k + 1> minimum_unhit{};
  minimum_unhit.fill(std::numeric_limits<int>::max());

  // U is the set of variables for which neither literal vertex is chosen.
  // P ranges over the positively chosen variables outside U; N is the rest.
  for (Mask U = 0; U <= all; ++U) {
    const Mask assigned = all ^ U;
    const int t = std::popcount(U);
    for (Mask P = assigned;; P = (P - 1) & assigned) {
      const Mask N = assigned ^ P;
      ++total[t];
      int unhit = 0;
      Mask negative_covered = 0;
      Mask positive_covered = 0;
      for (const Clause& clause : clauses) {
        if ((clause.positive & P) == 0 && (clause.negative & N) == 0) {
          ++unhit;
          negative_covered |= clause.negative;
          positive_covered |= clause.positive;
        }
      }
      if (unhit <= t) ++small_unhit[t];
      const bool covers_both = (negative_covered & U) == U && (positive_covered & U) == U;
      if (covers_both) {
        ++cover_complete[t];
        minimum_unhit[t] = std::min(minimum_unhit[t], unhit);
        if (unhit <= t) ++violations[t];
      }
      if (P == 0) break;
    }
  }

  std::uint64_t total_states = 0;
  std::uint64_t total_violations = 0;
  std::cout << "t  states  cover-complete  min-unhit  unhit<=t  violations\n";
  for (int t = 0; t <= k; ++t) {
    total_states += total[t];
    total_violations += violations[t];
    std::cout << t << ' ' << total[t] << ' ' << cover_complete[t] << ' ';
    if (minimum_unhit[t] == std::numeric_limits<int>::max())
      std::cout << "-";
    else
      std::cout << minimum_unhit[t];
    std::cout << ' ' << small_unhit[t] << ' ' << violations[t] << '\n';
  }
  std::cout << "checked partial assignments: " << total_states << '\n';
  std::cout << "forbidden size-at-most-15 witnesses: " << total_violations << '\n';
  std::cout << "verified: connected cubic graph, gamma_e=15, i=16\n";
  return total_states == 14348907 && total_violations == 0 ? 0 : 1;
}
