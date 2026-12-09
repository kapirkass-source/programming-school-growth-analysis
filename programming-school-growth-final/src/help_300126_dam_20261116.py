import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec


from IPython.display import display

COLOR_TEXT = plt.get_cmap('PuBu')(0.85)  # color for subtitles
FIG_WIDTH = 10
FIG_HEIGHT = 5
PALETTE = 'Set2'

FONT_SIZES = {
    'figure.titlesize': 16,
    'axes.labelsize': 13,
    'xtick.labelsize': 12,
    'ytick.labelsize': 12,
}

GRID_FONT_SIZES = {
    'figure.titlesize': 12,
    'axes.titlesize': 10,
    'axes.labelsize': 9,
    'xtick.labelsize': 8,
    'ytick.labelsize': 8,
}

# Тема для всех графиков модуля
sns.set_theme(style='whitegrid', palette=PALETTE)

def descr_df(df, include='number', show=True, show_stats=True, show_sample_rows=False, full_stats=False):
    """
    Prints the dataset's basic info in a convenient table form.            Выводит основную информацию о датасете в удобном табличном формате.

    Parameters:                                                            Параметры:
        df: dataframe to analyze                                           датафрейм для анализа
        include: dtype filter passed to select_dtypes, default 'number'    тип данных для фильтрации колонок (передается в select_dtypes)
            - 'number': numeric columns only                               - только числовые колонки
            - 'object': text/categorical columns only                      - только текстовые/категориальные колонки
            - ['number', 'object']: all types                              - все типы
        show: if True prints the table, if False returns the dataframe     если True, выводит таблицу на экран, если False - возвращает DataFrame
            default=True
        show_stats: show descriptive stats (min, mean, median, max)?       показывать ли описательные статистики (min, mean, median, max)?
            numeric columns only, default=True                             применяется только к числовым колонкам
        show_sample_rows: show sample values from the first rows?          показывать ли примеры значений из первых строк датасета?
            default=False
        full_stats: show extended stats in boxplot order                   показывать ли расширенную статистику в порядке боксплота
            (min, Q1, median, Q3, max), then mean, range, IQR,             (min, Q1, median, Q3, max), справа mean, range, IQR,
            skew, kurtosis; works only with show_stats=True                skew, kurtosis
            default=False

    Returns:                                                               Возвращает:
        None or pd.DataFrame                                               None или pd.DataFrame

    Examples:
    --------
    >>> descr_df(data)
    >>> descr_df(data, include='object', show_stats=False)
    >>> descr_df(data, include=['number', 'object'], show_sample_rows=True)
    """

    filtered_df = df.select_dtypes(include=include).copy()

    if filtered_df.empty:
        print(f"No columns with dtype: {include}")
        return

    info_dict = {
        'feature':  filtered_df.columns,
        'dtype':    filtered_df.dtypes.values,
        'count':    filtered_df.count().values,
        'missing':  filtered_df.isnull().sum().values,
        'unique':   filtered_df.nunique(dropna=True).values,
    }

    if show_sample_rows:
        for i in range(min(3, len(df))):
            info_dict[f'sample {i + 1}'] = filtered_df.iloc[i].values

    if show_stats:
        numeric_df = filtered_df.select_dtypes(include=['number', 'datetime'])
        if not numeric_df.empty:
            cols = filtered_df.columns

            if full_stats:
                q1 = numeric_df.quantile(0.25).reindex(cols)
                q3 = numeric_df.quantile(0.75).reindex(cols)
                mn = numeric_df.min().reindex(cols)
                mx = numeric_df.max().reindex(cols)
                only_num = filtered_df.select_dtypes(include='number')

                info_dict['min']    = mn.values
                info_dict['Q1']     = q1.values
                info_dict['median'] = numeric_df.median().reindex(cols).values
                info_dict['mean']   = numeric_df.mean().reindex(cols).values
                info_dict['Q3']     = q3.values
                info_dict['max']    = mx.values
                info_dict['std']   = numeric_df.std().reindex(cols).values
                info_dict['range']  = (mx - mn).values
                info_dict['IQR']    = (q3 - q1).values
                info_dict['skew']   = only_num.skew().reindex(cols).values
                info_dict['kurtosis'] = only_num.kurt().reindex(cols).values

            else:

                info_dict['min']    = numeric_df.min().reindex(filtered_df.columns).values
                info_dict['median'] = numeric_df.median().reindex(filtered_df.columns).values
                info_dict['mean']   = numeric_df.mean().reindex(filtered_df.columns).values
                info_dict['max']    = numeric_df.max().reindex(filtered_df.columns).values

        # Мода для каждого выбранного столбца
    if show_stats:
        modes = []

        for col in filtered_df.columns:
            col_modes = filtered_df[col].mode(dropna=True)

            if col_modes.empty:
                modes.append(pd.NA)
            elif len(col_modes) == 1:
                modes.append(col_modes.iloc[0])
            else:
                modes.append(col_modes.tolist())

        info_dict["mode"] = modes
        
    result_df = pd.DataFrame(info_dict)

    if show:
        display(result_df)
    else:
        return result_df


