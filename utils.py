import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats as scipy_stats

# display() работает в Jupyter, в .py файле его нет
try:
    from IPython.display import display
except ImportError:
    display = print

# ── ГЛОБАЛЬНЫЙ ЛОГ АНОМАЛИЙ ─────────────────────────────────
anomaly_log = []

def log_anomaly(table, column, issue, count, action):
    """Фиксирует аномалию в глобальный лог."""
    anomaly_log.append({
        'Table': table,
        'Column': column,
        'Issue': issue,
        'Count': count,
        'Action': action
    })

def show_anomaly_log():
    """Показывает все зафиксированные аномалии."""
    return pd.DataFrame(anomaly_log)

# ── ПАРСИНГ ──────────────────────────────────────────────────

def parse_sla(val):
    """HH:MM:SS → секунды (Int64)"""
    if pd.isna(val):
        return pd.NA
    try:
        parts = str(val).strip().split(':')
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    except Exception:
        return pd.NA

def parse_amount(val):
    """Конвертирует сумму в float. Поддерживает европейский формат: € 3.500,00 → 3500.0"""
    if pd.isna(val):
        return None
    s = str(val).strip().replace('€', '').replace(' ', '')
    if ',' in s and '.' in s:
        s = s.replace('.', '').replace(',', '.')
    elif ',' in s:
        s = s.replace(',', '.')
    try:
        return float(s)
    except Exception:
        return None

def parse_id(val):
    """Конвертирует float64 Id в строку без научной нотации. 5.8e+18 → '5805028000001'"""
    if pd.isna(val):
        return None
    if isinstance(val, float):
        return f'{val:.0f}'
    return str(val)

# ── НОРМАЛИЗАЦИЯ ─────────────────────────────────────────────

def normalize_deutsch(val):
    """Нормализует уровень немецкого к стандарту A0-C2/Native."""
    if pd.isna(val):
        return np.nan
    val_orig = str(val).strip()
    val_up = val_orig.upper()

    # Мусор → NaN
    if val_up in ['-', '.', '?', '', 'F2', 'В', 'С', 'A', 'C',
                  'БЙ', 'УТОЧНИТЬ', 'УТОЧНИТЬ!', 'B', 'НЕТ']:
        return np.nan

    # Адреса и даты → NaN
    if any(x in val_orig for x in ['Str.', 'Strasse', 'Schwabenweg', 'Paulinenstrasse']):
        return np.nan
    if val_up.replace('.', '').replace('/', '').isdigit():
        return np.nan

    # Гражданин → Native
    if any(x in val_up for x in ['ГРАЖДАНК', 'ГРАЖДАНИН', 'ЛЕТ ЖИВЕТ']):
        return 'Native'

    # Нулевой уровень → A0
    if any(x in val_up for x in ['НУЛЕВОЙ', 'НЕ УЧИЛ', 'НИКАКОЙ', 'A0', 'А0',
                                   'РАЗГОВОРНЫЙ', 'НЕ УЧИЛА']):
        return 'A0'

    # Уровни по приоритету
    for level, variants in {
        'A1': ['A1', 'А1'],
        'A2': ['A2', 'А2'],
        'B1': ['B1', 'Б1', 'В1'],
        'B2': ['B2', 'Б2', 'В2'],
        'C1': ['C1', 'С1'],
        'C2': ['C2', 'С2'],
    }.items():
        if any(v in val_up for v in variants):
            return level

    return np.nan

def extract_product_from_page(page):
    """Извлекает продукт из URL страницы."""
    if pd.isna(page):
        return np.nan
    if 'digital-marketing' in page:
        return 'Digital Marketing'
    elif 'ux-ui' in page or 'ux/ui' in page:
        return 'UX/UI Design'
    elif 'web-developer' in page:
        return 'Web Developer'
    return np.nan

def clean_page(val):
    """Добавляет / в начало URL если нет. eng/test → /eng/test"""
    if pd.isna(val):
        return val
    val = str(val).strip()
    if not val.startswith('/'):
        val = '/' + val
    return val.replace('/at-end/', '/at-eng/')

# ── ОЧИСТКА ──────────────────────────────────────────────────

def backfill_by_contact(df, cols, contact_col='Contact Name', time_col='Created Time'):
    """Протягивает значения между сделками одного контакта (ffill + bfill)."""
    df = df.sort_values([contact_col, time_col])
    for col in cols:
        df[col] = df.groupby(contact_col, group_keys=False)[col].apply(
            lambda x: x.ffill().bfill()
        ).infer_objects(copy=False)
    return df

