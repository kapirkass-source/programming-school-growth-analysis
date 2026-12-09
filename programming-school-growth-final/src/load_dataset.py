"""Загрузка исходных и очищенных Excel-датасетов по конфигурации.

Исходный файл: load_dataset('deals', folder=RAW, config=dataset_config).
Очищенный файл: load_dataset('deals').
Другая папка с очищенными файлами:
load_dataset('deals', folder=other_folder, source='processed').

Загрузчик восстанавливает типы, но не удаляет строки, не заполняет пропуски
и не переименовывает столбцы. Правила очистки остаются в ноутбуках.
"""

from collections import Counter
from copy import deepcopy
from pathlib import Path
import pickle

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW = PROJECT_ROOT / 'data' / 'raw'
PROCESSED = PROJECT_ROOT / 'data' / 'processed'

TYPE_KEYS = (
    'str_cols', 'date_cols', 'date_time_cols', 'float_cols',
    'int_cols', 'bool_cols', 'timedelta_cols',
)


def clean_number(value):
    """Убирает знак евро и пробелы, преобразует европейскую десятичную запятую."""
    if not isinstance(value, str):
        return value
    value = (value.replace('€', '').replace('\u00a0', '')
             .replace('\u202f', '').replace(' ', '').strip())
    if not value:
        return pd.NA
    if ',' in value:
        value = value.replace('.', '').replace(',', '.')
    return value


def _column_aliases(column, renaming):
    """Поддержка исходного и нормализованного названия без изменения заголовков."""
    canonical = renaming.get(column, column)
    return list(dict.fromkeys(
        [column, canonical]
        + [old for old, new in renaming.items() if new == canonical]
    ))


def _resolve_types(columns, config):
    renaming = config.get('renaming', {})
    resolved = {}
    missing = []
    for key in TYPE_KEYS:
        resolved[key] = []
        for column in config.get(key, []):
            actual = next((alias for alias in _column_aliases(column, renaming)
                           if alias in columns), None)
            if actual is None:
                missing.append(column)
            else:
                resolved[key].append(actual)
    if missing:
        raise ValueError(f'В файле отсутствуют столбцы из конфигурации: {sorted(set(missing))}')
    counts = Counter(col for names in resolved.values() for col in names)
    duplicates = sorted(col for col, count in counts.items() if count > 1)
    if duplicates:
        raise ValueError(f'Столбцы повторяются в настройках типов: {duplicates}')
    return resolved


def apply_dataset_types(df, config):
    """Возвращает копию таблицы с типами из конфига; сам конфиг не изменяет."""
    result = df.copy()
    columns = _resolve_types(result.columns, config)
    for col in columns['str_cols']:
        result[col] = result[col].astype('string')
    for key in ['date_cols', 'date_time_cols']:
        for col in columns[key]:
            result[col] = pd.to_datetime(result[col], dayfirst=True, errors='raise')
            if key == 'date_cols':
                result[col] = result[col].dt.normalize()
    for key, dtype in [('float_cols', 'Float64'), ('int_cols', 'Int64')]:
        for col in columns[key]:
            values = result[col].map(clean_number) if key == 'float_cols' else result[col]
            result[col] = pd.to_numeric(values, errors='raise').astype(dtype)
    bool_mapping = {
        'true': True, 'false': False, 'yes': True, 'no': False,
        'да': True, 'нет': False, '1': True, '0': False,
        '1.0': True, '0.0': False,
    }
    for col in columns['bool_cols']:
        values = result[col].astype('string').str.strip().str.lower().replace('', pd.NA)
        invalid = values.notna() & ~values.isin(bool_mapping)
        if invalid.any():
            raise ValueError(f'{col}: неизвестные логические значения: {values[invalid].unique().tolist()}')
        result[col] = values.map(bool_mapping).astype('boolean')
    for col in columns['timedelta_cols']:
        result[col] = pd.to_timedelta(result[col], errors='raise')
    return result


def load_dataset(name, suffix='cleaned', folder=None, config=None, *,
                 source=None, config_dir=None, filename=None, verbose=True):
    """Возвращает (DataFrame, копия конфигурации).

    folder=None: data/processed/{name}_{suffix}.xlsx.
    folder=RAW (или иная исходная папка): folder/config['filename'].
    source='raw'/'processed' явно задаёт шаблон для произвольной папки.
    filename задаёт имя Excel-файла внутри folder, независимо от шаблона.
    config_dir задаёт папку конфигов; при передаче config чтение pickle не нужно.
    Ошибки типов и несовместимость конфига не скрываются.
    """
    folder = Path(folder) if folder is not None else PROCESSED
    config_dir = Path(config_dir) if config_dir is not None else PROCESSED
    config_path = config_dir / f'{name}_config.pkl'
    if config is None:
        with config_path.open('rb') as stream:
            config = pickle.load(stream)
        config_origin = str(config_path)
    else:
        config_origin = 'передан из ноутбука'
    config = deepcopy(config)
    if source is None:
        source = 'processed' if folder.resolve() == PROCESSED.resolve() else 'raw'
    if source not in {'raw', 'processed'}:
        raise ValueError("source должен быть 'raw' или 'processed'")
    if filename is None:
        filename = f'{name}_{suffix}.xlsx' if source == 'processed' else config['filename']
    dataset_path = folder / filename
    renaming = config.get('renaming', {})
    text_columns = {
        alias: 'string' for col in config.get('str_cols', [])
        for alias in _column_aliases(col, renaming)
    }
    # Текстовые идентификаторы читаем сразу строками, до преобразования типов.
    df = pd.read_excel(dataset_path, dtype=text_columns)
    df = apply_dataset_types(df, config)
    if verbose:
        print(f'Конфигурация: {config_origin}')
        print(f'Загружен файл: {dataset_path}')
        print(f'Размер таблицы: {df.shape}')
    return df, config
