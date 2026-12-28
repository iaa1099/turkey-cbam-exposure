# turkey-cbam-exposure — model specification

This document records the design of the model, the data it uses, the
decisions taken and their rationale, and the figures it produces. It is the
reference for the methods note of the research note *Paper Capacity: Why
Turkey's Renewable Buildout Is Not Delivering Clean Generation*, whose
Implications section cites the model's outputs.

## Scope and framing

The model scores Turkish industrial sectors' exposure to the EU Carbon Border
Adjustment Mechanism (CBAM). It measures one quantity: the embedded carbon
that Turkey→EU trade carries across the border. It does not measure
financing costs, WACC or LNG dependence.

CBAM entered its definitive period in January 2026 on a deferred-settlement
basis: liabilities accrue from 2026, the first certificate surrender falls in
September 2027, and the mechanism phases in to 2034.

The model has three outputs:

1. **Sector exposure ranking** across the CBAM goods (steel, cement,
   aluminium, fertilisers, hydrogen; electricity reported separately).
2. **Steel — direct emissions, clustered.** Steel is the only sector with
   enough HS4 headings (42) to support analysis of internal structure, and it
   carries 69% of direct-emissions exposure.
3. **Electricity — grid emissions, computed.** The only CBAM good whose
   exposure is purely a function of grid carbon intensity, and therefore the
   only one that moves with renewable generation.

Steel and electricity represent the two forms of CBAM exposure: direct
(grid-independent) and indirect (grid-driven). The contrast is the analytical
link to the paper's argument about the generation gap.

**Steel exposure does not depend on the grid.** It arises from direct process
emissions (coking, blast-furnace reduction, process chemistry), so it does not
change when Turkey's renewable share changes. The renewable-generation link
runs through the electricity good alone.

Per-sector clustering is limited to steel. Cement (8 headings) and hydrogen
(1) are too small to cluster and appear in the ranking only. Aluminium (~24)
and fertilisers (~27) would be clustered as a diagnostic only if silhouette
exceeded ~0.3; otherwise they too are ranking-only.

Nighttime-lights (VIIRS) corroboration of industrial activity was considered
and dropped: official Eurostat trade volumes establish activity more directly
than satellite radiance.

## Data

- **EU CBAM default emission values, Türkiye sheet** (`item1.xlsx`). Direct,
  indirect and total intensity per CN code, with the 2026/2028 mark-ups.
  Where the Türkiye sheet has no value, the value from the `_Other Countries`
  sheet is used and flagged `is_fallback`. Indirect intensity is reported as
  N/A for steel and aluminium at HS4 (see Design decisions).
- **Eurostat Comext DS-045409** (`item2.csv`, loaded by `load_trade.py`).
  Turkey→EU imports, 2024, EU-27 aggregate reporter; 65 HS4 headings with
  tonnes and value (EUR). Comext quantities are reported in 100 kg units and
  are divided by 10 to give tonnes.
- **EPİAŞ hourly generation, 2024** (`item3.csv`). 8,784 hourly rows
  (366 × 24), deduplicated, with derived columns `gen_total_MWh`,
  `gen_thermal_MWh`, `gen_renewable_MWh`, `thermal_share`.
- **Turkey→EU electricity exports** (MWh), from the ENTSO-E Statistical
  Factsheet 2024 (see Electricity).

Source URLs, retrieval dates and licences are documented in `data/README.md`.

## Design decisions

- **Join level: HS4.** Trade and emission-intensity data are joined at the
  four-digit heading.
- **Exposure is direct emissions only:** exposure per HS4 heading = direct
  intensity × tonnes. No indirect component or grid factor is applied to the
  direct-emissions goods. Electricity is the exception (see Electricity).
- **No indirect-emissions adjustment.** An earlier design would have rebuilt
  per-product indirect intensity from Turkish grid carbon. The EU default
  values report indirect intensity as N/A for steel and aluminium at HS4, so
  no per-product electricity intensity can be derived, and the approach was
  dropped. N/A values are never treated as zero.
- **Sector exposure ranking** (`output/cbam_cross_sector_exposure.csv`, built
  by `features/crossSectorExposure.py`, using the same direct × tonnes HS4
  method as `steelFeatures.py` across the five direct-emissions goods):

  | Sector | Share of direct-emissions exposure |
  |---|---|
  | Steel | 68.97% |
  | Cement | 21.62% |
  | Aluminium | 7.00% |
  | Fertilisers | 2.11% |
  | Hydrogen | 0.30% |

  Steel and cement together account for 90.59%. Electricity is excluded
  because it is a separate good measured in different units.

  *Validation.* The full 42-heading steel book in this table totals
  19,676,944.91 tCO2, reconciling with the 35-heading clustered book
  (19,673,818.68 tCO2) to within 0.016%.

  *Revision history.* An earlier draft of the paper used rounded figures of
  68 / 23 / 7 / 2 / ~0% (steel + cement 91%). Those figures could not be
  reproduced from any input; the computed table replaced them. All sectors
  matched within about 1 pp apart from cement (21.62% vs 23%, −1.38 pp).

  *Cement caveat.* Cement is the least Türkiye-specific sector figure: 7 of
  its 8 CN codes use the generic EU default direct value (`is_fallback`)
  because the Türkiye sheet reports no direct value for them. Only CN
  25233000 (aluminous cement) is Türkiye-specific. This is noted in the paper.