def hist_box(column, df, title=None, discrete=False, bins='fd', hue=None, figsize=(FIG_WIDTH, FIG_HEIGHT), kde=False, p=1):
    """ 
    Visualizes a numeric variable's distribution with a histogram and a boxplot. Визуализирует распределение числовой переменной с помощью гистограммы и ящика с усами.

    Parameters:                                                         Параметры:
        column: name of the numeric column to analyze                   название числовой колонки для анализа
        df: dataframe with the data                                     датафрейм с данными
        title: plot title, defaults to the column name if not given     заголовок графика, если не указан - используется название колонки
        discrete: True if values are discrete integers, default=False   если True, данные считаются дискретными (целые значения)
        bins: histogram bins count or method, default='fd'              количество столбцов гистограммы или метод расчета
            - 'fd' (Freedman-Diaconis): recommended                     - рекомендуется
            - 'auto', 'sturges', 'scott'
            - int (e.g. 30, 50)
        hue: categorical column to group the data by                    категориальная колонка для группировки данных
        figsize: plot size (width, height) in inches                    размер графика (ширина, высота) в дюймах
            default=(FIG_WIDTH, FIG_HEIGHT)
        kde: draw a density curve over the histogram? default=False     рисовать ли кривую плотности поверх гистограммы?
        p: number of grid rows given to the boxplot, default=1          количество строк сетки, отведенных под boxplot

    Examples:
    --------
    >>> hist_box('Price', data, title='Цена автомобиля')
    >>> hist_box('Price', data, hue='FuelType', kde=True)
    >>> hist_box('Mileage', data, bins=50)
    """
    if isinstance(column, list) and hue is None:
            if title is None:
                        title = ' / '.join(column)
            df = df[column].melt(var_name='Feature', value_name='Value')
            column = 'Value'
            hue = 'Feature'

    n = 5

    if title is None:
        title = column

    fig = plt.figure(figsize=figsize)
    gs = GridSpec(ncols=1, nrows=n + p, figure=fig, hspace=0.05)

    with plt.rc_context(FONT_SIZES):

        # === HISTOGRAM ===
        ax_hist = fig.add_subplot(gs[0:n, 0])

        if hue is None:
            sns.histplot(data=df, x=column, bins=bins, kde=kde, ax=ax_hist, alpha=0.6, discrete=discrete, color=sns.color_palette()[0])
        else:
            sns.histplot(data=df, x=column, hue=hue, bins=bins, kde=kde, ax=ax_hist, alpha=0.5, palette=PALETTE)
            legend = ax_hist.get_legend()
            if legend:
                legend.set_title(hue)

        ax_hist.set_xlabel("")
        ax_hist.set_ylabel('Count')
        ax_hist.tick_params(axis='x', labelbottom=False)

        # === BOXPLOT ===
        ax_box = fig.add_subplot(gs[n:n + p, 0])

        if hue is None:
            sns.boxplot(data=df, x=column, ax=ax_box, width=0.3)
        else:
            order = sorted(str(v) for v in df[hue].unique())
            sns.boxplot(
                data=df.assign(**{hue: df[hue].astype(str)}),
                x=column, y=hue, hue=hue,
                order=order, ax=ax_box, legend=False, palette=PALETTE
            )

        ax_box.set_xlabel(column)

        plt.suptitle(title, color=COLOR_TEXT)
        plt.subplots_adjust(top=0.92)
        plt.show()


