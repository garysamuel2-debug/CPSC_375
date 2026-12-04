"""Content of the final report, as a list of blocks.

build_report.py renders these blocks to both HTML->PDF and DOCX so the two
versions always say the same thing. Inline markup: **bold**, *italic*.
Every number here comes from the outputs saved in notebooks 01-03.
"""

TITLE = "Why Is My Flight Late? Explaining and Predicting U.S. Flight Delays"
SUBTITLE = "Final Project Report"
AUTHORS = "Jude Arant (Project Manager) and Gary Bennet Samuel"
DATE = "CPSC 375, Fall 2026 · December 1, 2026"

FIG = "../figures/"

BLOCKS = [
    ("h2", "Summary"),
    ("p", "We looked at about 7 million U.S. domestic flights from September 2025 to August 2026 to find out "
          "when, where and why flights arrive late, and whether a late arrival can be predicted using only "
          "what a traveler knows when buying a ticket. About 22.7% of the flights that arrived were 15 or more "
          "minutes late. Delays build up over the day (15% of morning flights arrive late compared to 32% of "
          "evening flights), they are worst in the summer and in December, and most delay minutes come from "
          "late-arriving aircraft and airline problems rather than extreme weather. Our logistic regression "
          "model caught 80% of the late flights in July and August 2026 (ROC-AUC 0.69), while a baseline that "
          "always predicts \"on time\" catches none of them. A k-nearest neighbors model did not do better. "
          "The departure hour was the strongest factor: flights leaving between 4 and 8 PM have about three "
          "times the odds of arriving late compared to a 7 AM flight."),

    # ------------------------------------------------------------------ 1
    ("h2", "1. Introduction"),
    ("p", "Flight delays cost a lot more than passengers' time. A study done for the FAA by researchers at UC "
          "Berkeley and other NEXTOR universities estimated that flight delays cost the U.S. economy $32.9 "
          "billion in 2007, with about $16.7 billion of that falling on passengers and $8.3 billion on airlines "
          "in extra crew, fuel and maintenance costs [2]. A newer FAA/NEXTOR estimate put the cost at about $33 "
          "billion in 2019 [3]. If we can understand when and why delays happen, travelers can pick better "
          "flights and airlines can build more realistic schedules."),
    ("p", "Our goal was to figure out what makes flights arrive late, and then build a model that predicts "
          "whether a flight will be 15+ minutes late using only information you would know when buying the "
          "ticket, so it could be used to compare flights before booking. We organized the exploratory part of "
          "the project around five simple questions (Table 1). The answers told us what to put into the model."),
    ("table", ["Question", "What we wanted to know", "Output"], [
        ["Q1 (When)", "Which months, days of the week, and departure hours have the most late flights?", "F1, F2"],
        ["Q2 (Who)", "Which airlines have the highest rate of late flights and cancellations?", "F3"],
        ["Q3 (Where)", "Which of the busiest airports have the worst delays and cancellations?", "T1"],
        ["Q4 (Why)", "Which causes add up to the most delay minutes, and does this change by season?", "F4"],
        ["Q5 (Carry-over)", "If a flight leaves late, how often does it also arrive late? Do longer flights make up time?", "F5"],
     ], "Table 1. Our five EDA questions and the figure or table that answers each one.", [1.2, 4.3, 0.8]),

    # ------------------------------------------------------------------ 2
    ("h2", "2. Data"),
    ("h3", "2.1 Source"),
    ("p", "Our dataset is the Reporting Carrier On-Time Performance data from the Bureau of Transportation "
          "Statistics (BTS), which is part of the U.S. Department of Transportation [1]. Airlines that make at "
          "least 0.5% of domestic passenger revenue have to report every domestic nonstop flight they fly. Each "
          "row is one flight, with the date, airline, flight number, origin and destination airports, scheduled "
          "and actual departure and arrival times, delays in minutes, taxi and air time, distance, and whether "
          "the flight was cancelled or diverted."),
    ("p", "For flights that arrive 15 or more minutes late, the airline also splits the delay minutes into five "
          "causes [4]: the air carrier (maintenance, crew, baggage and so on), extreme weather, the National "
          "Aviation System (normal weather, heavy traffic, air traffic control), a late-arriving aircraft from "
          "the previous flight, and security. BTS counts a flight as on time if it arrives less than 15 minutes "
          "after its scheduled time, and we use the same definition of \"late\" throughout."),
    ("p", "We used the most recent 12 months available, September 2025 through August 2026, so every season "
          "is included once. BTS releases one zipped CSV per month with about 110 columns, and we kept the 32 "
          "columns that relate to our questions."),

    ("h3", "2.2 Import and cleaning (notebook 01)"),
    ("p", "Notebook 01 downloads the 12 monthly files (about 360 MB) straight from the BTS website, so it runs "
          "in Google Colab without uploading anything. We loaded text columns that repeat a lot as categories "
          "and numbers as 32-bit floats, which kept all 7,049,869 raw rows at 0.73 GB of memory. The main "
          "cleaning steps were:"),
    ("bullets", [
        "**Missing values.** Most of the missing data is missing on purpose. The five delay cause columns are "
        "empty for 77.8% of rows because BTS only fills them in for late flights, and actual times are missing "
        "for flights that were cancelled or diverted. We set the cause columns to 0 for on-time flights and "
        "left them blank for cancelled and diverted flights, since for those we don't know the answer.",
        "**Duplicates.** We treated date, airline, flight number, origin, destination and scheduled departure "
        "time as the ID of a flight. There were no duplicate flights.",
        "**Dates and times.** BTS stores times as hhmm numbers (0905 means 9:05), so we converted them to minutes "
        "after midnight and added columns for the departure hour, day of week, weekend, season, and time of day.",
        "**Codes.** We replaced airline codes and cancellation codes with readable names.",
        "**Checks.** For 100% of late flights, the five cause columns add up to the total arrival delay (within "
        "1 minute). We removed 15 rows that can't be right (14 with a scheduled flight time of 0 or less and one "
        "completed flight with no arrival delay). We kept very long delays, up to 4,381 minutes, because they "
        "are real flights.",
    ]),
    ("p", "After cleaning we had 7,049,854 flights. Of those, 6,895,983 actually arrived and the rest were "
          "cancelled (1.89% of all flights) or diverted. The monthly late and cancellation rates matched the "
          "range BTS usually publishes, which was a good sign that the import worked."),

    ("h3", "2.3 Tidy tables"),
    ("p", "Following the tidy data idea that each type of observation gets its own table [5], we split the data "
          "into three tables and saved them as Parquet files for notebooks 02 and 03 (Table 2). In the raw data "
          "the delay cause is stored in five column names, so melting those into a cause column and a minutes "
          "column made the delay data much easier to group and plot."),
    ("table", ["Table", "Each row is", "Size"], [
        ["flights", "one flight", "7,049,854 rows × 38 columns"],
        ["delay_causes", "one late flight and one delay cause", "7,841,055 rows × 3 columns"],
        ["airports", "one airport (code, city, state)", "360 rows × 3 columns"],
     ], "Table 2. The three tidy tables saved by notebook 01.", [1.4, 2.9, 2.0]),

    # ------------------------------------------------------------------ 3
    ("h2", "3. Methods"),
    ("h3", "3.1 Exploratory data analysis (notebook 02)"),
    ("p", "For each group (month, hour, airline, airport and so on) we calculated three measures: the "
          "**percent late**, which is the share of flights that actually arrived that were 15+ minutes late; the "
          "**average arrival delay** in minutes; and the **percent cancelled**, out of all scheduled flights. "
          "Cancelled and diverted flights are left out of the percent late because they never arrived. For the "
          "causes we added up delay minutes from the delay_causes table."),
    ("p", "We tried to keep every chart easy to read: clear titles, labeled axes with units, bars sorted by value, "
          "and a colorblind-friendly color scheme. In the hour-by-day heatmap we left cells with fewer than 1,000 "
          "flights blank, because the few flights that leave between 1 and 4 AM make those percentages jump "
          "around. For the airlines we used two side-by-side panels instead of two y-axes, since percent late and "
          "percent cancelled are on very different scales."),

    ("h3", "3.2 Modeling (notebook 03)"),
    ("p", "The model predicts whether a flight arrives 15 or more minutes late (yes or no). We left out cancelled "
          "and diverted flights. The inputs are only things a traveler knows when booking (Table 3). We did "
          "**not** use the departure delay. It is by far the strongest predictor (Section 4.5), but a traveler "
          "doesn't know it ahead of time, so a model that used it wouldn't help anyone pick a flight."),
    ("table", ["Input", "How we used it"], [
        ["Airline", "14 airlines, as a category"],
        ["Origin and destination", "The 30 busiest airports, with all others grouped as \"Other\""],
        ["Departure hour", "Scheduled hour (0-23) as a category, because F2 shows the effect isn't a straight line"],
        ["Day of week", "Monday to Sunday"],
        ["Season", "Winter, Spring, Summer, Fall"],
        ["Distance", "Thousands of miles"],
     ], "Table 3. Model inputs.", [1.8, 4.5]),
    ("p", "**Train and test split.** We trained on September 2025 through June 2026 (5,689,738 flights, 21.7% "
          "late) and tested on July and August 2026 (1,206,245 flights, 27.6% late). Testing on later months is "
          "closer to how the model would really be used, since it always has to predict flights it hasn't seen. "
          "This split is also why we used season instead of month. With month as an input, the model would never "
          "see a July or August flight in training and couldn't learn anything about those months, but June is "
          "in the training data as \"Summer.\""),
    ("p", "**Encoding.** Each category became a set of 0/1 columns (106 columns in total). We dropped one "
          "reference category per input so the results are easy to read: Southwest for the airline, \"Other\" "
          "(smaller airports) for origin and destination, 7 AM for the hour, Monday for the day, and Spring for "
          "the season."),
    ("p", "**Baseline.** A model that always predicts \"on time.\" It is right about 72% of the time on the test "
          "months but never catches a late flight, which is why we didn't rely on accuracy alone."),
    ("p", "**Logistic regression (main model).** It estimates the probability that a flight is late, and "
          "exp(coefficient) gives an odds ratio for each input, which tells us how much that factor raises or "
          "lowers the chance of a delay compared to the reference. Since only about a fifth of training flights "
          "are late, we used balanced class weights so the model doesn't just predict \"on time\" for everything. "
          "It trained on all 5.7 million training flights in about 8 seconds."),
    ("p", "**k-nearest neighbors (kNN).** kNN predicts a flight by looking at the most similar training flights and "
          "taking a vote, so it can pick up patterns that logistic regression might miss. It compares each flight "
          "to every training flight, so it is very slow on millions of rows. We trained it on a random sample of "
          "200,000 training flights (100,000 late and 100,000 on time, for the same reason as the class weights) "
          "and picked k from 5, 25, 51, 101, 201, 301 and 401 using 5-fold cross-validation on ROC-AUC. We then "
          "tested it on a random sample of 100,000 test flights, and to keep the comparison fair we scored all "
          "three models on that same sample."),
    ("p", "**Metrics.** We report recall (out of the flights that were actually late, how many the model caught), "
          "precision (out of the flights the model called late, how many were), the F1 score (a combination of "
          "the two), ROC-AUC (how well the model separates late from on-time flights, where 0.5 is random "
          "guessing and 1.0 is perfect) and the confusion matrix."),
    ("p", "We used Python with pandas, pyarrow, matplotlib and scikit-learn [6]. The notebooks run in Google Colab "
          "or Jupyter, and the random seeds are fixed, so the results are the same every time."),

    # ------------------------------------------------------------------ 4
    ("h2", "4. Results"),
    ("p", "Over the whole year, 22.7% of the flights that arrived were 15+ minutes late and 1.89% of flights were "
          "cancelled."),

    ("h3", "4.1 Q1 (When): months, days, and hours"),
    ("figure", FIG + "F1_late_by_month.png", "Figure F1. Percent of flights arriving 15+ minutes late each month, "
     "September 2025 to August 2026. The dashed line is the 12-month average (22.7%).", 6.3),
    ("p", "The late rate changed a lot from month to month (Figure F1). September 2025 was the best month (16.6% "
          "late) and July 2026 was the worst (28.3%). There are two peaks: the summer travel season, when June, "
          "July and August were all above 25%, and December (26.8%), with holiday travel and winter storms. "
          "March was also high (24.3%). January had the most cancellations (4.7%) even though its late rate was "
          "about average, so winter storms seem to show up more as cancellations than as late arrivals."),
    ("figure", FIG + "F2_heatmap_hour_day.png", "Figure F2. Percent of flights arriving late by scheduled "
     "departure hour and day of week. Gray cells have fewer than 1,000 flights.", 6.5),
    ("p", "Delays clearly build up during the day (Figure F2). Only about 7-11% of flights leaving at 5 or 6 AM "
          "arrive late, but by 6-8 PM it is 26-40% depending on the day. Grouped into blocks (Table 4), evening "
          "flights are late more than twice as often as morning flights. This fits with what we found in Q4: a "
          "delay early in the day gets passed along to the same plane's later flights. Sunday is the worst day "
          "(27.0% late, and 40% for Sunday 7-8 PM departures), and Tuesday and Wednesday are the best "
          "(about 19%)."),
    ("table", ["Departure time", "Flights", "Percent late", "Avg. arrival delay (min)"], [
        ["Red-eye (midnight-5 AM)", "202,795", "9.0%", "-3.1"],
        ["Morning (6-11 AM)", "2,727,051", "15.1%", "1.2"],
        ["Afternoon (noon-4 PM)", "2,016,405", "26.2%", "11.8"],
        ["Evening (5-8 PM)", "1,512,547", "32.2%", "17.4"],
        ["Night (9-11 PM)", "437,185", "27.9%", "13.4"],
     ], "Table 4. Late flights by time of day (flights that arrived).", [2.2, 1.2, 1.2, 1.7]),

    ("h3", "4.2 Q2 (Who): airlines"),
    ("figure", FIG + "F3_airlines.png", "Figure F3. Airlines ranked by percent of flights arriving late (left), "
     "with percent cancelled in the same order (right). Dashed lines are the averages over all airlines.", 6.5),
    ("p", "JetBlue (28.7%), Spirit (28.0%) and Frontier (27.3%) had the highest percent late, and Delta (18.9%), "
          "Envoy (19.0%) and Hawaiian (19.2%) had the lowest (Figure F3). Cancellations don't follow the same "
          "order. PSA (4.8%), Republic (4.5%) and Spirit (4.5%) cancelled the most, and PSA and Republic are "
          "regional airlines that fly for American, United and Delta. Southwest and Allegiant cancelled under 1% "
          "of their flights even though they are in the worse half for percent late, so being late and cancelling "
          "seem to be fairly separate problems."),

    ("h3", "4.3 Q3 (Where): the 15 busiest airports"),
    ("table", ["Airport", "City", "Flights", "% late", "Avg. delay (min)", "% cancelled", "Top cause (share)"], [
        ["ORD", "Chicago, IL", "363,008", "29.2", "15.9", "2.8", "Late aircraft (42%)"],
        ["DCA", "Washington, DC", "142,229", "27.8", "13.5", "4.0", "Late aircraft (49%)"],
        ["LGA", "New York, NY", "135,253", "27.6", "11.8", "5.0", "Late aircraft (42%)"],
        ["DFW", "Dallas/Fort Worth, TX", "312,771", "27.2", "13.2", "2.6", "Late aircraft (47%)"],
        ["MCO", "Orlando, FL", "159,940", "25.4", "10.8", "1.8", "Late aircraft (43%)"],
        ["BOS", "Boston, MA", "144,174", "25.4", "9.4", "3.0", "Late aircraft (43%)"],
        ["SFO", "San Francisco, CA", "148,532", "24.7", "8.8", "1.0", "Late aircraft (46%)"],
        ["CLT", "Charlotte, NC", "181,003", "23.9", "9.4", "2.1", "Late aircraft (47%)"],
        ["DEN", "Denver, CO", "319,681", "23.4", "8.3", "0.8", "Late aircraft (44%)"],
        ["LAS", "Las Vegas, NV", "171,842", "23.1", "6.8", "0.9", "Late aircraft (44%)"],
        ["EWR", "Newark, NJ", "122,267", "22.6", "7.2", "3.4", "Late aircraft (37%)"],
        ["ATL", "Atlanta, GA", "315,727", "22.1", "8.3", "1.8", "Carrier (42%)"],
        ["PHX", "Phoenix, AZ", "198,018", "22.1", "7.3", "0.9", "Late aircraft (45%)"],
        ["LAX", "Los Angeles, CA", "190,107", "20.5", "5.1", "1.0", "Carrier (38%)"],
        ["SEA", "Seattle, WA", "164,759", "20.5", "3.4", "0.9", "Carrier (43%)"],
     ], "Table T1. The 15 busiest origin airports, sorted by percent of departures that arrived late. \"Top "
        "cause\" is the cause with the most delay minutes for late flights leaving that airport, and the share "
        "is its percent of those minutes.", [0.6, 1.55, 0.8, 0.55, 0.8, 0.8, 1.35]),
    ("p", "Chicago O'Hare (ORD) was the worst big airport, with 29.2% of departures arriving late and an average "
          "delay of 15.9 minutes (Table T1). Washington National (DCA), LaGuardia (LGA) and Dallas/Fort Worth "
          "(DFW) were close behind at about 27-28%. LaGuardia also had the most cancellations of the 15 (5.0%), "
          "followed by DCA (4.0%) and Newark (3.4%), so the crowded Northeast airports cancel the most. Seattle "
          "and Los Angeles did best (20.5% late). At 12 of the 15 airports, late-arriving aircraft caused the most "
          "delay minutes. At Atlanta, Los Angeles and Seattle it was the carrier."),

    ("h3", "4.4 Q4 (Why): delay causes"),
    ("figure", FIG + "F4_causes_by_month.png", "Figure F4. Total arrival delay (thousands of hours) by cause and "
     "month, for flights that arrived 15+ minutes late. The number above each bar is the monthly total.", 6.5),
    ("p", "Late-arriving aircraft (39.8% of all delay minutes) and the carrier (32.9%) caused almost three "
          "quarters of the delay (Figure F4). The National Aviation System, which includes normal weather, traffic "
          "and air traffic control, caused 21.1%. Extreme weather was only 6.0% and security was close to 0%. Total "
          "delay was highest in July (229 thousand hours) and lowest in September (104 thousand). Comparing "
          "seasons (Table 5), carrier and weather delays make up a bigger share in winter, while the late-aircraft "
          "share goes up in summer when schedules are full. Weather looks small here, but that is partly because "
          "BTS counts normal bad weather under the National Aviation System, and some late-aircraft minutes "
          "probably started as weather delays earlier in the day."),
    ("table", ["Season", "Late aircraft", "Carrier", "Nat. Aviation System", "Weather", "Security", "Total (thousand hours)"], [
        ["Winter", "38.2%", "35.8%", "18.6%", "7.2%", "0.2%", "441.5"],
        ["Spring", "39.9%", "33.4%", "20.8%", "5.7%", "0.2%", "466.1"],
        ["Summer", "41.7%", "30.6%", "21.2%", "6.4%", "0.1%", "626.4"],
        ["Fall", "38.6%", "32.7%", "24.2%", "4.4%", "0.1%", "373.9"],
     ], "Table 5. Share of delay minutes by cause in each season.", [0.8, 0.95, 0.75, 1.1, 0.75, 0.75, 1.2]),

    ("h3", "4.5 Q5 (Carry-over): late departures and late arrivals"),
    ("table", ["", "Arrived on time", "Arrived 15+ late", "Total"], [
        ["Departed on time", "5,007,939 (94.1%)", "311,216 (5.9%)", "5,319,155"],
        ["Departed 15+ late", "319,833 (20.3%)", "1,256,995 (79.7%)", "1,576,828"],
        ["Total", "5,327,772", "1,568,211", "6,895,983"],
     ], "Table 6. Departed late vs. arrived late (row percentages in parentheses).", [1.6, 1.6, 1.6, 1.2]),
    ("figure", FIG + "F5_carryover.png", "Figure F5. Left: chance of arriving late for flights that departed on "
     "time vs. 15+ minutes late. Right: average minutes made up after leaving late (departure delay minus "
     "arrival delay), by flight distance.", 6.5),
    ("p", "A late departure is the biggest warning sign of a late arrival. 79.7% of flights that left 15+ minutes "
          "late also arrived late, compared to only 5.9% of flights that left on time (Table 6, Figure F5), and "
          "departure delay and arrival delay have a correlation of 0.97. Flights do make up a little time in the "
          "air, and longer flights make up more: about 3 minutes for flights under 500 miles and about 9 minutes "
          "for flights over 2,000 miles. Even so, 72% of late-departing flights over 2,000 miles still arrived "
          "late, so making up time in the air doesn't help much."),

    ("h3", "4.6 Models"),
    ("p", "Table 7 compares the three models on the same 100,000 test flights from July and August 2026."),
    ("table", ["Model", "Accuracy", "Recall", "Precision", "F1", "ROC-AUC"], [
        ["Baseline (always on time)", "0.725", "0.000", "0.000", "0.000", "0.500"],
        ["Logistic regression", "0.558", "**0.800**", "0.363", "**0.499**", "**0.688**"],
        ["kNN (k = 301)", "**0.609**", "0.668", "**0.380**", "0.485", "0.672"],
     ], "Table 7. Model results on the same 100,000-flight test sample (best value in each column in bold, "
        "ignoring the baseline's accuracy). On the full 1.2 million test flights, logistic regression got recall "
        "0.797, precision 0.363, F1 0.499 and ROC-AUC 0.689, almost the same as on the sample.",
     [2.2, 0.85, 0.75, 0.85, 0.65, 0.85]),
    ("figure", FIG + "F6c_model_comparison.png", "Figure F6c. Left: test-set metrics for the three models. "
     "Right: ROC curves for logistic regression and kNN. The dashed line is random guessing, which is where the "
     "baseline sits.", 6.5),
    ("p", "**Logistic regression was our best model.** It caught 80% of the late flights in the test months "
          "(recall 0.80), with precision 0.36, F1 0.50 and ROC-AUC 0.69 (Table 7, Figure F6c). The baseline is "
          "\"right\" 72.5% of the time but catches none of the late flights. Logistic regression's accuracy is "
          "lower (0.56) because the class weights make it flag a lot of on-time flights as late, which is the "
          "trade-off we chose so that it actually catches late flights."),
    ("figure", FIG + "F6b_confusion_matrices.png", "Figure F6b. Confusion matrices on the 100,000 test flights. "
     "Rows are what actually happened, columns are what the model predicted, and the percentages are of each "
     "row.", 5.8),
    ("p", "The confusion matrices (Figure F6b) show the trade-off between the two models. Out of 27,529 late "
          "flights in the sample, logistic regression caught 22,017 and kNN caught 18,398. kNN flagged fewer "
          "on-time flights as late (29,977 vs. 38,706), which is why its precision is a little higher."),
    ("figure", FIG + "knn_cv.png", "Figure F6d. Choosing k for kNN: mean ROC-AUC over 5-fold cross-validation "
     "(error bars are one standard deviation). The circle marks the best k.", 4.2),
    ("p", "**kNN did not beat logistic regression.** Cross-validation picked k = 301 (CV ROC-AUC 0.661), and the "
          "scores barely changed past k = 101 (Figure F6d). On the test sample kNN was slightly worse than "
          "logistic regression on every measure except precision. It was also much slower: kNN took about 70 "
          "seconds to predict 100,000 flights, while logistic regression predicted all 1.2 million in under a "
          "second. So the simpler model is good enough here."),
    ("figure", FIG + "F6a_odds_ratios.png", "Figure F6a. Logistic regression odds ratios for the 10 factors that "
     "raise the odds of a late arrival the most (orange) and the 8 that lower them the most (blue), compared to "
     "a Southwest flight between two smaller airports leaving at 7 AM on a Monday in the spring. The x-axis uses "
     "a log scale.", 5.6),
    ("p", "**Departure time matters most** (Figure F6a). Flights leaving between 4 and 8 PM have about 3 times "
          "the odds of arriving late compared to a 7 AM flight, and leaving at 5 or 6 AM lowers the odds by about "
          "a quarter to a third. This matches the heatmap in F2. Airline and day also matter: Envoy, United, "
          "Republic and Delta have 33-43% lower odds than Southwest, and Tuesday and Wednesday flights have about "
          "27% lower odds than Monday flights. Flying into San Francisco (SFO) has about 2.3 times the odds "
          "compared to smaller airports, which is the biggest airport effect. That is probably because of SFO's "
          "runway limits in bad weather, though our data can't confirm that. The model compares airlines after "
          "accounting for the hour, day, season and airports, so its airline order is not exactly the same as "
          "the raw percentages in F3."),
    ("p", "To show how a traveler could use the model, we compared four example flights (Table 8). Because the "
          "class weights shift every prediction by the same amount, we undid that shift so these are real-world "
          "chances."),
    ("table", ["Example flight", "Chance of arriving 15+ min late"], [
        ["Delta, Atlanta to New York LaGuardia, Tuesday 7 AM, fall", "11%"],
        ["Delta, Atlanta to New York LaGuardia, Sunday 7 PM, summer", "47%"],
        ["JetBlue, Orlando to New York JFK, Sunday 7 PM, summer", "48%"],
        ["Alaska, Seattle to San Francisco, Wednesday 6 AM, spring", "13%"],
     ], "Table 8. Predicted chance of a late arrival for four example flights.", [4.5, 1.8]),

    # ------------------------------------------------------------------ 5
    ("h2", "5. Discussion"),
    ("p", "The EDA and the model tell the same story. Delays snowball through the day: the departure hour is the "
          "strongest factor in the model, the heatmap shows the late rate climbing from about 10% at 6 AM to "
          "26-40% in the evening, and late-arriving aircraft are the biggest cause of delay minutes. Since the "
          "same plane usually flies several legs a day, a delay in the morning gets passed along to every flight "
          "after it. That also helps explain why a late departure is such a strong warning sign (Q5) and why "
          "crowded hubs like O'Hare and LaGuardia have some of the worst delays (Q3)."),
    ("p", "For travelers, the most useful result is also the simplest one. The same Delta flight from Atlanta to "
          "LaGuardia goes from about an 11% chance of being late on a Tuesday morning in the fall to about 47% on "
          "a Sunday evening in the summer. Picking an early, midweek flight is the easiest way to avoid a delay, "
          "and in our model the time you fly matters more than the airline: the best and worst departure hours "
          "differ by almost 5 times in odds (0.64 at 5 AM vs. 3.03 at 7 PM), while the best and worst airlines "
          "differ by about 2 times (0.57 for Envoy vs. 1.15 for Allegiant). For airlines, late aircraft and carrier problems "
          "together cause about 73% of delay minutes, and both are things they can partly control, for example "
          "with more buffer time between flights later in the day."),
    ("p", "Logistic regression did as well as kNN while being much faster and easier to explain. The patterns we "
          "found look mostly additive (a bad hour, plus a busy airport, plus a summer Sunday), and logistic "
          "regression handles that kind of pattern well, so kNN's extra flexibility didn't buy us much."),

    # ------------------------------------------------------------------ 6
    ("h2", "6. Limitations"),
    ("bullets", [
        "**Only booking-time information.** We purposely left out anything a traveler can't know when booking, "
        "so an ROC-AUC of about 0.69 is about what we expected. Most delays come from things like that day's "
        "weather, a late inbound plane or crew problems, which can't be known weeks ahead.",
        "**Many false alarms.** Because of the class weights, the model flags a lot of on-time flights as late "
        "(precision 0.36). It works better for ranking flights from more to less risky than as a strict yes/no "
        "prediction.",
        "**No real weather data.** The dataset doesn't include weather, so we had to rely on the delay causes "
        "the airlines report, and normal bad weather is counted under the National Aviation System.",
        "**Test months.** July and August are the worst delay months of the year (27.6% late in the test set vs. "
        "21.7% in training), and the only summer month the model saw in training was June. Results could be "
        "different in other seasons.",
        "**Sampling for kNN.** kNN was trained on 200,000 flights and tested on 100,000 because of how slow it "
        "is. Logistic regression's results on the full test set and on the sample were almost the same (ROC-AUC "
        "0.689 vs. 0.688), so the sample seems representative.",
        "**One year of data and the 30 busiest airports.** Smaller airports were grouped as \"Other,\" and a "
        "single year could include unusual events. We also didn't get to our stretch goals (k-Means clustering of "
        "airports and a time series of daily delays).",
    ]),

    # ------------------------------------------------------------------ 7
    ("h2", "7. Conclusion"),
    ("p", "More than one in five U.S. flights arrives 15 or more minutes late, and the timing of the flight explains a "
          "lot of it. Delays build up over the day, peak in the summer and in December, are worst at crowded hubs "
          "like O'Hare and LaGuardia, and come mostly from late-arriving aircraft and airline problems rather than "
          "extreme weather. Using only what a traveler knows when booking, our logistic regression model caught 80% "
          "of late flights in the test months and ranked flights by risk much better than chance (ROC-AUC 0.69), "
          "and kNN did not improve on it. The practical takeaway is that a morning, midweek flight has much lower "
          "odds of being late than an evening or Sunday flight, and the time you fly matters more than the "
          "airline you choose."),

    ("h2", "Team Contributions"),
    ("p", "Following our check-in plan, Gary did the data import, cleaning and tidying (notebook 01), the EDA for "
          "Q1 and Q2 (F1-F3), and the logistic regression and odds ratios (F6a). Jude did the dataset documentation "
          "and citations, the EDA for Q3-Q5 (T1, F4, F5), and the kNN model, cross-validation, confusion matrices "
          "and model comparison (F6b-F6d). We met twice a week to review each other's work and check that the "
          "notebooks run, and we worked on the report and presentation together."),

    ("h2", "References"),
    ("refs", [
        "Bureau of Transportation Statistics. (2026). *Reporting Carrier On-Time Performance (1987-present)* "
        "[Data set]. U.S. Department of Transportation. https://www.transtats.bts.gov/ONTIME/",
        "Ball, M., Barnhart, C., Dresner, M., Hansen, M., et al. (2010). *Total delay impact study: A "
        "comprehensive assessment of the costs and impacts of flight delay in the United States*. NEXTOR.",
        "Airlines for America. (n.d.). *U.S. passenger carrier delay costs*. "
        "https://www.airlines.org/dataset/u-s-passenger-carrier-delay-costs/",
        "Bureau of Transportation Statistics. (n.d.). *Understanding the reporting of causes of flight delays "
        "and cancellations*. https://www.bts.gov/topics/airlines-and-airports/"
        "understanding-reporting-causes-flight-delays-and-cancellations",
        "Wickham, H. (2014). Tidy data. *Journal of Statistical Software, 59*(10), 1-23. "
        "https://doi.org/10.18637/jss.v059.i10",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine learning in Python. "
        "*Journal of Machine Learning Research, 12*, 2825-2830.",
    ]),
]
