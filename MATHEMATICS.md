# Mathematics and correctness

The first n positive odd integers sum to n²: starting from 0, adding the next odd integer 2n − 1 changes (n − 1)² into n². Hence the consecutive odd integers after the first a and up to the first b sum to

N = b² − a² = (b − a)(b + a), where 0 ≤ a < b.

There are b − a stacks, the smallest has height 2a + 1, and the largest has height 2b − 1. Their average is b + a. Setting p = b − a and q = b + a gives N = pq and largest height p + q − 1. Equalising stacks preserves their sum and gives p stacks of height q. The pair is nontrivial exactly when p > 1; p = 1 is the trivial factorisation 1 × N.

For 87, a = 13 and b = 16: 16² − 13² = 256 − 169 = 87, and 27 + 29 + 31 = 87 = 3 × 29.

## Search and proof

The algorithm starts with a = b = 0 and two sums, both zero. Increasing a counter k adds 2k − 1 to its corresponding sum, so the sums remain a² and b². If b² − a² is less than N, the upper counter increases; if it is greater, the lower counter increases. Each iteration makes exactly one such increase. At equality the identity above proves that the returned factors multiply to N; the implementation also checks this with exact integers.

For termination and completeness, consider any factor pair p ≤ q of odd N. Both are odd, so a = (q − p)/2 and b = (q + p)/2 are nonnegative integers. At the target (a, b), if the search has reached a but has b smaller than the target, its difference is below N and it cannot increase a. Similarly, if it has reached b but has a smaller than the target, its difference is above N and it cannot increase b. Thus the search cannot pass either target counter without first reaching the target pair, unless it has already stopped at another solution. In particular, the trivial pair (1, N) always provides a finite target. The search terminates for every odd N > 1. It encounters the solution with the smallest b first, which corresponds to the closest factor pair. A prime has only the trivial pair; an odd square reaches a = 0 and p = q.

The physical and computational processes reach the same result, but their intermediate operations can occur in a different order. In the physical process, the stacks sum to b² − a² and the loose pile contains N − (b² − a²). Building increases b; recycling the smallest stack increases a. If the next stack is unaffordable, the physical process recycles first. The computational search instead increases b whenever the current difference is below N, even if the new difference exceeds N, and then increases a until it is no longer above N.

To compare them rigorously, consider each completed upper level b, starting at zero. At that level both have the same smallest nonnegative a for which b² − a² ≤ N, unless they have already stopped. This holds initially. For the next level, that smallest a cannot decrease as b increases. The physical process raises a only as much as needed to afford the new stack, then builds it; the computational process first raises b, then raises a only as much as needed to bring the difference down to N or below. Both therefore reach the same minimal a at the new level. If equality occurs, both stop at that level with the same counters and factors. Recycling increases the loose pile, so it cannot cause the physical process to stop before that build; likewise the computational process cannot skip equality while reducing its difference. The finite target established above guarantees that both terminate. Every physical move conserves the total number of bricks.

At termination b ≤ (N + 1)/2 and a ≤ (N − 1)/2, so at most N increments occur. This is O(N) integer additions and comparisons in the worst case, attained for odd primes; arbitrary-precision operations themselves become more expensive as the integers grow. Space for the counters is O(log N) bits. The demonstration stores and prints stacks and is not subject to that space bound.