def hist_box_grid_num(df, include=['number'], n_cols=3, figsize=(FIG_WIDTH, FIG_HEIGHT), bins='fd', discrete_threshold=100):
    """
    Histogram + boxplot grid for numeric (and datetime) columns.  Сетка из гистограммы и боксплота для числовых (и datetime) колонок.

    Parameters:                                                   Параметры:
        df: dataframe with the data                                   датафрейм с данными
        include: dtype filter for select_dtypes                       тип данных для отбора колонок (передается в select_dtypes)
            default=['number', 'datetime']
        n_cols: number of plots per row, default=3                    количество графиков в одной строке сетки
        figsize: size of the whole grid layout                        размер всего макета (ширина, высота) в дюймах
        bins: histogram bins count or method, default='fd'            количество столбцов гистограммы или метод расчета
        discrete_threshold: columns with fewer unique values          если уникальных значений в колонке меньше этого порога,
            than this are treated as discrete and annotated           колонка считается дискретной, а в углу графика красным
            with their unique count in red, default=100               подписывается число уникальных значений

    Examples:
    --------
    >>> hist_box_grid_num(data)
    >>> hist_box_grid_num(data, n_cols=2, figsize=(12, 14))
    """

    cols = df.select_dtypes(include=include).columns.tolist()
    n_rows = int(np.ceil(len(cols) / n_cols))

    fig = plt.figure(figsize=figsize, layout='constrained')
    outer = GridSpec(n_rows, n_cols, figure=fig, hspace=0.1, wspace=0.1)

    with plt.rc_context(GRID_FONT_SIZES):
        for i, col in enumerate(cols):
            inner = outer[i].subgridspec(6, 1, hspace=0.1)  # 5 частей - гистограмма, 1 - боксплот

            n_unique = df[col].nunique()
            discrete = n_unique < discrete_threshold

            ax_hist = fig.add_subplot(inner[0:5, 0])
            sns.histplot(data=df, x=col, bins=bins, ax=ax_hist, alpha=0.6, discrete=discrete, color=sns.color_palette()[0])
            ax_hist.set_title(col, color=COLOR_TEXT)
            ax_hist.set_xlabel('')
            ax_hist.set_ylabel('Count')
            ax_hist.tick_params(axis='x', labelbottom=False)

            if discrete:
                # подписываем кол-во уникальных значений в правом верхнем углу
                ax_hist.text(0.98, 0.92, n_unique, transform=ax_hist.transAxes,
                             color='red', ha='right', va='top', size=8)

            ax_box = fig.add_subplot(inner[5, 0])
            sns.boxplot(data=df, x=col, ax=ax_box, width=0.5)
            ax_box.set_xlabel('')

    plt.show()


def bar_grid_cat(df, include='object', n_cols=3, figsize=(15, 10), top_n_cat=15):
    """
    Horizontal bar chart grid for categorical (object) columns.    Сетка горизонтальных столбчатых диаграмм для категориальных (object) колонок.

    Parameters:                                                    Параметры:
        df: dataframe with the data                                    датафрейм с данными
        include: dtype filter for select_dtypes, default 'object'      тип данных для отбора колонок (передается в select_dtypes)
        n_cols: number of plots per row, default=3                     количество графиков в одной строке сетки
        figsize: size of the whole grid layout, default=(15, 10)       размер всего макета (ширина, высота) в дюймах
        top_n_cat: keep only the top-N most frequent                   оставляет только топ-N самых частых категорий
            categories, default=15

    Examples:
    --------
    >>> bar_grid_cat(data)
    >>> bar_grid_cat(data, n_cols=2, top_n_cat=10)
    """

    cols = df.select_dtypes(include=include).columns.tolist()
    n_rows = int(np.ceil(len(cols) / n_cols))

    fig = plt.figure(figsize=figsize, layout='constrained')
    outer = GridSpec(n_rows, n_cols, figure=fig, hspace=0.1, wspace=0.1)

    with plt.rc_context(GRID_FONT_SIZES):
        for i, col in enumerate(cols):
            ax = fig.add_subplot(outer[i])

            n_unique = df[col].nunique()
            value_counts = df[col].value_counts().head(top_n_cat)
            value_counts.plot.barh(ax=ax, color=sns.color_palette(PALETTE)[0])
            ax.invert_yaxis()  # самая частая категория сверху
            ax.set_title(col, color=COLOR_TEXT)
            ax.set_xlabel('Count')

            if n_unique > top_n_cat:
                # подписываем общее кол-во уникальных значений в левом нижнем углу
                ax.text(0.98, 0.02, n_unique, transform=ax.transAxes,
                        color='red', ha='right', va='bottom', size=8)

    plt.show()



