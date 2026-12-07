"""
SafeRoad Insurance synthetic dataset generator
----------------------------------------------
Creates a SQLite database (saferoad.db) plus CSV exports with 3 tables:
  policies, claims, renewals

SafeRoad is a FICTIONAL Nigerian motor insurer. All data is simulated.

Planted patterns (so your SQL analysis has real findings to uncover):
  1. Motorcycles and Commercial Vehicles claim far more often, but premiums
     are priced almost the same as for private cars -> loss ratio > 100%
  2. Lagos and Rivers have much more theft; Lagos has the highest frequency
  3. Drivers under 25 claim about 1.7x as often as drivers aged 25-60
  4. About 60 "early claims": big comprehensive claims within 30 days of
     policy start, mostly on Agent-sold policies (possible fraud signal)
  5. Rivers settles claims about 40% slower; injury and theft claims are slowest
  6. Renewal drops sharply after a big premium increase, a slow settlement
     (> 30 days) or a rejected claim

Definitions:
  Loss ratio   = paid claims / annual premium written (simplified)
  Policy year  = 12 months from start_date; all claims fall inside it
  Open claim   = not yet settled by the data cut-off date (30 Nov 2026);
                 paid_amount_ngn and settlement_days are NULL for these

Requirements: pip install numpy pandas
Run:          python generate_saferoad_data.py
"""
import sqlite3
import numpy as np
import pandas as pd

SEED = 7
N_POLICIES = 8_000
START = pd.Timestamp("2025-01-01")
LAST_START = pd.Timestamp("2025-11-30")
CUTOFF = pd.Timestamp("2026-11-30")
N_SUSPICIOUS = 60

rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------- policies
states = ["Lagos", "Abuja", "Rivers", "Oyo", "Kano"]
vehicle_types = ["Private Car", "Commercial Vehicle", "Motorcycle", "Bus/Minibus"]
n = N_POLICIES

state = rng.choice(states, n, p=[0.38, 0.20, 0.15, 0.14, 0.13])
vtype = rng.choice(vehicle_types, n, p=[0.55, 0.20, 0.15, 0.10])

age = np.clip(rng.normal(38, 11, n), 18, 75).round().astype(int)
moto = vtype == "Motorcycle"
age[moto] = np.clip(rng.normal(30, 8, moto.sum()), 18, 65).round().astype(int)
veh_age = np.clip(rng.gamma(3.0, 2.5, n).round(), 0, 20).astype(int)

p_comp = pd.Series(vtype).map({"Private Car": 0.55, "Commercial Vehicle": 0.25,
                               "Motorcycle": 0.10, "Bus/Minibus": 0.30}).to_numpy()
cover = np.where(rng.random(n) < p_comp, "Comprehensive", "Third Party")
channel = rng.choice(["Agent", "Broker", "Bancassurance", "Online"], n,
                     p=[0.35, 0.25, 0.20, 0.20])

start = START + pd.to_timedelta(rng.integers(0, (LAST_START - START).days + 1, n), unit="D")
end = start + pd.Timedelta(days=364)

median_si = pd.Series(vtype).map({"Private Car": 6_000_000, "Commercial Vehicle": 9_000_000,
                                  "Motorcycle": 800_000, "Bus/Minibus": 7_000_000}).to_numpy()
si = rng.lognormal(np.log(median_si), 0.5) * np.maximum(1 - 0.04 * veh_age, 0.3)
si = np.maximum(np.round(si / 50_000) * 50_000, 200_000)

# Comprehensive premium is ~7% of sum insured whatever the vehicle (the
# pricing flaw); third-party premium is a flat amount by vehicle type.
comp_rate = pd.Series(vtype).map({"Private Car": 0.068, "Commercial Vehicle": 0.068,
                                  "Motorcycle": 0.073, "Bus/Minibus": 0.068}).to_numpy()
tp_flat = pd.Series(vtype).map({"Private Car": 25_000, "Commercial Vehicle": 45_000,
                                "Motorcycle": 18_000, "Bus/Minibus": 35_000}).to_numpy()
premium = np.where(cover == "Comprehensive",
                   np.maximum(si * comp_rate * rng.uniform(0.9, 1.1, n), 40_000),
                   tp_flat * rng.uniform(0.95, 1.05, n))
premium = np.round(premium / 100) * 100