def strip_str_cols(df, cols):
    """Убирает пробелы по краям во всех строковых колонках."""
    for col in cols:
        if col in df.columns:
            df[col] = df[col].str.strip()
    return df

def to_snake_case(df):
    """Приводит названия колонок к snake_case."""
    df.columns = (df.columns
                  .str.strip()
                  .str.lower()
                  .str.replace(' ', '_')
                  .str.replace('(', '')
                  .str.replace(')', '')
                  .str.replace('/', '_'))
    return df
# ── ВЫБРОСЫ ──────────────────────────────────────────────────
def outlier_analysis(df, col, table_name):
    """Анализ выбросов через IQR и Z-score с визуализацией."""
    data = df[col].dropna()

    # IQR
    Q1 = data.quantile(0.25)
    Q3 = data.quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    iqr_outliers = ((data < lower) | (data > upper)).sum()

    # Z-score
    z_scores = np.abs(scipy_stats.zscore(data))
    z_outliers = (z_scores > 3).sum()

    print(f"\n{'═'*50}")
    print(f"  {table_name} — {col}")
    print(f"{'═'*50}")
    print(f"IQR method:  [{lower:.2f}, {upper:.2f}] → outliers: {iqr_outliers} ({iqr_outliers/len(data)*100:.1f}%)")
    print(f"Z-score > 3:                          → outliers: {z_outliers} ({z_outliers/len(data)*100:.1f}%)")

    # Визуализация
    fig, axes = plt.subplots(1, 2, figsize=(14, 4))
    fig.patch.set_facecolor('white')

    # Boxplot
    apply_style(axes[0])
    axes[0].boxplot(data, vert=True, patch_artist=True,
                    boxprops=dict(facecolor=STRIPE['primary'], alpha=0.5),
                    medianprops=dict(color='#FF6B6B', linewidth=2),
                    whiskerprops=dict(color=STRIPE['gray']),
                    capprops=dict(color=STRIPE['gray']),
                    flierprops=dict(marker='o', color=STRIPE['secondary'], alpha=0.5))
    axes[0].set_title(f'{col} — Boxplot', fontsize=12, fontweight='bold', color=STRIPE['dark'])
    axes[0].set_ylabel(col, color=STRIPE['gray'])

    # Histogram
    apply_style(axes[1])
    axes[1].grid(axis='y', alpha=0.3, color=STRIPE['primary'])
    axes[1].grid(axis='x', alpha=0)
    axes[1].hist(data, bins=30, color=STRIPE['primary'], edgecolor='white', alpha=0.8)
    axes[1].axvline(lower, color='#FF6B6B', linewidth=2, linestyle='--', label=f'IQR lower: {lower:.0f}')
    axes[1].axvline(upper, color='#FF6B6B', linewidth=2, linestyle='--', label=f'IQR upper: {upper:.0f}')
    axes[1].axvline(data.median(), color=STRIPE['secondary'], linewidth=2, linestyle='-', label=f'Median: {data.median():.0f}')
    axes[1].set_title(f'{col} — Distribution', fontsize=12, fontweight='bold', color=STRIPE['dark'])
    axes[1].legend(fontsize=8)

    plt.tight_layout(pad=2)
    plt.show()

    return {
        'column': col,
        'iqr_outliers': iqr_outliers,
        'iqr_pct': iqr_outliers / len(data) * 100,
        'z_outliers': z_outliers,
        'z_pct': z_outliers / len(data) * 100,
    }



def descriptive_stats(df, numeric_cols):
    """Сводная статистика для числовых полей."""
    stats = pd.DataFrame({
        'Type': df[numeric_cols].dtypes,
        'Total': len(df),
        'Nulls %': (df[numeric_cols].isna().sum() / len(df) * 100).round(2),
        'Unique': df[numeric_cols].nunique(),
        'Min': df[numeric_cols].min(),
        'Mean': df[numeric_cols].mean().round(2),
        'Median': df[numeric_cols].median(),
        'Mode': df[numeric_cols].mode().iloc[0],
        'Max': df[numeric_cols].max(),
        'Range': df[numeric_cols].max() - df[numeric_cols].min()
    })
    return stats

