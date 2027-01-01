# Part C note

Prepared by Abdullah | Roll no. 070

**One-sentence message:** For the National Grid Authority board, D12, D11, and D13 should receive the first reliability-budget priority because they have the highest interruption rates per 1,000 billed households.

**Denominator and quantity:** I use interruptions per 1,000 households, not raw interruptions. The denominator is the district register's billed domestic household connections, and the rate is `outages / households × 1,000`.

**Parameters and reasons:** I use five Jenks natural-break classes because they minimize within-class variance while keeping the 24 district rates readable. I use an equal-area Lambert cylindrical projection because area is the choropleth's encoding channel; a degree or Mercator map would distort the districts' visual weight. District codes are printed directly on the three leading-rate districts so the board does not have to infer priorities from colour alone.

**Counterfactual:** A raw-count map would point to D17, D13, and D24, rather than D12, D11, and D13. D13 appears on both lists, while D12 and D11 would lose priority in the count map. Conversely, D17 and D24 would receive disproportionate attention despite lower interruption rates. No district is suppressed or merged; all 24 districts have outage counts and household denominators.