## Steel clustering

Implemented in `features/steelClusterFrozen.py`; the exploratory pipeline
(k-sweep, DBSCAN, transform comparisons) is in `features/clustering.py` and is
retained for robustness checks.

- **Universe: 35 of 42 headings.** Headings with ≤ 1,000 tonnes of exports
  are excluded (`clustering.STEEL_DROP_TONNES_FLOOR`): 7201, 7203, 7206, 7218,
  7221, 7223, 7301. Turkey exports almost none of these products to the EU;
  they are excluded from the structure analysis but kept in the sector total,
  where their combined share of exposure is ~0.02%.
- **Features:** `direct` intensity and `log1p(tonnes)`, both standardised.
  Value (EUR) is not used. Exposure is not used, because it is the product of
  the two features and would make the clustering circular. Grid intensity is
  not used, because steel exposure is grid-independent.
- **Algorithm:** k-means, k = 3, `random_state = 42`.
- **Silhouette = 0.508.** An exploratory run reported ~0.55 using a `sqrt`
  volume transform; the `log1p` transform adopted here scores slightly lower,
  with identical specialty-intensity membership and a few headings moving
  across the commodity/moderate boundary.
- **Labelling** is deterministic, by centroid position in standardised
  feature space: the highest-tonnes centroid is commodity-volume, the
  highest-direct of the remainder is specialty-intensity, and the last is
  moderate-middle. Labels are therefore independent of k-means label order
  and input row order.

### Cluster membership

Checked against CN descriptions.

- **Commodity-volume** — 14 headings, 81.7% of steel exposure, mean direct
  2.63, mean tonnes 416k: 2601, 7207, 7208, 7209, 7210, 7213, 7214, 7216,
  7217, 7305, 7306, 7308, 7318, 7326. Flat-rolled products, bars and rods,
  structural sections, pipe and tube.
- **Specialty-intensity** — 12 headings, 15.1%, mean direct 5.99, mean
  tonnes 40k: 7219, 7220, 7222, 7224, 7225, 7226, 7227, 7228, 7229, 7302,
  7309, 7311. Stainless, alloy and electrical steel; pressure containers.
- **Moderate-middle** — 9 headings, 3.2%, mean direct 2.76, mean tonnes 25k:
  7202, 7205, 7211, 7212, 7215, 7303, 7304, 7307, 7310. Ferro-alloys,
  granules, cast-iron pipe and fittings, other small-volume products.

**Finding:** steel exposure divides into a volume-driven type and an
intensity-driven type. The exposure ranking cannot show this, because it
collapses both dimensions into a single number.

A DBSCAN cross-check is available through `clustering.py` but was not part of
the final run.

Output: `output/steel_clusters.csv` (hs4, description, direct_intensity,
tonnes, exposure, cluster_label), generated by `steelClusterFrozen.py`.

## Electricity

Implemented in `features/electricityGood.py`, which is independent of the
steel modules.

- **Grid intensity is computed from the generation mix:** the
  generation-weighted sum of fuel emission factors (see Emission factors)
  over the 2024 EPİAŞ data.
- **Renewable share of generation, 2024: 42.0%.**
- **Exposure** = grid intensity × Turkey→EU electricity exports (MWh), the
  same form as steel's direct × tonnes.

### Electricity — two accounting bases

The two grid-intensity figures differ only in how geothermal is treated, and
both are reported:

- **Ember/IEA benchmark: 0.4425 tCO2/MWh.** Standard grid-carbon accounting,
  in which geothermal is counted as zero.
- **NCG-adjusted: 0.4681 tCO2/MWh.** The model's bottom-up estimate on the
  same generation mix, with geothermal at its measured Turkish factor of
  0.887 tCO2/MWh. This is the figure used for exposure and scenarios.
- **Validation.** Setting geothermal to zero in the model's own build gives
  0.4399 tCO2/MWh against the 0.4425 benchmark (−0.6%, within a ±2%
  tolerance). The 5.8% gap between the two bases is therefore due to the
  geothermal treatment alone, not to differences in mix or method.
- **Finding:** standard grid accounting understates Turkey's grid carbon
  intensity by 5.8% (+0.0256 tCO2/MWh) by omitting CO2 released through
  geothermal non-condensable-gas (NCG) venting. Output:
  `output/electricity_grid_intensity_bases.csv`.

### Electricity — exports and exposure

