from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from load_dataset import load_dataset
from crm_analytics_helpers import prepare_deals
x, _ = load_dataset('deals')
y = prepare_deals(x)
assert x.shape == (19818, 25)
assert y.is_paid_effective.sum() == 837
assert round(y.actual_payment.sum(), 2) == 3381555.61
assert (y.is_paid_effective & y.contact_name.isna()).sum() == 8
assert round(y.loc[y.contact_name.isna(), 'actual_payment'].sum(), 2) == 31850
assert y.loc[y.is_paid_effective, 'contact_name'].nunique() == 825
print('Deals checks passed')
