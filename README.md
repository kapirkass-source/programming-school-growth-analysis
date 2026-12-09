# Programming School — CRM & Product Analytics

[Русская версия](#русская-версия) · [Methodology / Методология](docs/methodology.md) · [Data dictionary](docs/data_dictionary.md)

## Business objective
Identify a growth opportunity for an online programming school by connecting CRM, sales activity, advertising spend and product unit economics, then assess whether a conversion experiment is feasible.

**Tools:** Python, pandas, NumPy, Matplotlib, Seaborn, Jupyter, Excel.

| KPI | Result |
|---|---:|
| CRM deal records | 19,818 |
| Effective deals | 837 |
| CRM conversion | 4.22% |
| CRM estimated revenue | €3,381,555.61 |
| Unique potential customers | 18,548 |
| Unique paying learners | 825 |
| Customer conversion | 4.45% |
| Product estimated revenue | €3,349,705.61 |
| Advertising spend | €149,523.45 |
| Revenue less advertising spend (CM) | €3,200,182.16 |

## Findings and recommendations
- Organic and Webinar lead conversion (9.48% and 8.52%); Facebook Ads and Google Ads generate substantial revenue. Match campaign spend to leads before reallocating budgets.
- 65.2% of effective deals with valid dates close within 30 days; median 17 days (512 deals). Maintain longer-term follow-up.
- Digital Marketing leads estimated product revenue (€2.15m); 92.4% of effective deals use installments.
- A relative 1% improvement in customer conversion yields approximately €33,497 additional CM in the model, holding other drivers constant. AOV and APC have the same modeled effect; conversion is selected to work with existing contacts.
- A 14-day experiment with 359 contacts per arm detects only very large conversion changes under the approximate MDE calculation. Extend recruitment or duration before testing moderate effects.

## Project presentation / Презентация проекта

**[Open the full project presentation (PDF) / Открыть полную презентацию проекта (PDF)](CRM_product_analytics_updated.pdf)**

16 slides covering CRM analysis, marketing and sales performance, product unit economics, growth opportunities and A/B test planning.

16 слайдов: CRM-анализ, эффективность маркетинга и продаж, юнит-экономика, точки роста и планирование A/B-тестирования.

[Individual charts / Отдельные графики в полном размере](figures/)

## Repository and execution
Four preparation notebooks clean Deals, Calls, Contacts and Spend. Two analysis notebooks implement CRM and product models separately. `src/` contains reusable loading, preparation and visualization helpers; `tests/` contains dataset-specific checks.

Source and processed datasets are private and **not distributed**. Full reproduction requires authorized access to the four original Excel files, placed in `data/raw/` under their original names: `Deals (Done).xlsx`, `Calls (Done).xlsx`, `Contacts (Done).xlsx`, `Spend (Done).xlsx`.

From the repository root, install dependencies (`python -m pip install -r requirements.txt`), open JupyterLab (`python -m jupyter lab`, install `jupyterlab` separately if needed), run preparation notebooks 1–4, then `02_crm_data_analytics.ipynb` and `03_crm_product_analytics.ipynb`. Run `python tests/check_deals.py` and the analogous calls, contacts and spend checks after preparation. These checks require the private processed data. Notebook outputs are intentionally cleared.

## Русская версия

### Цель проекта
Найти точку роста онлайн-школы программирования на основе CRM, рекламных расходов, работы отдела продаж и юнит-экономики, оценить возможность проверки гипотезы экспериментом.

### Результаты
- CRM: 19 818 сделок, 837 эффективных сделок, конверсия 4,22%, расчётный доход €3 381 555,61.
- Продуктовая модель: 18 548 потенциальных клиентов, 825 уникальных покупателей, конверсия 4,45%, расчётный доход €3 349 705,61.
- Рекламные расходы €149 523,45; доход за вычетом рекламы (CM) €3 200 182,16. Это не чистая прибыль.
- Organic и Webinar лидируют по конверсии; необходимо улучшить сопоставление рекламных расходов и лидов до перераспределения бюджета.
- 65,2% эффективных сделок с корректными датами закрываются за 30 дней; медиана 17 дней.
- Digital Marketing лидирует по доходу; 92,4% эффективных сделок относятся к рассрочке.
- Относительный рост C1 на 1% даёт в модели около €33,5 тыс. дополнительного CM. AOV и APC дают такой же эффект; C1 выбрана для работы с существующей аудиторией.
- Двухнедельной выборки недостаточно для проверки умеренного прироста конверсии.

### Воспроизведение
Исходные и обработанные датасеты не публикуются. При наличии разрешённого доступа разместите четыре исходных Excel-файла в `data/raw/`, установите зависимости и последовательно выполните ноутбуки подготовки 1–4, затем CRM и продуктовую аналитику. См. [методологию](docs/methodology.md) и [описание данных](docs/data_dictionary.md).

Учебный аналитический проект. Результаты являются расчётными оценками и сценариями, а не подтверждённым эффектом внедрения.


[Таблица метрик / Metrics glossary](https://school-metrics-glossary-20261203.ovalholly17.chatgpt.site)