- **Exports: 2,543,000 MWh (provisional).** Gross Turkey→EU physical flow in
  2024: Turkey→Greece 687,000 MWh plus Turkey→Bulgaria 1,856,000 MWh, read
  from the directional arrows on the "Physical energy flows" map in the
  ENTSO-E Statistical Factsheet 2024
  (https://eepublicdownloads.blob.core.windows.net/public-cdn-container/clean-documents/Publications/Statistics/Factsheet/entsoe_sfs2024_web.pdf).
  This is gross directional flow, not Turkey's net cross-border balance.
  Both borders show Turkey as a net exporter, which is consistent with its
  2024 status. Because the values were read from a map graphic, the figure
  is provisional until it is confirmed against ENTSO-E Transparency Platform
  data. No 2025 factsheet was available at the time of writing.
- **Exposure, 2024: ~1,190,499 tCO2 (provisional).** Output:
  `output/electricity_exposure_current.csv`.

### Electricity — renewable-share scenarios

The scenarios rescale generation to a target renewable share, holding total
generation fixed and keeping the internal fuel mix of the renewable and
non-renewable groups in proportion. Geothermal keeps its 0.887 factor at
every scenario point, so at a 100% renewable share intensity is still about
0.067 tCO2/MWh rather than zero, because geothermal's absolute generation
grows with the renewable total. A larger renewable buildout therefore does
not make the grid proportionally cleaner when geothermal is part of it.
Output: `output/electricity_renewable_sweep.csv` (renewable_share, intensity,
exposure; exposure is provisional, as above).

## Emission factors

tCO2 per MWh of electricity generated.

| Fuel | Factor | Source |
|---|---|---|
| Natural gas / LNG / naphtha | 0.37 | IPCC/IEA generic; Sözen et al. estimate 0.374 for Turkey |
| Lignite | 1.08 | Turkey-specific: Sözen et al., *Energy Policy* (~2011–12), "Carbon dioxide emission from the Turkish electricity sector and its mitigation options" (domestic low-calorific lignite; generic value 1.10) |
| Hard / imported coal, asphaltite | 0.90 | IPCC/IEA generic |
| Fuel oil | 0.65 | IPCC/IEA generic |
| Wind, solar, hydro | 0 | Operational direct-emissions convention |
| Biomass | 0 | Biogenic convention |
| Geothermal | 0.887 | Turkey-specific: Herrera Martinez et al. (2016), weighted average of 12 Turkish plants, 2015 data — reservoir CO2 released through NCG venting; about 7× the ~121 g/kWh global average |

Imports (Uluslararası) and waste heat (Atık Isı) are excluded from total
generation. Full citations are in `features/electricityGood.py`.

## Open items

- **HS4 2601** (agglomerated iron ores, commodity-volume cluster, direct =
  0.18). (1) It has not been verified that Turkey is the exporter of record
  for this heading in the Comext data, rather than a re-export or reporting
  artefact. (2) The carried intensity (0.18, aggregated in item1_cleaned)
  differs from the published EU default for CN 2601 12 00 (0.31). Neither
  affects the main results.
- **Geothermal NCG factor vintage.** The 0.887 factor reflects the 2015
  fleet. The fleet has grown since then, and NCG content typically falls over
  a well's life, so the factor is treated as a sensitivity rather than a
  constant.
- **Electricity exports** are provisional pending confirmation from ENTSO-E
  Transparency Platform data (see Electricity).
- **EU default values.** Regulation (EU) 2026/1740 corrects the default
  values in Regulation 2025/2621, from which `item1.xlsx` is drawn. The
  inputs have not yet been updated.

Details: `docs/open_issues.md`.

## Verification

`tests/` asserts every data-derived figure, so a changed input fails loudly:

- Trade data loads 65 HS4 headings, all four-digit codes.
- Steel share of exposure > 0.6; sector shares match the table above.
- 2024 grid thermal share ≈ 57.8%; grid intensity in 0.4–0.5 tCO2/MWh.
- Steel feature table: 42 headings before filtering, no N/A direct values
  silently converted to zero, real spread in direct intensity, exposure
  present wherever there is trade, zero (not null) tonnes for no-trade
  headings.
- Steel clustering: the exact 7-heading exclusion set, k = 3, silhouette
  0.51 ± 0.05, labels consistent with centroid ranking and reproducible across
  runs, no grid-intensity input, exposure shares summing to 1.
- Exploratory clustering: non-trivial cluster sizes, silhouette ≥ 0.3, every
  heading labelled, DBSCAN runs.
- Electricity: the geothermal-zero build reproduces the benchmark within ±2%;
  the two-basis gap is positive and in the 3–10% range; the geothermal factor
  is non-zero; every factor has a source; exposure is `None` (not 0) when
  exports are not supplied; scenario intensity falls with renewable share but
  stays above zero at 100%; exports equal the sum of the two border flows and
  cite the ENTSO-E 2024 source; exposure equals intensity × exports.
- `tests/test_locked_outputs.py` checks the committed output CSVs and runs in
  CI without the raw data.

`python -m cbam_exposure run` regenerates every output and figure.