policies = pd.DataFrame({
    "policy_id": [f"P{str(i + 1).zfill(6)}" for i in range(n)],
    "customer_age": age,
    "state": state,
    "vehicle_type": vtype,
    "vehicle_age_years": veh_age,
    "cover_type": cover,
    "channel": channel,
    "start_date": start.strftime("%Y-%m-%d"),
    "end_date": end.strftime("%Y-%m-%d"),
    "sum_insured_ngn": si,
    "annual_premium_ngn": premium,
})

# ------------------------------------------------------------------- claims
veh_mult = pd.Series(vtype).map({"Private Car": 1.0, "Commercial Vehicle": 1.9,
                                 "Motorcycle": 2.0, "Bus/Minibus": 1.5}).to_numpy()
age_mult = np.where(age < 25, 1.7, np.where(age > 60, 1.25, 1.0))
state_mult = pd.Series(state).map({"Lagos": 1.35, "Rivers": 1.10, "Abuja": 1.0,
                                   "Oyo": 0.85, "Kano": 0.95}).to_numpy()
cover_mult = np.where(cover == "Comprehensive", 1.15, 0.25)
lam = 0.14 * veh_mult * age_mult * state_mult * cover_mult

comp_types = ["Accident Damage", "Windscreen/Minor", "Theft",
              "Third-Party Property", "Third-Party Injury", "Fire"]
comp_p = np.array([0.45, 0.20, 0.14, 0.10, 0.07, 0.04])
tp_types = ["Third-Party Property", "Third-Party Injury"]
tp_p = np.array([0.60, 0.40])

settle_median = {"Accident Damage": 14, "Windscreen/Minor": 6, "Theft": 28,
                 "Third-Party Property": 18, "Third-Party Injury": 40, "Fire": 30}


def claim_amount(ctype, sum_insured):
    if ctype == "Accident Damage":
        return sum_insured * np.clip(rng.lognormal(np.log(0.10), 0.8), 0.01, 0.9)
    if ctype == "Windscreen/Minor":
        return rng.lognormal(np.log(120_000), 0.5)
    if ctype == "Theft":
        return sum_insured * rng.uniform(0.7, 1.0)
    if ctype == "Fire":
        return sum_insured * rng.uniform(0.4, 1.0)
    if ctype == "Third-Party Property":
        return rng.lognormal(np.log(250_000), 0.8)
    return rng.lognormal(np.log(600_000), 0.9)  # Third-Party Injury


rows = []
for i in range(n):
    k = rng.poisson(lam[i])
    for _ in range(k):
        if cover[i] == "Comprehensive":
            p = comp_p.copy()
            p[2] *= 1.8 if state[i] in ("Lagos", "Rivers") else 0.6  # theft hotspots
            ctype = rng.choice(comp_types, p=p / p.sum())
        else:
            ctype = rng.choice(tp_types, p=tp_p)
        loss = start[i] + pd.Timedelta(days=int(rng.integers(0, 365)))
        rows.append((i, loss, ctype, claim_amount(ctype, si[i]), False))

# Suspicious early claims
elig = np.where((cover == "Comprehensive") & (si >= 3_000_000))[0]
agent_pool = elig[channel[elig] == "Agent"]
other_pool = elig[channel[elig] != "Agent"]
n_agent = int(N_SUSPICIOUS * 0.8)
sus = np.concatenate([rng.choice(agent_pool, n_agent, replace=False),
                      rng.choice(other_pool, N_SUSPICIOUS - n_agent, replace=False)])
for i in sus:
    loss = start[i] + pd.Timedelta(days=int(rng.integers(3, 31)))
    ctype = rng.choice(["Theft", "Accident Damage"], p=[0.6, 0.4])
    rows.append((i, loss, ctype, si[i] * rng.uniform(0.85, 1.0), True))

c = pd.DataFrame(rows, columns=["pi", "loss_date", "claim_type", "claim_amount_ngn", "sus"])
c = c.sort_values("loss_date").reset_index(drop=True)

lag_days = np.where(c.claim_type == "Theft", 1, rng.exponential(3, len(c))).astype(int)
c["reported_date"] = (c.loss_date + pd.to_timedelta(lag_days, unit="D")).clip(upper=CUTOFF)
c["claim_amount_ngn"] = (c.claim_amount_ngn / 1000).round() * 1000