def iqr_outliers(column, df, coef=1.5, show=True):
    """
    Finds the bounds and count of outliers via the IQR method.            Определяет границы и количество выбросов методом межквартильного размаха (IQR).

    IQR method (Interquartile Range):                                     Метод IQR (Interquartile Range):
        - computes the 25th (Q1) and 75th (Q3) percentiles                - вычисляет 25-й (Q1) и 75-й (Q3) процентили
        - IQR = Q3 - Q1                                                   - IQR = Q3 - Q1
        - lower bound: Q1 - coef * IQR                                    - нижняя граница: Q1 - coef * IQR
        - upper bound: Q3 + coef * IQR                                    - верхняя граница: Q3 + coef * IQR

    Parameters:                                                           Параметры:
        column: name of the numeric column to analyze                     название числовой колонки для анализа
        df: dataframe with the data                                       датафрейм с данными
        coef: IQR coefficient, default=1.5                                коэффициент IQR. По дефолту - 1.5
            standard is 1.5
        show: if True prints the table, if False returns the dataframe    если True, выводит таблицу на экран, если False - возвращает DataFrame
            default=True

    Examples:
    --------
    >>> iqr_outliers('price', df)
    >>> iqr_outliers('price', df, coef=3.0)
    >>> result = iqr_outliers('price', df, show=False)
    """
    series = df[column].dropna()
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    left_border  = q1 - coef * iqr
    right_border = q3 + coef * iqr

    total = len(series)
    count_left  = (series < left_border).sum()
    count_right = (series > right_border).sum()

    result_dict = {
        'Boundary':   [left_border, right_border],
        'Count':      [count_left, count_right],
        'Percent, %': [round(count_left / total * 100, 2), round(count_right / total * 100, 2)],
    }

    outlier_df = pd.DataFrame.from_dict(result_dict, orient='index', columns=['Left', 'Right'])

    if show:
        print(f"IQR outliers for '{column}'  (coef={coef}) |  Q1={q1:.3f}  Q3={q3:.3f}  IQR={iqr:.3f}")
        display(outlier_df)
    else:
        return outlier_df
    
# def compare_after_eda(raw_df, df, dataset_config):
#     """
#     Compares the raw dataset with the cleaned one: shape, and,      Сравнивает исходный датасет с обработанным: размер, и для
#     for every original column, traces what happened to it in df -   каждого исходного столбца прослеживает его судьбу в df -
#     kept as-is, encoded into dummy columns, or dropped entirely.    остался как есть, закодирован в dummy-столбцы или удалён совсем.

#     Parameters:                                                     Параметры:
#         raw_df: dataframe right after pd.read_csv, before any       датафрейм сразу после pd.read_csv, до любых изменений
#             changes (pass df.copy() taken at that point)            (передавать df.copy(), снятый в этот момент)
#         df: cleaned/processed dataframe to compare against raw_df   обработанный датафрейм, с которым сравнивается raw_df
#         dataset_config: pipeline config dict, must contain          словарь конфигурации пайплайна, должен содержать
#             'renaming' (dict for raw_df.rename) - the function      'renaming' (словарь для raw_df.rename) - остальное
#             derives everything else by matching raw columns         функция определяет сама, сопоставляя столбцы raw
#             against df (no need to list cat/num/bool columns)       со столбцами df (num/cat/bool columns вручную не нужны)

#     Examples:
#     --------
#     >>> compare_after_eda(raw_df, df_encoded, df_eda)
#     """

#     # Нормализуем колонки raw_df тем же переименованием, что реально применялось
#     raw = raw_df.rename(columns=dataset_config['renaming'])

