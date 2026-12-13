# Film Strip Sort — research concept

Film Strip Sort is an alternative physical and mathematical representation of Brickie Sort.

Imagine two identical opaque film strips with transparent holes at every perfect square:

0, 1, 4, 9, 16, 25, 36, 49, 64, 81, 100, …

Place one strip over the other and displace it by the semiprime N. Light can pass through both strips wherever two square positions differ by exactly N.

For example, with N = 87, the lower square is 169 and the upper square is 256. Since 169 + 87 = 256, their square roots are 13 and 16. Their difference is 3 and their sum is 29, giving 87 = 3 × 29.

![Two square-number strips aligned at 169 and 256 after a displacement of 87](film-strip-alignment.svg)

Both rows use the same scale. The lower strip is shifted right by 87 units, so its hole for 169 lines up with the upper strip's hole for 256. The strips extend beyond the section shown.

## The original objective

Unlike sequential Brickie Sort, the physical film strips represent all possible positions simultaneously. The objective is to investigate whether this simultaneous interaction can be represented computationally without constructing an enormously long physical or digital strip.

## Modular masks

Additional transparent strips can represent periodic modular constraints. Each mask blocks positions that cannot possibly contain a genuine square alignment. Overlapping multiple masks is equivalent to applying a logical AND operation.

This concept contributed to the development of Brickie Sort v3, which uses compact periodic masks and simultaneous bitwise filtering.

## Research directions

- Compact representations of non-periodic square sequences.
- Simultaneous interaction between multiple periodic masks.
- Mathematical exclusion of entire search regions.
- Relationships between mask repetitions and the unknown intercept.
- Rectangle geometry and independent mathematical constraints.
- Transforming the displacement using multipliers.
- Combining imperfect alignments rather than requiring one exact alignment.

These are open research directions, not implemented methods or demonstrated improvements.

## Important limitations

Film Strip Sort is mathematically equivalent to difference-of-squares factorisation. The physical representation does not currently establish a more efficient general factorisation algorithm. Its principal unresolved challenge is preserving simultaneous interaction while avoiding the enormous spatial or computational resources required by a literal representation.
