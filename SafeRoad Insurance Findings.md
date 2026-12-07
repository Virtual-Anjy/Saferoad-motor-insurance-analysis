**SafeRoad Insurance: Findings**



SafeRoad is a fictional Nigerian motor insurer. All data is simulated: 8,000 policies written in 2025, with claims and renewals observed to 30 November 2026. The full queries are in `analysis.sql`.



Key terms

\- Loss ratio: claims paid divided by premium written. Above 100% means the segment loses money.

\- Claim frequency: claims per 100 policies.

\- Claim severity: the average size of a paid claim.



&#x20;Q1: Portfolio health



Question: Which vehicle segments are profitable and which are losing money?



Finding: Only Private Cars are profitable (loss ratio 65.7%). Motorcycles lose the most at 162.4%, followed by Commercial Vehicles (110.3%) and Buses (107.6%). Claim frequency is similar across vehicle types (13-16 claims per 100 policies), so the gap comes from pricing: the average Motorcycle premium is about ₦21,900 against an average paid claim of ₦295,000.



&#x20;Q2a: Risk by vehicle type and cover type



Question: Which exact segments, combining vehicle type and cover type, lose the most money?



Finding: Motorcycles are the weakest segment on both cover types: Comprehensive at 225.6% (only 131 policies, so a small sample) and Third Party at 139.5% (1,083 policies, the larger problem). Commercial Vehicle Comprehensive (118.7%) and Bus/Minibus Comprehensive (110.0%) also lose money. Private Car cover is profitable on both cover types (65.0% and 76.7%). Comprehensive policies claim far more often than Third Party (22-52 vs 4-9 claims per 100 policies).



&#x20;Q2b: Risk by state



Question: Which states are unprofitable?



Finding: Lagos is the only state with a loss ratio above 100% (105.5%). It holds 39% of policies but produces 47% of claims, with 17.8 claims per 100 policies against 11.2-14.4 elsewhere. The other four states are profitable at 60-73%.



&#x20;Q2c: Claim frequency by driver age



Question: Do younger drivers claim more often?



Finding: Drivers under 25 claim far more often: 22.5 claims per 100 policies, about 1.7x the 13.3-13.7 seen in every other age band. The over-60 band is small (117 policies), so its figure is less reliable.



&#x20;Q3a: Settlement speed by state



Question: Which states are slowest at settling claims?



Finding: Rivers is the slowest state: claims take 36.0 days on average versus 23.4-26.7 elsewhere, and 42.0% take over 30 days (24-32% in other states). Rejection rates are similar across states (8.6-10.2%), so the delay is operational, not a difference in claim decisions.



&#x20;Q3b: Settlement speed by claim type



Question: Which claim types take longest to settle, compared with the portfolio average?



Finding: Third-Party Injury (50.0 days), Theft (47.6) and Fire (43.2) take about 1.6-1.8x the portfolio average of 27.1 days, with roughly 3 in 4 taking over 30 days. Windscreen/Minor claims settle in 7.2 days.



&#x20;Q4a: Early large claims by sales channel



Question: Which sales channels produce suspicious early claims? (A flagged claim is a loss within 30 days of the policy start that is at least 80% of the sum insured.)



Finding: Agent-sold policies produce 52 of the 70 flagged early claims (74.3%), at 18.7 per 1,000 policies versus 1.8-6.3 for the other channels: about 3x Online and 7-10x Broker and Bancassurance.



&#x20;Q4b: Cost of early large claims



Question: How much do flagged claims cost, and how are they handled compared with other claims?



Finding: The 70 flagged claims are only 6% of all claims but account for ₦201.6M, or 20.4% of all claims paid. Their average claim is ₦5.08M against ₦1.01M for other claims, and 24.3% are rejected versus 8.7%. A flag is a trigger for review, not proof of fraud.



Recommendation: manually review large claims in the first 30 days and add extra verification for Agent-sold comprehensive policies.



&#x20;Q5a: Renewal rate by premium change



Question: How much does a premium increase reduce renewals, and how much premium is lost?



Finding: Renewal drops sharply once the quoted increase passes 20%: 48.5% renew, against 80-82% for decreases or increases up to 10%. The 585 policies in that band cost ₦97.7M in lost renewal premium, about 31% of the ₦320M lost across all non-renewals.



&#x20;Q5b: Renewal rate by claim experience



Question: Do slow settlements and rejected claims make customers leave?



Finding: Customers with no claims renew at 81.1%. A claim settled quickly drops that to 67.4%, a settlement taking over 30 days to 46.6%, and a rejected claim to 39.3%. Claim experience and large premium increases are the two strongest drivers of non-renewal in this data. Customers who claim also receive the biggest increases, so the two effects cannot be fully separated.



&#x20;Q5c: Renewal rate by sales channel



Question: Which channels keep customers best?



Finding: Bancassurance retains best (86.7%) and Online worst (73.4%), with Broker (77.1%) and Agent (76.5%) in nbetween.