#     # === СВОДНАЯ ТАБЛИЦА: BEFORE / AFTER ===
#     removed_cols = sorted(set(raw.columns) - set(df.columns))
#     added_cols   = sorted(set(df.columns) - set(raw.columns))

#     summary = pd.DataFrame({
#         'Metric':  ['Rows', 'Columns', 'Rows removed', 'Columns removed', 'Columns added'],
#         'Before':  [len(raw), raw.shape[1], '-', len(removed_cols), '-'],
#         'After':   [len(df), df.shape[1], '-', '-', len(added_cols)],
#         'Diff': [
#             len(df) - len(raw),
#             df.shape[1] - raw.shape[1],
#             len(raw) - len(df),
#             len(removed_cols),
#             len(added_cols),
#         ],
#     })

#     print("=" * 70)
#     print("Dataset comparison after EDA")
#     print("=" * 70)
#     display(summary)

#     if removed_cols:
#         print(f"Removed columns:   {removed_cols}")
#     if added_cols:
#         print(f"Added columns (first 10): {added_cols[:10]}{' ...' if len(added_cols) > 10 else ''}")

#     # === ПОСТОЛБЦОВАЯ ТРАССИРОВКА: raw -> df, автоматически по dataset_config['renaming'] ===
#     print(f"\n{'=' * 70}")
#     print("PER-COLUMN TRACE")
#     print(f"{'=' * 70}")

#     rows = []
#     index_tuples = []
#     metrics = ['count', 'missing', 'unique', 'min', 'median', 'mean', 'max']
#     dtypes_include = ['number', 'object', 'bool', 'category', 'datetime']

#     for col in raw.columns:
#         if col in df.columns:
#             # прямое совпадение по имени - считаем stats до/после
#             before_stats = descr_df(raw[[col]], include=dtypes_include, show=False)
#             after_stats  = descr_df(df[[col]], include=dtypes_include, show=False)

#             if before_stats is None or after_stats is None:
#                 continue

#             before_stats = before_stats.set_index('feature')
#             after_stats  = after_stats.set_index('feature')

#             for metric in metrics:
#                 if metric not in before_stats.columns or metric not in after_stats.columns:
#                     continue

#                 b_val = before_stats.loc[col, metric]
#                 a_val = after_stats.loc[col, metric]
#                 row = {'before': b_val, 'after': a_val}

#                 try:
#                     row['diff'] = round(float(a_val) - float(b_val), 2)
#                 except (TypeError, ValueError):
#                     row['diff'] = '-'

#                 rows.append(row)
#                 index_tuples.append((col, metric))

#             # object-столбцы в raw (категориальные и то, что потом стало bool через
#             # casting) - сверяем сами значения, а не только count/unique
#             if raw[col].dtype == object:
#                 raw_vals   = set(raw[col].dropna().unique())
#                 clean_vals = set(df[col].dropna().unique())
#                 only_raw   = sorted(raw_vals - clean_vals, key=str)
#                 only_clean = sorted(clean_vals - raw_vals, key=str)
#                 if only_raw or only_clean:
#                     print(f"\n  {col} values changed:")
#                     if only_raw:
#                         print(f"    only in raw (before):  {only_raw}")
#                     if only_clean:
#                         print(f"    only in clean (after): {only_clean}")
#         else:
#             # прямого столбца нет - проверяем, не превратился ли он в набор dummy-столбцов
#             derived = [c for c in df.columns if c.startswith(f'{col}_')]
#             if derived:
#                 print(f"\n  {col}: encoded into {len(derived)} columns -> {derived[:5]}{' ...' if len(derived) > 5 else ''}")
#             else:
#                 print(f"\n  {col}: dropped entirely - not in df, no derived columns found")

#     if rows:
#         idx = pd.MultiIndex.from_tuples(index_tuples, names=['column', 'metric'])
#         with pd.option_context('display.max_rows', 100):
#             display(pd.DataFrame(rows, index=idx))

