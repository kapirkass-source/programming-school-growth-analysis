from pathlib import Path
import pandas as pd
from math import isclose
root = Path(__file__).resolve().parents[1]
df = pd.read_excel(root / 'data/processed/spend_cleaned.xlsx')
assert df.shape == (19862, 8)
assert isclose(df.spend.sum(), 149523.45, rel_tol=0, abs_tol=0.005)
assert df.impressions.sum() == 51079010
assert df.clicks.sum() == 498455
assert df.campaign.isna().sum() == 0
assert df.adgroup.isna().sum() == df.ad.isna().sum() == 5911
print('Spend checks passed')
