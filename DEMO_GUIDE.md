# Demo Guide (Dec 1)

The live demo is section 7 of `03_modeling.ipynb`, **"Try it: compare two flights before booking."** You change a flight's airline, airports, time, day and season, and the model gives its chance of arriving 15+ minutes late. It runs fully offline on this laptop (no Colab, no Google Drive, no wifi needed).

## Before class (5 minutes)

1. Open PowerShell and start Jupyter from the project folder:
   ```
   cd C:\Users\Admin\Documents\flight_delay_project
   .venv\Scripts\jupyter notebook 03_modeling.ipynb
   ```
2. In Jupyter, run **Kernel > Restart & Run All**. It takes about 5 minutes (most of it is the kNN section).
   - **Short on time?** Run only sections 1 to 4 (Setup through Logistic regression) with Shift+Enter, about 1 minute, then jump down to section 7. Section 7 only needs the logistic regression, not kNN.
3. Leave the notebook open on section 7. Open `Project_Presentation.pptx` in a second window.

We tested this exact path on Nov 30: sections 1-4 plus section 7 ran in about 60 seconds and gave the same results as the notebook (recall 0.797, ROC-AUC 0.689, and 11% / 47% / 48% / 13% for the four example flights).

## During the demo (about 1 minute, on slide 11)

1. Show the existing output: the same Delta ATL to LGA flight is **11%** on a Tuesday at 7 AM in the fall and **47%** on a Sunday at 7 PM in the summer.
2. Change one line in the `options` table and rerun the cell (Shift+Enter, instant). For example, add:
   ```python
   {"flight": "Southwest, LAX -> LAS, Fri 6 PM, Summer", "p": chance_late("WN", "LAX", "LAS", 18, "Friday", "Summer", 236)},
   ```
3. Or ask the class for a flight and type it in.

### Valid inputs

| Input | Values |
|---|---|
| Airline code | `AA` American, `AS` Alaska, `B6` JetBlue, `DL` Delta, `F9` Frontier, `G4` Allegiant, `HA` Hawaiian, `MQ` Envoy, `NK` Spirit, `OH` PSA, `OO` SkyWest, `UA` United, `WN` Southwest, `YX` Republic |
| Airports the model knows by name | ATL AUS BNA BOS BWI CLT DAL DCA DEN DFW DTW EWR FLL IAH JFK LAS LAX LGA MCO MDW MIA MSP ORD PHL PHX SAN SEA SFO SLC TPA (anything else counts as "Other") |
| Hour | 0 to 23 (scheduled departure, local time) |
| Day | `"Monday"` ... `"Sunday"` (capitalized, in quotes) |
| Season | `"Winter"`, `"Spring"`, `"Summer"`, `"Fall"` |
| Distance | miles, for example 236 for LAX to LAS |

## Backup plan

- If the laptop or Jupyter has a problem, slide 11 already shows the 11% vs. 47% example, so just talk through it.
- The notebooks also run in Google Colab (see `README.md`), but that needs wifi and the Drive copy of the cleaned data.

## Likely questions

- **Why not use the departure delay? It's the best predictor.** A traveler doesn't know it when booking. A model that uses it would be accurate but useless for picking a flight (Q5: 80% of late departures arrive late).
- **Why is accuracy only 56% when the baseline gets 72%?** The baseline never catches a late flight. We used class weights so the model catches 80% of late flights, and the cost is more false alarms. We compare models on recall, F1 and ROC-AUC instead.
- **Why season instead of month?** We test on July and August, which aren't in the training months, so a month input couldn't learn anything for them. June is in training as "Summer."
- **Why did kNN lose?** The patterns are mostly additive (bad hour + busy airport + summer), which logistic regression handles well. kNN was slightly worse on every measure except precision, and much slower: about 70 seconds to predict 100,000 flights, while logistic regression predicts all 1.2 million in under a second.
- **Why is weather only 6%?** That's *extreme* weather. Normal bad weather is counted under the National Aviation System (21%), and some late-aircraft delays probably started as weather earlier in the day.