def compare_after_eda(raw_df, df, dataset_config):
    """Сравнивает исходную и обработанную таблицы с учётом переименования."""

    from pandas.api.types import (
        is_bool_dtype,
        is_numeric_dtype,
        is_datetime64_any_dtype,
        is_timedelta64_dtype,
    )

    # Переименовываем только локальную копию исходной таблицы
    raw = raw_df.rename(
        columns=dataset_config.get("renaming", {})
    )

    if not raw.columns.is_unique or not df.columns.is_unique:
        raise ValueError("В таблицах есть повторяющиеся названия столбцов")

    removed_cols = [
        col for col in raw.columns if col not in df.columns
    ]
    added_cols = [
        col for col in df.columns if col not in raw.columns
    ]
    common_cols = [
        col for col in raw.columns if col in df.columns
    ]

    # 1. Размеры таблиц
    summary = pd.DataFrame({
        "Показатель": ["Строки", "Столбцы"],
        "До": [len(raw), raw.shape[1]],
        "После": [len(df), df.shape[1]],
    })

    summary["Изменение"] = summary["После"] - summary["До"]

    print("СРАВНЕНИЕ РАЗМЕРОВ")
    display(summary)

    print("Удалённые столбцы:", removed_cols or "нет")
    print("Добавленные столбцы:", added_cols or "нет")

    # 2. Типы, заполненность и уникальные значения
    rows = []

    for col in common_cols:
        before = raw[col]
        after = df[col]

        rows.append({
            "Столбец": col,
            "Тип до": str(before.dtype),
            "Тип после": str(after.dtype),
            "Заполнено до": before.notna().sum(),
            "Заполнено после": after.notna().sum(),
            "Пропуски до": before.isna().sum(),
            "Пропуски после": after.isna().sum(),
            "% пропусков до": (
                round(before.isna().mean() * 100, 2)
                if len(before) else pd.NA
            ),
            "% пропусков после": (
                round(after.isna().mean() * 100, 2)
                if len(after) else pd.NA
            ),
            "Уникальных до": before.nunique(),
            "Уникальных после": after.nunique(),
        })

    columns_report = pd.DataFrame(rows)

    print("\nТИПЫ И ЗАПОЛНЕННОСТЬ")

    if columns_report.empty:
        print("Общих столбцов нет.")
    else:
        with pd.option_context("display.max_rows", None):
            display(columns_report)

    # 3. Статистики по типу каждого столбца
    def get_stats(series):
        values = series.dropna()

        if values.empty:
            return {"Состояние": "Нет заполненных значений"}

        if is_bool_dtype(series.dtype):
            return {
                "True": int(values.sum()),
                "False": int((~values).sum()),
                "% True среди заполненных": round(
                    values.mean() * 100, 2
                ),
            }

        if (
            is_datetime64_any_dtype(series.dtype)
            or is_timedelta64_dtype(series.dtype)
        ):
            return {
                "Минимум": values.min(),
                "Медиана": values.median(),
                "Максимум": values.max(),
                "Диапазон": values.max() - values.min(),
            }

        if is_numeric_dtype(series.dtype):
            modes = values.mode()

            return {
                "Минимум": values.min(),
                "Медиана": values.median(),
                "Среднее": values.mean(),
                "Мода (первые 5)": modes.head(5).tolist(),
                "Количество мод": len(modes),
                "Максимум": values.max(),
                "Диапазон": values.max() - values.min(),
            }

        # Текстовые и категориальные значения
        frequencies = values.value_counts()
        top_value = frequencies.index[0]
        top_count = int(frequencies.iloc[0])

        return {
            "Самое частое значение": top_value,
            "Его частота": top_count,
            "% среди заполненных": round(
                top_count / len(values) * 100, 2
            ),
        }

    print("\nСТАТИСТИКИ ПО СТОЛБЦАМ")

    for col in common_cols:
        print(f"\n{col}")
        print("-" * 60)

        # Статистики рассчитываем по фактическому типу
        comparison = pd.DataFrame({
            "До": pd.Series(get_stats(raw[col]), dtype="object"),
            "После": pd.Series(get_stats(df[col]), dtype="object"),
        }).fillna("—")

        display(comparison)

    print(
        "\nПримечание: изменение числа пропусков может быть связано "
        "как с очисткой значений, так и с удалением строк. "
        "Сравнение выполняется по таблицам в целом, а не построчно."
    )

    return summary, columns_report





