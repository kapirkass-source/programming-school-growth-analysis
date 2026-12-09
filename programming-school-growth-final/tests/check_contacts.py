from pathlib import Path
import pandas as pd
root = Path(__file__).resolve().parents[1]
df = pd.read_excel(root / 'data/processed/contacts_cleaned.xlsx', dtype={'id': 'string'})
assert df.shape == (18548, 4)
assert df.id.nunique() == 18548
assert df.isna().sum().to_dict() == {'id': 0, 'contact_owner_name': 0, 'created_time': 0, 'modified_time': 0}
assert df.duplicated().sum() == 0
print('Contacts checks passed')
