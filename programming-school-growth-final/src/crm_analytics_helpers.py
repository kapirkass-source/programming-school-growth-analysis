"""Общие расчёты и функции CRM-аналитики.

Доход рассчитывается один раз в prepare_deals. Все сводки используют
одни признаки is_paid_base, is_paid_effective и одну сумму actual_payment.
"""
from pathlib import Path
from load_dataset import load_dataset
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def load_cleaned_dataset(name, processed):
    """Совместимый вызов универсального загрузчика из load_dataset.py."""
    return load_dataset(name, folder=processed, source="processed", config_dir=processed)

def safe_ratio(numerator, denominator):
    """Деление рядов; при нулевом/неизвестном знаменателе оставляем пропуск."""
    return numerator / denominator.where(denominator.gt(0))


def prepare_deals(data):
    """Оплата за фактическое обучение; исходные строки не удаляются."""
    result = data.copy()
    result["is_paid_base"] = result["stage"].eq("Payment Done").fillna(False)
    months = result["months_of_study"]
    duration = result["course_duration"]
    initial = result["initial_amount_paid"]
    offer = result["offer_total_amount"]
    result["is_paid_effective"] = (result["is_paid_base"] & months.gt(0)).fillna(False)
    valid = (result["is_paid_effective"] & offer.notna() & offer.ge(0)
             & initial.notna() & initial.ge(0) & duration.gt(0)
             & months.le(duration)).fillna(False)
    installment = (valid & initial.lt(offer) & duration.gt(1)).fillna(False)
    full_payment = (valid & initial.ge(offer)).fillna(False)
    result["monthly_payment"] = pd.Series(pd.NA, index=result.index, dtype="Float64")
    result.loc[installment, "monthly_payment"] = (
        (initial[installment] + (months[installment] - 1)
         * (offer[installment] - initial[installment]) / (duration[installment] - 1))
        / months[installment]
    )
    result.loc[full_payment, "monthly_payment"] = initial[full_payment] / duration[full_payment]
    result["actual_payment"] = (months * result["monthly_payment"]).astype("Float64")
    result["missing_revenue"] = result["is_paid_effective"] & result["actual_payment"].isna()
    result["paid_unknown_months"] = result["is_paid_base"] & months.isna()
    result["paid_offer_amount"] = offer.where(result["is_paid_base"])
    return result


def summarize_deals(data, group_cols, count_col="leads"):
    """Единая сводка по строкам-сделкам, а не уникальным людям."""
    summary = data.groupby(group_cols, dropna=False).agg(
        leads=("is_paid_base", "size"),
        paid_deals=("is_paid_base", "sum"),
        effective_leads=("is_paid_effective", "sum"),
        revenue=("actual_payment", lambda s: s.sum(min_count=1)),
        missing_revenue=("missing_revenue", "sum"),
        paid_unknown_months=("paid_unknown_months", "sum"),
    ).reset_index()
    summary.loc[summary["effective_leads"].eq(0), "revenue"] = 0
    summary["lead_to_paid_pct"] = safe_ratio(summary["paid_deals"], summary["leads"]) * 100
    summary["lead_to_effective_pct"] = safe_ratio(summary["effective_leads"], summary["leads"]) * 100
    for col in ["leads", "paid_deals", "effective_leads"]:
        total = summary[col].sum()
        summary[f"{col}_share_pct"] = summary[col] / total * 100 if total > 0 else np.nan
    return summary.rename(columns={"leads": count_col})


def add_web_metrics(summary):
    """Показатели расходов; неизвестный бюджет не подменяем нулём."""
    result = summary.copy()
    result["CTR_pct"] = safe_ratio(result["clicks"], result["impressions"]) * 100
    for metric, denominator in [("CPC", "clicks"), ("CPL", "leads"), ("CPA", "paid_deals")]:
        result[metric] = safe_ratio(result["ad_spend"], result[denominator])
    complete_revenue = result["revenue"].where(result["missing_revenue"].eq(0))
    result["ROMI_pct"] = safe_ratio(complete_revenue - result["ad_spend"], result["ad_spend"]) * 100
    return result


def payment_control(data):
    """Краткий контроль полноты расчёта оплаты."""
    effective = data["is_paid_effective"]
    calculated = data["actual_payment"].notna()
    return pd.DataFrame({"Показатель": [
        "Оплаченные сделки", "Эффективные сделки", "Рассчитано сумм",
        "Первоначальный платёж больше договора", "Первоначальный платёж равен договору",
        "Эффективные сделки без рассчитанной суммы"], "Количество": [
        int(data["is_paid_base"].sum()), int(effective.sum()), int(calculated.sum()),
        int((calculated & data["initial_amount_paid"].gt(data["offer_total_amount"])).sum()),
        int((calculated & data["initial_amount_paid"].eq(data["offer_total_amount"])).sum()),
        int(data["missing_revenue"].sum())]})


