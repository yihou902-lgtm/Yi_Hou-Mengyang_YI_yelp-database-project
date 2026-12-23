# Yelp BI report tables

Selected rows from the adjacent CSV files. Blank values indicate no prior observation.

## Q5 · Opportunity candidates in active markets

| Business Name | City | Category | Avg Rating | Review Count | Market Avg Rating | Market Opportunity | Underrecognized Business |
|---|---|---|---|---|---|---|---|
| Buendia Breakfast & Lunch Cafe | Tucson | Restaurants | 5.00 | 23 | 3.53 | 1 | 1 |
| The Black Cat Tavern On 12th | Philadelphia | Nightlife | 4.86 | 42 | 3.60 | 1 | 1 |
| Petite Street | Reno | Restaurants | 5.00 | 37 | 3.60 | 1 | 1 |
| Bad Brother | Philadelphia | American (Traditional) | 4.80 | 97 | 3.44 | 1 | 1 |
| Peachtree Grill | Nashville | American (Traditional) | 4.89 | 71 | 3.54 | 1 | 1 |

## Q6 · Restaurant complaints and annual ratings

| Business Name | Negative Percentage | Negative Rank | Review Year | Yearly Review Count | Yearly Avg Rating | Rating Change |
|---|---|---|---|---|---|---|
| McDonald's | 100.00 | 1 | 2012 | 2 | 1.50 |  |
| McDonald's | 100.00 | 1 | 2013 | 1 | 2.00 | 0.50 |
| McDonald's | 100.00 | 1 | 2015 | 1 | 1.00 | -1.00 |
| McDonald's | 100.00 | 1 | 2016 | 6 | 1.00 | 0.00 |
| McDonald's | 100.00 | 1 | 2017 | 2 | 1.50 | 0.50 |
| McDonald's | 100.00 | 1 | 2018 | 6 | 1.33 | -0.17 |
| McDonald's | 100.00 | 1 | 2019 | 4 | 1.00 | -0.33 |
| McDonald's | 100.00 | 1 | 2020 | 4 | 1.00 | 0.00 |

## Q7 · Philadelphia annual ratings and weighted subtotals

| Category | Review Year | Review Count | Avg Rating |
|---|---|---|---|
| Food | 2019 | 28182 | 3.97 |
| Food | 2020 | 14252 | 3.97 |
| Food | 2021 | 14819 | 3.98 |
| Food | 2022 | 750 | 3.98 |
| Food | All Years | 271241 | 3.91 |
| Restaurants | 2019 | 72203 | 3.89 |
| Restaurants | 2020 | 34901 | 3.92 |
| Restaurants | 2021 | 36783 | 3.88 |
| Restaurants | 2022 | 1855 | 3.92 |
| Restaurants | All Years | 687499 | 3.81 |

## Q8 · Highest composite scores

| Business Name | City | Avg Rating | Review Count | Rating Stddev | Quality Score |
|---|---|---|---|---|---|
| Sustainable Wine Tours | Santa Barbara | 4.98 | 365 | 0.23 | 0.9062 |
| Walls Jewelry Repairing | Nashville | 5.00 | 114 | 0 | 0.9061 |
| ella & louie flowers | Santa Barbara | 5.00 | 104 | 0 | 0.9041 |
| Drink & Learn | New Orleans | 5.00 | 90 | 0 | 0.9009 |
| Steves iPhone Repair | Cherry Hill | 5.00 | 78 | 0 | 0.8977 |

## Local execution in seconds

| Query | Optimized Seconds | Rows | Baseline Seconds | Ordered Match |
|---|---|---|---|---|
| q5 | 48.695 | 100 | 133.808 | yes |
| q6 | 35.114 | 84 | 45.457 | yes |
| q7 | 26.753 | 38 | 30.152 | yes |
| q8 | 17.96 | 100 | 43.432 | yes |