days = np.array([rng.lognormal(np.log(settle_median[t]), 0.5) for t in c.claim_type])
days = days * np.where(state[c.pi] == "Rivers", 1.4, 1.0)
days = days * np.where(c.claim_amount_ngn > 1_500_000, 1.5, 1.0)
days = np.maximum(days.round(), 1).astype(int)

p_reject = np.where(c.sus, 0.25, 0.09)
rejected = rng.random(len(c)) < p_reject
settled = c.reported_date + pd.to_timedelta(days, unit="D")
is_open = settled > CUTOFF

status = np.where(is_open, "Open", np.where(rejected, "Rejected", "Paid"))
paid = np.where(status == "Paid",
                (c.claim_amount_ngn * rng.uniform(0.65, 0.90, len(c)) / 1000).round() * 1000,
                np.where(status == "Rejected", 0, np.nan))

claims = pd.DataFrame({
    "claim_id": [f"C{str(j + 1).zfill(6)}" for j in range(len(c))],
    "policy_id": policies.policy_id.to_numpy()[c.pi],
    "loss_date": c.loss_date.dt.strftime("%Y-%m-%d"),
    "reported_date": c.reported_date.dt.strftime("%Y-%m-%d"),
    "claim_type": c.claim_type,
    "claim_amount_ngn": c.claim_amount_ngn,
    "paid_amount_ngn": paid,
    "status": status,
    "settlement_days": np.where(is_open, np.nan, days),
})

# ----------------------------------------------------------------- renewals
n_claims = np.bincount(c.pi, minlength=n)
slow = np.zeros(n, dtype=bool)
rej = np.zeros(n, dtype=bool)
for pi_, st, d in zip(c.pi, status, days):
    if st == "Paid" and d > 30:
        slow[pi_] = True
    if st == "Rejected":
        rej[pi_] = True

chg = np.where(n_claims > 0, rng.uniform(8, 35, n), rng.uniform(-5, 5, n)).round(1)
p_renew = (0.75
           - np.where(chg > 20, 0.20, 0)
           - np.where(slow, 0.15, 0)
           - np.where(rej, 0.15, 0)
           + np.where(n_claims == 0, 0.05, 0)
           + np.where(channel == "Bancassurance", 0.08, 0)
           - np.where(channel == "Online", 0.05, 0))
p_renew = np.clip(p_renew, 0.05, 0.95)
renewed = rng.random(n) < p_renew

renewals = pd.DataFrame({
    "policy_id": policies.policy_id,
    "renewal_due_date": (end + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
    "premium_change_pct": chg,
    "renewal_premium_ngn": np.round(premium * (1 + chg / 100) / 100) * 100,
    "renewed": np.where(renewed, "Yes", "No"),
})

# ------------------------------------------------------------------- output
con = sqlite3.connect("saferoad.db")
policies.to_sql("policies", con, if_exists="replace", index=False)
claims.to_sql("claims", con, if_exists="replace", index=False)
renewals.to_sql("renewals", con, if_exists="replace", index=False)
con.execute("CREATE INDEX IF NOT EXISTS ix_claims_policy ON claims(policy_id)")
con.execute("CREATE INDEX IF NOT EXISTS ix_renew_policy ON renewals(policy_id)")
con.commit()
con.close()

policies.to_csv("policies.csv", index=False)
claims.to_csv("claims.csv", index=False)
renewals.to_csv("renewals.csv", index=False)

# Quick sanity summary
m = claims.merge(policies, on="policy_id")
prem_by = policies.groupby("vehicle_type").annual_premium_ngn.sum()
paid_by = m.groupby("vehicle_type").paid_amount_ngn.sum()
print(f"policies: {len(policies)} | claims: {len(claims)} | renewals: {len(renewals)}")
print(f"overall loss ratio: {paid_by.sum() / prem_by.sum():.1%}")
for v in vehicle_types:
    print(f"  loss ratio {v:<20}: {paid_by.get(v, 0) / prem_by[v]:.1%}")
early = (pd.to_datetime(m.loss_date) - pd.to_datetime(m.start_date)).dt.days <= 30
print(f"claims within 30 days of start: {early.sum()}")
print(f"overall renewal rate: {(renewals.renewed == 'Yes').mean():.1%}")
hi = renewals.premium_change_pct > 20
print(f"renewal rate with premium rise >20%: {(renewals[hi].renewed == 'Yes').mean():.1%} | "
      f"otherwise: {(renewals[~hi].renewed == 'Yes').mean():.1%}")