def plot_sales_performance(data, name_col, count_col, conversion_col, title, *, show=True, colors=("#6488B3", "#D18A48", "#438C65")):
    plot_data = (
        data.sort_values(count_col, ascending=False)
        .copy()
    )

    labels = plot_data[name_col].fillna("Не указан").astype(str)
    y = np.arange(len(plot_data))

    # Не показываем неполную сумму как полный доход
    revenue = plot_data["revenue"].copy()

    incomplete = plot_data["missing_revenue"].fillna(0).gt(0)
    revenue = revenue.mask(incomplete)

    fig, axes = plt.subplots(
        1, 3,
        figsize=(20, max(5, len(plot_data) * 0.45)),
        sharey=True
    )

    metrics = [
        (count_col, "Количество сделок", colors[0]),
        (conversion_col,
         "Конверсия в эффективные лиды, %" if conversion_col == "lead_to_effective_pct"
         else "Конверсия в оплату, %", colors[1]),
        ("revenue", "Расчётный доход, €", colors[2]),
    ]

    for ax, (col, subtitle, color) in zip(axes, metrics):
        values = revenue if col == "revenue" else plot_data[col]

        bars = ax.barh(
            y,
            values.astype("float64"),
            color=color
        )

        ax.bar_label(
            bars,
            labels=[
                "" if pd.isna(value)
                else f"{value:,.2f}" if col == conversion_col
                else f"{value:,.0f}"
                for value in values
            ],
            padding=4,
            fontsize=8
        )

        ax.set_title(subtitle)
        ax.margins(x=0.2)
        ax.grid(axis="x", alpha=0.25)
        ax.set_axisbelow(True)

    axes[0].set_yticks(y, labels)
    axes[0].invert_yaxis()

    # Обозначаем неполный доход
    for position in np.flatnonzero(incomplete.to_numpy()):
        axes[2].text(
            0, position, "Сумма неполная",
            va="center", fontsize=8, color="#A34A36"
        )

    fig.suptitle(title, fontsize=15)
    fig.tight_layout()
    if show:
        plt.show()
    return fig

def analyze_calls(data):
    """Единая подготовка звонков и сводка по сотрудникам."""
    calls_analysis = data.copy()
    
    calls_analysis["call_owner_name"] = (
        calls_analysis["call_owner_name"].astype("string").str.strip()
    )
    
    calls_analysis["is_outbound_attempt"] = (
        calls_analysis["call_type"].eq("Outbound")
        & calls_analysis["call_status"].isin([
            "Attended Dialled",
            "Unattended Dialled",
        ])
    ).fillna(False)
    
    calls_analysis["is_answered_outbound"] = (
        calls_analysis["is_outbound_attempt"]
        & calls_analysis["call_status"].eq("Attended Dialled")
    ).fillna(False)
    
    calls_analysis["is_received"] = (
        calls_analysis["call_status"].eq("Received")
    ).fillna(False)
    
    calls_analysis["is_conversation"] = (
        calls_analysis["is_answered_outbound"]
        | calls_analysis["is_received"]
    )
    
    # Длительность только разговоров; отрицательные значения не учитываем
    duration = calls_analysis["call_duration_in_minutes"]
    
    calls_analysis["conversation_minutes"] = duration.where(
        calls_analysis["is_conversation"] & duration.ge(0)
    )
    
    calls_analysis["conversation_missing_duration"] = (
        calls_analysis["is_conversation"] & duration.isna()
    )
    
    calls_analysis["attempt_contact_id"] = (
        calls_analysis["contactid"]
        .where(calls_analysis["is_outbound_attempt"])
    )
    
    owner_calls = (
        calls_analysis.groupby("call_owner_name", dropna=False)
        .agg(
            call_records=("is_conversation", "size"),
            outbound_attempts=("is_outbound_attempt", "sum"),
            answered_outbound=("is_answered_outbound", "sum"),
            received_calls=("is_received", "sum"),
            conversations=("is_conversation", "sum"),
            unique_outbound_contacts=("attempt_contact_id", "nunique"),
            conversation_minutes=(
                "conversation_minutes",
                lambda s: s.sum(min_count=1)
            ),
            conversation_missing_duration=(
                "conversation_missing_duration", "sum"
            ),
        )
        .reset_index()
    )
    
    owner_calls["outbound_answer_rate_pct"] = (
        owner_calls["answered_outbound"]
        / owner_calls["outbound_attempts"].where(
            owner_calls["outbound_attempts"].gt(0)
        )
        * 100
    ).round(2)
    
    return calls_analysis, owner_calls


def add_price_summary(summary, data, group_cols):
    """Медианы цен среди оплаченных сделок; повторный вызов не дублирует поля."""
    prices = data.loc[data["is_paid_base"]].groupby(group_cols, dropna=False).agg(
        median_offer_total_amount=("offer_total_amount", "median"),
        median_initial_amount_paid=("initial_amount_paid", "median"),
        known_offer_amounts=("offer_total_amount", "count"),
        known_initial_amounts=("initial_amount_paid", "count"),
    ).reset_index()
    keys = [group_cols] if isinstance(group_cols, str) else list(group_cols)
    value_cols = [col for col in prices if col not in keys]
    return summary.drop(columns=value_cols, errors="ignore").merge(
        prices, on=keys, how="left", validate="one_to_one")


def summarize_product_education(data):
    """Дополнительные показатели чека в разрезе продукта и формата обучения."""
    keys = ["product", "education_type"]
    result = summarize_deals(data, keys)
    payments = data.groupby(keys, dropna=False).agg(
        median_offer_amount=("paid_offer_amount", "median"),
        known_revenue_count=("actual_payment", "count"),
        median_payment=("actual_payment", "median"),
    ).reset_index()
    result = result.merge(payments, on=keys, how="left", validate="one_to_one")
    result["revenue_per_lead"] = safe_ratio(result["revenue"], result["leads"]).where(result["missing_revenue"].eq(0))
    result["revenue_per_effective_lead"] = safe_ratio(result["revenue"], result["effective_leads"]).where(result["missing_revenue"].eq(0))
    return result
