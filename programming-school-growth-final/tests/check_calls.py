from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
df = pd.read_excel(root / "data/processed/calls_cleaned.xlsx", dtype={"id": "string", "contactid": "string"})
assert df.shape == (92617, 10)
assert df.contactid.isna().sum() == 3802
assert df.call_duration_in_seconds.isna().sum() == 79
assert (df.call_duration_in_seconds == 0).sum() == 19912
assert (df.call_duration_in_seconds < 0).sum() == 0
assert df.call_status.notna().all() and df.outgoing_call_status.notna().all()
assert not {"dialled_number", "tag"} & set(df.columns)
print("Calls checks passed")