def date_stats(df, date_cols):
    """Статистика для дат."""
    stats = pd.DataFrame({
        'Total': len(df),
        'Nulls %': (df[date_cols].isna().sum() / len(df) * 100).round(2),
        'Min': df[date_cols].min(),
        'Max': df[date_cols].max(),
        'Range (days)': [(df[col].max() - df[col].min()).days
                         for col in date_cols]
    }, index=date_cols)
    return stats

# ── СНАПШОТ ──────────────────────────────────────────────────

def snapshot(df, dupe_subset=None):
    """Сохраняет состояние датасета для сравнения До/После."""
    return {
        'rows': len(df),
        'duplicates': df.duplicated(subset=dupe_subset).sum() if dupe_subset else df.duplicated().sum(),
        'nulls': df.isna().sum().to_dict(),
        'dtypes': df.dtypes.astype(str).to_dict()
    }

# ── ОТЧЁТ ────────────────────────────────────────────────────

def cleaning_report(name, snapshot_before, snapshot_after,
                    anomaly_report=None, dupes_report=None):
    """Финальный отчёт очистки — размер, типы, пропуски, аномалии."""
    print("=" * 60)
    print(f"  CLEANING REPORT: {name.upper()}")
    print("=" * 60)

    # Размер
    print("\n📊 Dataset size:")
    size_report = pd.DataFrame({
        'Before': [snapshot_before['rows']],
        'After':  [snapshot_after['rows']],
        'Removed': [snapshot_before['rows'] - snapshot_after['rows']]
    }, index=['Rows'])
    display(size_report)

    # Дубликаты
    if dupes_report is not None:
        print("\n🗑️ Duplicates removed:")
        display(dupes_report)

    # Типы данных
    dtypes_before = pd.Series(snapshot_before['dtypes'])
    dtypes_after  = pd.Series(snapshot_after['dtypes'])
    common_cols   = dtypes_before.index.intersection(dtypes_after.index)
    changed_mask  = dtypes_before[common_cols] != dtypes_after[common_cols]
    changed_cols  = common_cols[changed_mask]
    if len(changed_cols) > 0:
        print("\n🔄 Data types changed:")
        display(pd.DataFrame({
            'Before': dtypes_before[changed_cols],
            'After':  dtypes_after[changed_cols]
        }))

    # Пропуски
    print("\n🔍 Missing values:")
    nulls_df = pd.DataFrame({
        'Nulls before': snapshot_before['nulls'],
        '% before': {k: round(v / snapshot_before['rows'] * 100, 2)
                     for k, v in snapshot_before['nulls'].items()},
        'Nulls after': snapshot_after['nulls'],
        '% after': {k: round(v / snapshot_after['rows'] * 100, 2)
                    for k, v in snapshot_after['nulls'].items()}
    })
    nulls_filtered = nulls_df[nulls_df['Nulls before'] > 0]
    if len(nulls_filtered) == 0:
        print("No missing values in original dataset")
    else:
        display(nulls_filtered)

    # Аномалии
    if anomaly_report is not None:
        print("\n⚠️ Anomalies fixed:")
        display(anomaly_report)

    print("\n" + "=" * 60)

# ── АНАЛИТИКА ────────────────────────────────────────────────

def conversion_rate(df, stage_col='Stage', from_stages=None, to_stage='Payment Done'):
    """Считает конверсию из набора статусов в целевой статус."""
    if from_stages:
        total = df[df[stage_col].isin(from_stages)].shape[0]
    else:
        total = len(df)
    converted = df[df[stage_col] == to_stage].shape[0]
    rate = converted / total * 100 if total > 0 else 0
    print(f"Conversion to '{to_stage}': {converted}/{total} = {rate:.1f}%")
    return rate

# ── Графики ────────────────────────────────────────────────
STRIPE = {
    'primary': '#635BFF',
    'secondary': '#00D4FF',
    'dark': '#0A2540',
    'gray': '#425466',
    'light': '#A8A4FF',
    'colors': ['#635BFF', '#00D4FF', '#A8A4FF', '#0A2540', '#425466'],
    'pie_colors': ['#635BFF', '#00D4FF', '#A8A4FF', '#7B73FF', '#4FC3F7', '#B39DDB']
}

def apply_style(ax):
    """Применяет единый стиль Stripe к осям."""
    ax.set_facecolor('white')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.tick_params(colors=STRIPE['gray'])
    ax.grid(axis='x', alpha=0.3, color=STRIPE['primary'])
    ax.xaxis.label.set_color(STRIPE['gray'])
    ax.yaxis.label.set_color(STRIPE['gray'])