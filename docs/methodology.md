# Methodology / Методология

## CRM vs product model
CRM counts deal rows; an effective deal has stage `Payment Done` and positive months of study. Product analytics counts unique contacts and paying learners. Eight effective deals without contact IDs (€31,850 estimated revenue) are excluded from the customer model. Revenue is estimated from payment terms and months studied, not bank transactions. Missing revenue is not automatically zero.

CRM считает строки сделок; продуктовая модель — уникальных клиентов. Доход рассчитывается по условиям оплаты и фактическим месяцам обучения, а не по банковским транзакциям. Разница дохода двух моделей €31 850 объясняется восемью эффективными сделками без ID контакта.

## Product metrics / Продуктовые метрики
| Metric | Definition / Формула |
|---|---|
| UA | Unique potential contacts / Уникальные потенциальные клиенты |
| B | Unique paying learners / Уникальные оплатившие и начавшие обучение |
| C1 | B / UA |
| AC | Advertising spend / Рекламные расходы |
| CPA | AC / UA |
| CAC | AC / B |
| Revenue | Estimated revenue / Расчётный доход |
| T | Student-months / Студенто-месяцы |
| AOV | Revenue / T |
| APC | T / B |
| CLTV | Revenue / B |
| LTV | Revenue / UA |
| CM | Revenue − AC |

CM excludes other operating and variable costs; it is not net profit. CRM CPA uses paid deals as denominator, unlike product CPA. Product-level scenarios use the same total audience and advertising budget; these costs and CM are not additive across products. Zero-denominator metrics shown as zero in the original product model should not be interpreted as measured zero acquisition costs.

## Scenario and experiment
One driver changes by 1% relative to baseline, not one percentage point. C1, AOV and APC have equal modeled impact; C1 is selected to work with already acquired contacts. The approximate MDE is sqrt(16 × p × (1 − p) / n), with n per arm. At 359 per arm the approximation is particularly unreliable for low expected event counts. No causal effect or actual experiment outcome is claimed.

## Limitations
Monthly correlation (0.95) is descriptive, not causal. Closing-time analysis uses 512 effective deals with valid dates; 322 have missing dates and 3 negative durations. Campaign costs are incompletely matched. Sales staff comparisons do not control for cold/warm leads or assignment quality. The private source data are required for reproduction.
