import numpy as np, pandas as pd, datetime as dt, sys
rng = np.random.default_rng(42)
out = sys.argv[1]
N = 90
end = dt.date(2026, 12, 14)
dates = [end - dt.timedelta(days=N - 1 - i) for i in range(N)]
d = np.arange(N)
dow = np.array([{5: 0.91, 6: 0.88, 4: 1.03}.get(x.weekday(), 1.0) for x in dates])
def nz(sd=0.03): return np.exp(rng.normal(0, sd, N))
# Quarter B targets: requests bn, bid rate, timeout, impressions m, spend, margin
T = {'Buyer 1': (41, .25, .03, 775, 1240000, .21),
     'Buyer 2': (36, .20, .05, 767, 920000, .19),
     'Buyer 3': (45, .28, .04, 1100, 1650000, .13),
     'Buyer 4': (26, .18, .06, 455, 587400, 114800/587400),
     'Buyer 5': (22, .22, .11, 240, 451200, 90400/451200),
     'Buyer 6': (12, .26, .03, 224, 280000, .21)}
rows = []
for b, (REQ, BR, TO, IMP, SP, M) in T.items():
    trend = np.ones(N); br = np.full(N, BR); to = np.full(N, TO); w = np.ones(N); m = np.full(N, M)
    ecpm = np.full(N, SP / (IMP * 1000))
    if b == 'Buyer 1': trend = 1 + 0.08 * d / (N - 1)
    if b == 'Buyer 4': trend = 1 + 0.04 * d / (N - 1)
    if b == 'Buyer 3':
        trend = 0.6 + 0.8 * d / (N - 1)
        br = 0.24 + 0.075 * d / (N - 1)
    if b == 'Buyer 5':
        ramp = np.sqrt(np.clip((d - 10) / (N - 1 - 10), 0, 1))
        k = (TO - .04) / ramp.mean(); to = .04 + k * ramp
        k2 = (.30 - BR) / ramp.mean(); br = .30 - k2 * ramp
        b5_imp = np.where(d < 20, 1.12, 1.12 - 0.36 * (d - 20) / (N - 1 - 20))
        b5_spend = 1.05 - 0.10 * d / (N - 1)
    if b == 'Buyer 6':
        pre = d < 7
        trend = np.where(pre, 2.83, 1.0)
        br = np.where(pre, .12, .26); to = np.where(pre, .04, .03)
        w = np.where(pre, 1.0, 0.776); m = np.where(pre, .18, .21)
    req = trend * dow * nz(.025)
    req = req / req.sum() * REQ
    br = np.clip(br * nz(.02), 0.01, 0.9)
    to = np.clip(to * nz(.04), 0.001, 0.6)
    imp = req * br * (1 - to) * w * nz(.02)
    if b == 'Buyer 5': imp = b5_imp * dow * nz(.02)
    imp = imp / imp.sum() * IMP
    if b == 'Buyer 5':
        spend = b5_spend * dow * nz(.02); spend = spend / spend.sum() * SP
    else:
        spend = imp * 1000 * ecpm * nz(.012); spend = spend / spend.sum() * SP
    mm = m + rng.normal(0, 0.003, N)
    gp = spend * mm
    gp_target = SP * M
    gp += (gp_target - gp.sum()) * spend / spend.sum()
    payout = spend - gp
    for i in range(N):
        rows.append((dates[i].isoformat(), b, round(req[i], 5), round(br[i], 4), round(to[i], 4),
                     round(imp[i], 4), round(spend[i], 2), round(payout[i], 2)))
df = pd.DataFrame(rows, columns=['date', 'buyer', 'bid_requests_bn', 'bid_rate', 'timeout_rate',
                                 'impressions_m', 'buyer_spend_usd', 'publisher_payout_usd'])
df.sort_values(['date', 'buyer']).to_csv(out, index=False)
g = df.groupby('buyer').agg(req=('bid_requests_bn', 'sum'), imp=('impressions_m', 'sum'),
                            spend=('buyer_spend_usd', 'sum'), pay=('publisher_payout_usd', 'sum'),
                            br=('bid_rate', 'mean'), to=('timeout_rate', 'mean'))
g['gp'] = g.spend - g.pay; g['m'] = g.gp / g.spend
print(g.round(3)); print('total gp', g.gp.sum(), 'spend', g.spend.sum())
