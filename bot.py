import requests
import time
import sys
import json
import math
import pprint
import datetime
import os
import textwrap
import threading


import matplotlib
matplotlib.use('Agg')
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from typing import List, Dict, Any, Optional

# --- 2. КОНСТАНТЫ БОТА ---
TOKEN = os.environ.get("MAX_BOT_TOKEN")
BASE_URL = "https://platform-api.max.ru"
HEADERS = {
    "Content-Type": "application/json"
}
AUTH_PARAMS = {
    "access_token": TOKEN
}
BOT_USER_ID = None
pp = pprint.PrettyPrinter(indent=2).pprint

financial_numeric_questions = [
    {"id": "age", "text": "Возраст (лет)", "type": "int"},
    {"id": "net_monthly_income", "text": "Чистый месячный доход (в рублях)", "type": "float"},
    {"id": "monthly_mandatory_expenses", "text": "Ежемесячные обязательные расходы (аренда, кредиты и т.п.)", "type": "float"},
    {"id": "monthly_variable_expenses", "text": "Ежемесячные переменные расходы (еда, транспорт, развлечения)", "type": "float"},
    {"id": "liquid_assets", "text": "Ликвидные активы (наличка, накопительный счёт, фонды с быстрой ликвидностью)", "type": "float"},
    {"id": "investment_assets", "text": "Инвестиционные активы (портфель, ИИС и т.п.)", "type": "float"},
]
financial_short_questions = [
    {"id": "q1", "text": "Превышают ли ваши доходы ваши расходы?", "options": ["Да", "Нет", "Не хочу говорить"]},
    {"id": "q2", "text": "Имеете ли вы накопления, достаточные покрыть обязательные расходы в течение 6 месяцев?", "options": ["Да", "Нет", "Не хочу говорит/Не знаю"]},
    {"id": "q3", "text": "Можете ли вы покрыть минимум 3 месяца обязательных расходов?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q4", "text": "Есть ли у вас долги с высокой процентной ставкой (кредитные карты, микрозаймы)?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q5", "text": "Составляют ли ежемесячные платежи по кредитам более трети ваших среднемесячных доходов?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q6", "text": "Есть ли у вас долги в иностранной валюте (USD/EUR и т.п.)?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q7", "text": "Есть ли у вас текущие инвестиции, которые вы не планируете снимать в течение года?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q8", "text": "Планируете ли вы в ближайший год тратить значительную часть сбережений на крупную покупку?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q9", "text": "Готовы ли вы выдержать кратковременную просадку инвестиций в 20% ради долгосрочной доходности?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q10", "text": "Считаете ли вы, что у вас достаточная финансовая дисциплина для регулярного откладывания денег?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q11", "text": "Получаете ли вы основной доход стабильно каждый месяц (не сезонно)?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q12", "text": "Есть ли у вас иждивенцы, требующие регулярной поддержки?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q13", "text": "Готовы ли вы при наличии высокопроцентного долга направлять часть свободного остатка на его погашение вместо инвестиций?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
    {"id": "q14", "text": "Хотите ли вы, чтобы рекомендации были только консервативными даже при длинном горизонте?", "options": ["Да", "Нет", "Не хочу говорить/Не знаю"]},
]
habits_questions = [
    {"id": "h1", "text": "Я регулярно отслеживаю свои расходы и избегаю импульсивных покупок. \n(Выберете число от 1 до 5, где 1 - абсолютно не соответствует, 5 - абсолютно соответствует)", "scale": [1,2,3,4,5]},
    {"id": "h2", "text": "Я готов вкладывать деньги на годы, не проверяя каждый день. \n(Выберете число от 1 до 5, где 1 - абсолютно не соответствует, 5 - абсолютно соответствует)", "scale": [1,2,3,4,5]},
    {"id": "h3", "text": "Я не нервничаю при временных снижениях рынка. \n(Выберете число от 1 до 5, где 1 - абсолютно не соответствует, 5 - абсолютно соответствует)", "scale": [1,2,3,4,5]},
    {"id": "h4", "text": "Я часто пользуюсь кредитными картами для повседневных покупок. \n(Выберете число от 1 до 5, где 1 - абсолютно не соответствует, 5 - абсолютно соответствует)", "scale": [1,2,3,4,5]},
    {"id": "h5", "text": "Я склонен изучать рекомендации и материалы перед инвестицией. \n(Выберете число от 1 до 5, где 1 - абсолютно не соответствует, 5 - абсолютно соответствует)", "scale": [1,2,3,4,5]},
    {"id": "h6", "text": "Я готов настроить автоматические переводы/автоинвест. \n(Выберете число от 1 до 5, где 1 - абсолютно не соответствует, 5 - абсолютно соответствует)", "scale": [1,2,3,4,5]}
]
risk_questions = [
    {"id": "r1", "text": "Каков ваш инвестиционный горизонт?", "options": ["< 1 года", "1-3 года", "3-5 лет", "5-10 лет", "> 10 лет"]},
    {"id": "r2", "text": "Что вы сделаете, если через год ваши инвестиции упадут на 20%?", "options": ["Продам всё и выйду", "Выжду", "Докуплю ещё"]},
    {"id": "r3", "text": "Какой максимум просадки портфеля вы готовы выдержать без продажи?", "options": ["5%", "10%", "20%", "30%", "40%+"]},
    {"id": "r4", "text": "Что для вас важнее: стабильный доход сейчас или рост капитала?", "options": ["Стабильный доход", "Рост капитала"]},
    {"id": "r5", "text": "При падениях рынка как вы обычно действовали?", "options": ["Продавал", "Держал", "Покупал"]},
    {"id": "r6", "text": "Какую волатильность (уровень колебаний цен) Вы готовы терпеть ради возможности иметь высокую доходность на длинном горизонте?", "options": ["Низкая", "Средняя", "Высокая"]},
    {"id": "r7", "text": "Если портфель -30% за год, а цель в 10+ лет, что сделаете?", "options": ["Продам", "Выжду", "Увеличу взносы"]},
    {"id": "r8", "text": "Какой минимальный годовой доход вы считаете приемлемым?", "options": ["2-5%", "5-10%", "10-15%", "15%+"]},
    {"id": "r9", "text": "Как часто вы проверяете и вмешиваетесь в портфель?", "options": ["Ежедневно", "Еженедельно", "Ежемесячно", "Раз в квартал", "Реже"]},
    {"id": "r10", "text": "Насколько для Вас важна простота инвестиций (купил и забыл)?", "options": ["Не важна", "Средне", "Очень важна"]},
    {"id": "r11", "text": "Какой процент потери заставит пересмотреть стратегию?", "options": ["10%", "20%", "30%", "Не заставит"]},
    {"id": "r12", "text": "Как вы оцениваете вашу эмоциональную устойчивость?", "options": ["Низкая", "Средняя", "Высокая"]}
]

ALL_QUESTIONS = financial_numeric_questions + financial_short_questions + habits_questions + risk_questions
user_states = {}

def compute_metrics_from_numeric(user: Dict[str, Any]) -> Dict[str, Any]:
    age = int(user.get("age", 0) or 0)
    net_income = float(user.get("net_monthly_income", 0.0) or 0.0)
    mandatory = float(user.get("monthly_mandatory_expenses", 0.0) or 0.0)
    variable = float(user.get("monthly_variable_expenses", 0.0) or 0.0)
    liquid = float(user.get("liquid_assets", 0.0) or 0.0)
    invest = float(user.get("investment_assets", 0.0) or 0.0)
    debts = user.get("debts", []) or [] 
    total_debt_balance = sum(d.get("balance", 0.0) for d in debts)
    total_monthly_debt_payments = sum(d.get("min_monthly_payment", 0.0) for d in debts)
    total_monthly_expenses = mandatory + variable
    monthly_surplus = net_income - total_monthly_expenses
    emergency_months = liquid / max(mandatory, 1.0) if mandatory > 0 else liquid / 1.0
    if total_debt_balance > 0:
        weighted_rate = sum((d.get("balance", 0.0) * d.get("interest_rate", 0.0)) for d in debts) / total_debt_balance
    else:
        weighted_rate = 0.0
    dti = total_monthly_debt_payments / net_income if net_income > 0 else 1.0
    net_worth = liquid + invest - total_debt_balance
    savings_rate = max(0.0, monthly_surplus / net_income) if net_income > 0 else 0.0
    metrics = {
        "age": age,
        "net_monthly_income": net_income,
        "monthly_mandatory_expenses": mandatory,
        "monthly_variable_expenses": variable,
        "total_monthly_expenses": total_monthly_expenses,
        "monthly_surplus": monthly_surplus,
        "liquid_assets": liquid,
        "investment_assets": invest,
        "total_debt_balance": total_debt_balance,
        "total_monthly_debt_payments": total_monthly_debt_payments,
        "emergency_months": emergency_months,
        "average_debt_rate": weighted_rate,
        "dti": dti,
        "net_worth": net_worth,
        "savings_rate": savings_rate
    }
    return metrics

def evaluate_readiness_numeric(metrics: Dict[str, Any]) -> Dict[str, Any]:
    monthly_surplus = metrics.get("monthly_surplus", 0.0)
    emergency_months = metrics.get("emergency_months", 0.0)
    dti = metrics.get("dti", 1.0)
    avg_debt_rate = metrics.get("average_debt_rate", 0.0)
    status = "Ready"
    reasons = []
    if monthly_surplus <= 0:
        status = "NotReady"
        reasons.append("Ежемесячный остаток (доход минус расходы) не положителен.")
        return {"status": status, "reasons": reasons}
    if emergency_months < 3:
        status = "PartialReady"
        reasons.append("Подушка безопасности меньше 3 месяцев.")
    if dti > 0.5 or avg_debt_rate >= 0.10:
        status = "PartialReady" if status != "NotReady" else status
        reasons.append("Высокая долговая нагрузка или высокая средняя процентная ставка по долгам.")
    if emergency_months >= 6 and dti <= 0.36 and avg_debt_rate < 0.06:
        status = "Ready"
    return {"status": status, "reasons": reasons}

def map_yes_no_dont(ans: str) -> float:
    if ans is None:
        return 0.5
    a = str(ans).strip().lower()
    if a in ("да", "yes", "y", "true", "1"):
        return 1.0
    if a in ("нет", "no", "n", "false", "0"):
        return 0.0
    return 0.5

def process_financial_short(answers: Dict[str, str]) -> Dict[str, Any]:
    mapped = {k: map_yes_no_dont(v) for k, v in answers.items()}
    emergency6 = mapped.get("q2", 0.5)
    emergency3 = mapped.get("q3", 0.5)
    if emergency6 >= 0.9:
        emergency_score = 1.0
    elif emergency3 >= 0.9:
        emergency_score = 0.7
    elif emergency3 > 0:
        emergency_score = 0.4
    else:
        emergency_score = 0.0
    w = {"surplus":20, "emergency":25, "high_rate_debt":15, "dti":10, "near_term":5, "stable_income":10, "discipline":10, "dependents":10}
    surplus = mapped.get("q1", 0.5)
    high_rate_debt = mapped.get("q4", 0.5)
    dti_flag = mapped.get("q5", 0.5)
    near_term = mapped.get("q8", 0.5)
    stable_income = mapped.get("q11", 0.5)
    discipline = mapped.get("q10", 0.5)
    dependents = mapped.get("q12", 0.0)
    score = 0.0
    score += w["surplus"] * surplus
    score += w["emergency"] * emergency_score
    score += w["high_rate_debt"] * (1.0 - high_rate_debt)
    score += w["dti"] * (1.0 - dti_flag)
    score += w["near_term"] * (1.0 - near_term)
    score += w["stable_income"] * stable_income
    score += w["discipline"] * discipline
    score -= w["dependents"] * dependents
    score = max(0.0, min(100.0, score))
    explicit = sum(1 for v in answers.values() if v and str(v).strip().lower() not in ("не хочу говорить", "dont", "noanswer"))
    confidence = explicit / len(financial_short_questions)
    if surplus < 0.1:
        readiness = "NotReady"
    elif emergency_score >= 1.0 and dti_flag < 0.5 and high_rate_debt < 0.5 and surplus > 0.5:
        readiness = "Ready"
    else:
        if score >= 70:
            readiness = "Ready"
        elif score >= 50:
            readiness = "PartialReady"
        else:
            readiness = "NotReady"
    reasons = []
    if surplus < 0.5:
        reasons.append("Вероятно, ваши доходы не превышают расходы.")
    if emergency_score < 0.7:
        reasons.append("Подушка безопасности, судя по ответам, менее 3–6 месяцев.")
    if high_rate_debt > 0.5:
        reasons.append("Есть вероятность наличия долгов с высокой ставкой — это приоритет.")
    if dti_flag > 0.5:
        reasons.append("Платежи по кредитам составляют значительную часть дохода.")
    return {
        "mapped": mapped,
        "emergency_score": emergency_score,
        "score": round(score,1),
        "confidence": round(confidence,2),
        "readiness": readiness,
        "reasons": reasons
    }

def process_habits(answers: Dict[str, int]) -> Dict[str, Any]:
    vals = {k: max(0, min(4, int(v))) for k, v in answers.items()}
    discipline_items = ["h1", "h2", "h5", "h6"]
    discipline_avg = sum(vals.get(k, 2) for k in discipline_items) / len(discipline_items)
    discipline_score = (discipline_avg / 4.0) * 100.0
    risky_avg = (vals.get("h3", 2) + (4 - vals.get("h4", 2))) / 2.0
    risky_score = (risky_avg / 4.0) * 100.0
    adjustments = {"equity_adjustment_pct": 0.0, "notes": []}
    if discipline_score < 30:
        adjustments["equity_adjustment_pct"] = -10.0
        adjustments["notes"].append("Низкая дисциплина — рекомендуется упростить портфель и уменьшить долю акций на 10 п.п.")
    if risky_score < 30:
        adjustments["notes"].append("Низкая терпимость к волатильности — выбирайте более стабильные инструменты.")
    return {
        "raw": vals,
        "discipline_score": round(discipline_score,1),
        "risky_score": round(risky_score,1),
        "adjustments": adjustments
    }

def compute_risk_tolerance(risk_answers: Dict[str, int]) -> float:
    vals = []
    max_vals = []
    vals.append(risk_answers.get('r1', 2))
    max_vals.append(4)
    vals.append(risk_answers.get('r2', 1) * 2) 
    max_vals.append(4)
    vals.append(risk_answers.get('r3', 2))
    max_vals.append(4)
    vals.append(risk_answers.get('r4', 0) * 4)
    max_vals.append(4)
    vals.append(risk_answers.get('r5', 1) * 2)
    max_vals.append(4)
    vals.append(risk_answers.get('r6', 1) * 2)
    max_vals.append(4)
    vals.append(risk_answers.get('r7', 1) * 2)
    max_vals.append(4)
    vals.append(risk_answers.get('r8', 1) * (4/3))
    max_vals.append(4)
    vals.append(risk_answers.get('r9', 2))
    max_vals.append(4)
    vals.append(risk_answers.get('r10', 1) * 2)
    max_vals.append(4)
    vals.append(risk_answers.get('r11', 1) * (4/3))
    max_vals.append(4)
    vals.append(risk_answers.get('r12', 1) * 2)
    max_vals.append(4)
    raw = sum(vals)
    max_raw = sum(max_vals)
    return (raw / max_raw) * 100.0

def age_to_score(age: int) -> float:
    if age < 35: return 100.0
    if 35 <= age < 45: return 80.0
    if 45 <= age < 55: return 60.0
    if 55 <= age < 65: return 40.0
    return 20.0

def emergency_to_score(emergency_months: float) -> float:
    if emergency_months >= 24: return 100.0
    if emergency_months >= 12: return 80.0
    if emergency_months >= 6: return 60.0
    if emergency_months >= 3: return 40.0
    if emergency_months >= 1: return 20.0
    return 10.0

def dti_to_score(dti: float) -> float:
    if dti <= 0.36: return 100.0
    if dti <= 0.5: return 60.0
    if dti <= 0.7: return 30.0
    return 10.0

def debt_rate_to_score(rate: float) -> float:
    if rate < 0.04: return 100.0
    if rate < 0.06: return 80.0
    if rate < 0.10: return 40.0
    return 10.0

def networth_to_score(net_worth: float, monthly_expenses: float) -> float:
    if monthly_expenses <= 0:
        return 50.0
    months = net_worth / monthly_expenses
    if months >= 24: return 100.0
    if months >= 12: return 70.0
    if months >= 6: return 40.0
    return 10.0

def compute_risk_capacity(age: int, emergency_months: float, dti: float, avg_debt_rate: float, net_worth: float, monthly_expenses: float) -> float:
    age_score = age_to_score(age)
    emergency_score = emergency_to_score(emergency_months)
    dti_score = dti_to_score(dti)
    debt_rate_score = debt_rate_to_score(avg_debt_rate)
    networth_score = networth_to_score(net_worth, monthly_expenses)
    capacity = 0.30*age_score + 0.30*emergency_score + 0.20*dti_score + 0.10*debt_rate_score + 0.10*networth_score
    return max(0.0, min(100.0, capacity))

def finalize_risk_profile(risk_tolerance: float, risk_capacity: float) -> Dict[str, Any]:
    if risk_capacity < 25.0:
        final = min(30.0, risk_tolerance)
    else:
        final = 0.8 * risk_tolerance + 0.2 * risk_capacity
    if final <= 25:
        cat = "Conservative"
    elif final <= 45:
        cat = "Moderately Conservative"
    elif final <= 65:
        cat = "Moderate"
    elif final <= 80:
        cat = "Growth"
    else:
        cat = "Aggressive"
    return {"final_score": round(final,1), "category": cat, "tolerance": round(risk_tolerance,1), "capacity": round(risk_capacity,1)}

def compute_monthly_pmt(fv: float, months: int, annual_return: float, pv: float = 0.0) -> float:
    if months <= 0:
        return float("inf")
    r = annual_return / 12.0
    n = months
    if abs(r) < 1e-12:
        return max(0.0, (fv - pv) / n)
    denom = (1 + r) ** n - 1.0
    if denom == 0:
        return max(0.0, (fv - pv) / n)
    pmt = (r * (fv - pv * (1 + r) ** n)) / denom
    return max(0.0, pmt)

# --- (Функции генерации картинок) ---
def wrap_text(text, width):
    return textwrap.fill(text, width=width)

def create_progress_bar(ax, score, max_score, x_start, y_pos, bar_width, bar_height, color):
    ax.add_patch(Rectangle((x_start, y_pos), bar_width, bar_height,
                           facecolor='lightgray', edgecolor='black'))
    fill_width = bar_width * (score / max_score)
    ax.add_patch(Rectangle((x_start, y_pos), fill_width, bar_height,
                           facecolor=color, edgecolor='black'))
    ax.text(x_start + bar_width + 0.01, y_pos + bar_height/2, f'{score:.0f}%',
            va='center', fontsize=12, fontweight='bold')

def add_background_image(ax, background_path="Background.png"):
    if os.path.exists(background_path):
        try:
            img = mpimg.imread(background_path)
            ax_background = ax.inset_axes([0, 0, 1, 1], zorder=-1)
            ax_background.imshow(img, aspect='auto', alpha=1.0, extent=[0, 1, 0, 1])
            ax_background.axis('off')
        except Exception as e:
            print(f"Ошибка загрузки фонового изображения: {e}")

def add_common_background_image(fig, background_path="Background.png"):
    if os.path.exists(background_path):
        try:
            img = mpimg.imread(background_path)
            ax_background = fig.add_axes([0, 0, 1, 1], zorder=-1)
            ax_background.imshow(img, aspect='auto', alpha=1.0, extent=[0, 1, 0, 1])
            ax_background.axis('off')
        except Exception as e:
            print(f"Ошибка загрузки фонового изображения: {e}")

def create_risk_combined_image(final_risk, filename="risk_combined.png"):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 10))
    fig.patch.set_facecolor('white')
    add_common_background_image(fig)
    ax1.set_facecolor('none')
    ax2.set_facecolor('none')
    fig.suptitle('ИНВЕСТИЦИОННЫЙ ПРОФИЛЬ И РАСПРЕДЕЛЕНИЕ АКТИВОВ',
                fontsize=24, fontweight='bold', y=0.98)
    ax1.text(0.5, 0.88, 'ВАШ ИНВЕСТИЦИОННЫЙ ПРОФИЛЬ',
            ha='center', va='center', fontsize=20, fontweight='bold')
    y_position = 0.78
    categories = [
        ("Консервативный", 0, 25, 'green'),
        ("Умеренно-\nконсервативный", 25, 45, 'lightgreen'),
        ("Умеренный", 45, 65, 'yellow'),
        ("Растущий", 65, 80, 'orange'),
        ("Агрессивный", 80, 100, 'red')
    ]
    final_score = final_risk.get('final_score', 0)
    category = final_risk.get('category', 'Moderate')
    scale_width = 0.8
    scale_height = 0.03
    x_start = 0.1
    for cat_name, start, end, color in categories:
        segment_start = x_start + (scale_width * start / 100)
        segment_width = (scale_width * (end - start) / 100)
        ax1.add_patch(Rectangle((segment_start, y_position), segment_width, scale_height,
                              facecolor=color, edgecolor='black'))
    marker_x = x_start + (scale_width * final_score / 100)
    ax1.plot([marker_x, marker_x], [y_position - 0.02, y_position - 0.04], 'k-', lw=2)
    ax1.plot([marker_x - 0.01, marker_x, marker_x + 0.01],
            [y_position - 0.04, y_position - 0.06, y_position - 0.04],
            'k-', lw=2)
    y_position -= 0.1
    for cat_name, start, end, _ in categories:
        x_pos = x_start + (scale_width * (start + (end - start)/2) / 100)
        ax1.text(x_pos, y_position, cat_name,
                ha='center', va='center', fontsize=9)
    y_position -= 0.12
    category_names = {
        "Conservative": "КОНСЕРВАТИВНЫЙ",
        "Moderately Conservative": "УМЕРЕННО-КОНСЕРВАТИВНЫЙ",
        "Moderate": "УМЕРЕННЫЙ",
        "Growth": "РАСТУЩИЙ",
        "Aggressive": "АГРЕССИВНЫЙ"
    }
    current_category = category_names.get(category, category)
    ax1.text(0.5, y_position, f'ВАШ ПРОФИЛЬ: {current_category}',
            ha='center', va='center', fontsize=16, fontweight='bold', color='darkblue')
    ax1.text(0.5, y_position - 0.04, f'({final_score}/100 баллов)',
            ha='center', va='center', fontsize=14, color='darkblue')
    y_position -= 0.12
    tolerance = final_risk.get('tolerance', 0)
    capacity = final_risk.get('capacity', 0)
    ax1.text(0.1, y_position, 'ТОЛЕРАНТНОСТЬ К РИСКУ:', fontsize=14)
    create_progress_bar(ax1, tolerance, 100, 0.1, y_position - 0.025, 0.7, 0.02,
                       'green' if tolerance >= 70 else 'orange' if tolerance >= 50 else 'red')
    tolerance_text = "ХОРОШО" if tolerance >= 70 else "НОРМАЛЬНО" if tolerance >= 50 else "ПЛОХО"
    ax1.text(0.45, y_position - 0.05, tolerance_text,
            fontsize=12, color='green' if tolerance >= 70 else 'orange' if tolerance >= 50 else 'red',
            fontweight='bold', ha='center')
    y_position -= 0.08
    ax1.text(0.1, y_position, 'СПОСОБНОСТЬ К РИСКУ:', fontsize=14)
    create_progress_bar(ax1, capacity, 100, 0.1, y_position - 0.025, 0.7, 0.02,
                       'green' if capacity >= 70 else 'orange' if capacity >= 50 else 'red')
    capacity_text = "ХОРОШО" if capacity >= 70 else "НОРМАЛЬНО" if capacity >= 50 else "ПЛОХО"
    ax1.text(0.45, y_position - 0.05, capacity_text,
            fontsize=12, color='green' if capacity >= 70 else 'orange' if capacity >= 50 else 'red',
            fontweight='bold', ha='center')
    y_position -= 0.08
    profile_descriptions = {
        "Conservative": "Безопасность и сохранение капитала - ваш приоритет",
        "Moderately Conservative": "Небольшой рост при минимальном риске",
        "Moderate": "Баланс между ростом и стабильностью",
        "Growth": "Стабильный рост с умеренным риском",
        "Aggressive": "Максимальный рост готовность к высокой волатильности"
    }
    description = profile_descriptions.get(category, "Сбалансированный подход к инвестициям")
    wrapped_desc = wrap_text(description, 40)
    ax1.text(0.5, y_position, wrapped_desc,
            ha='center', va='center', fontsize=12, color='darkblue')
    ax2.text(0.5, 1, 'РЕКОМЕНДУЕМОЕ РАСПРЕДЕЛЕНИЕ АКТИВОВ',
            ha='center', va='center', fontsize=20, fontweight='bold')
    allocations = {
        "Conservative": {"Акции": 30, "Облигации": 50, "Денежные средства": 20},
        "Moderately Conservative": {"Акции": 40, "Облигации": 45, "Денежные средства": 15},
        "Moderate": {"Акции": 60, "Облигации": 30, "Денежные средства": 10},
        "Growth": {"Акции": 75, "Облигации": 20, "Денежные средства": 5},
        "Aggressive": {"Акции": 90, "Облигации": 5, "Денежные средства": 5}
    }
    allocation = allocations.get(category, allocations["Moderate"])
    sizes = list(allocation.values())
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    radius = 0.25
    center_x, center_y = 0.5, 0.65
    wedges, texts, autotexts = ax2.pie(sizes, colors=colors, startangle=90,
                          autopct='%1.0f%%', radius=radius, center=(center_x, center_y),
                          textprops={'fontsize': 12})
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(12)
        autotext.set_fontweight('bold')
    legend_text = [f'{asset}: {percentage}%' for asset, percentage in allocation.items()]
    ax2.legend(wedges, legend_text,
              loc='center left', bbox_to_anchor=(0.75, 0.65),
              fontsize=12, frameon=True,
              fancybox=True, shadow=True, title="Распределение")
    category_names_alloc = {
        "Conservative": "консервативного",
        "Moderately Conservative": "умеренно-консервативного",
        "Moderate": "умеренного",
        "Growth": "растущего",
        "Aggressive": "агрессивного"
    }
    recommendation = f"Идеальное распределение для {category_names_alloc.get(category, 'умеренного')} профиля"
    ax2.text(0.5, 0.25, recommendation,
            ha='center', va='center', fontsize=14, color='darkblue')
    for ax in [ax1, ax2]:
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
    try:
        plt.tight_layout(rect=[0, 0, 1, 0.96])
    except Exception as e:
        print(f"   [Matplotlib Warning] {e}")
    plt.savefig(filename, dpi=300, facecolor='white', bbox_inches='tight', pad_inches=0)
    plt.close(fig)
    return filename

def create_financial_metrics_image(metrics, readiness, filename="financial_metrics.png"):
    fig, ax = plt.subplots(figsize=(16, 10))
    fig.patch.set_facecolor('white')
    add_background_image(ax)
    ax.set_facecolor('none')
    ax.text(0.5, 0.97, 'ФИНАНСОВАЯ ДИАГНОСТИКА',
            ha='center', va='center', fontsize=24, fontweight='bold')
    y_position = 0.85
    ax.text(0.5, y_position, 'ФИНАНСОВЫЕ ПОКАЗАТЕЛИ',
            ha='center', va='center', fontsize=18, fontweight='bold')
    indicator_y = y_position - 0.05
    emergency_months = metrics.get('emergency_months', 0)
    if emergency_months < 3:
        pillow_color = 'red'
        pillow_comment = 'Плохо'
    elif emergency_months < 6:
        pillow_color = 'orange'
        pillow_comment = 'Нормально'
    else:
        pillow_color = 'green'
        pillow_comment = 'Хорошо'
    ax.text(0.3, indicator_y, 'Подушка безопасности:', fontsize=14)
    ax.add_patch(Rectangle((0.5, indicator_y - 0.01), 0.02, 0.02,
                          facecolor=pillow_color, edgecolor='black'))
    ax.text(0.53, indicator_y, f'{emergency_months:.1f} месяцев ({pillow_comment})',
            fontsize=14, color=pillow_color)
    indicator_y -= 0.05
    monthly_surplus = metrics.get('monthly_surplus', 0)
    net_income = metrics.get('net_monthly_income', 1)
    surplus_percent = (monthly_surplus / net_income) * 100 if net_income > 0 else 0
    if monthly_surplus < 0:
        surplus_color = 'red'
        surplus_comment = 'Плохо'
    elif surplus_percent < 30:
        surplus_color = 'orange'
        surplus_comment = 'Хорошо'
    else:
        surplus_color = 'green'
        surplus_comment = 'Отлично'
    ax.text(0.3, indicator_y, 'Свободные средства:', fontsize=14)
    ax.add_patch(Rectangle((0.5, indicator_y - 0.01), 0.02, 0.02,
                          facecolor=surplus_color, edgecolor='black'))
    ax.text(0.53, indicator_y, f'+{monthly_surplus:,.0f} руб/мес ({surplus_comment})'.replace(',', ' '),
            fontsize=14, color=surplus_color)
    indicator_y -= 0.05
    dti = metrics.get('dti', 0) * 100
    if dti < 30:
        dti_color = 'green'
        dti_comment = 'Хорошо'
    elif dti < 50:
        dti_color = 'orange'
        dti_comment = 'Требует внимания'
    else:
        dti_color = 'red'
        dti_comment = 'Плохо'
    ax.text(0.3, indicator_y, 'Долговая нагрузка:', fontsize=14)
    ax.add_patch(Rectangle((0.5, indicator_y - 0.01), 0.02, 0.02,
                          facecolor=dti_color, edgecolor='black'))
    ax.text(0.53, indicator_y, f'{dti:.1f}% дохода ({dti_comment})',
            fontsize=14, color=dti_color)
    indicator_y -= 0.08
    status = readiness.get('status', 'NotReady')
    status_colors = {"Ready": "green", "PartialReady": "orange", "NotReady": "red"}
    status_text = {
        "Ready": "ГОТОВ К ИНВЕСТИЯМ",
        "PartialReady": "УСЛОВНО ГОТОВ К ИНВЕСТИЯМ",
        "NotReady": "НЕ ГОТОВ К ИНВЕСТИЯМ"
    }
    ax.text(0.5, indicator_y, f'СТАТУС: {status_text[status]}',
            ha='center', va='center', fontsize=16, fontweight='bold',
            color=status_colors[status])
    summary_y = 0.52
    ax.text(0.5, summary_y, 'СВОДНАЯ ИНФОРМАЦИЯ',
            ha='center', va='center', fontsize=18, fontweight='bold')
    summary_y -= 0.05
    final_status = readiness.get('status', 'NotReady')
    status_descriptions = {
        "Ready": "Ваше финансовое состояние позволяет начать инвестирование. Рекомендуем начинать с консервативных инструментов.",
        "PartialReady": "Есть некоторые аспекты, которые стоит улучшить перед началом инвестирования. Рассмотрите умеренно-рискованные инструменты.",
        "NotReady": "Рекомендуем улучшить финансовые показатели перед началом инвестирования. Сосредоточьтесь на создании подушки безопасности и снижении долговой нагрузки."
    }
    description = status_descriptions.get(final_status, "Рекомендуем проконсультироваться с финансовым советником.")
    wrapped_desc = wrap_text(description, 70)
    ax.text(0.5, summary_y, wrapped_desc,
            ha='center', va='center', fontsize=14, color='darkblue')
    summary_y -= 0.12
    ax.text(0.5, summary_y, 'КЛЮЧЕВЫЕ РЕКОМЕНДАЦИИ',
            ha='center', va='center', fontsize=16, fontweight='bold')
    recommendations = []
    if emergency_months < 3:
        recommendations.append("• Увеличьте подушку безопасности до 3-6 месяцев")
    if monthly_surplus < 0:
        recommendations.append("• Создайте положительный денежный поток")
    if dti > 50:
        recommendations.append("• Снизьте долговую нагрузку")
    if not recommendations:
        recommendations = [
            "• Начните с создания финансовой подушки безопасности",
            "• Регулярно откладывайте часть доходов",
            "• Рассмотрите консервативные инвестиционные инструменты"
        ]
    rec_y = summary_y - 0.05
    for i, recommendation in enumerate(recommendations[:4]):
        ax.text(0.3, rec_y - i * 0.04, recommendation,
                fontsize=12, color='darkgreen')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    plt.tight_layout()
    fig.set_size_inches(16,10)
    plt.savefig(filename, dpi=300, facecolor='white', pad_inches=0)
    plt.close(fig)
    return filename

def create_financial_short_image(short_res, filename="financial_short.png"):
    fig, ax = plt.subplots(figsize=(16, 10))
    fig.patch.set_facecolor('white')
    add_background_image(ax)
    ax.set_facecolor('none')
    ax.text(0.5, 0.97, 'ФИНАНСОВАЯ ДИАГНОСТИКА',
            ha='center', va='center', fontsize=24, fontweight='bold')
    y_position = 0.85
    ax.text(0.5, y_position, 'ИНДЕКС ФИНАНСОВОГО ЗДОРОВЬЯ',
            ha='center', va='center', fontsize=18, fontweight='bold')
    score_y = y_position - 0.05
    score = short_res.get('score', 0)
    ax.text(0.5, score_y, f'Общий балл: {score}/100', fontsize=14)
    bar_width = 0.35
    bar_height = 0.02
    x_start = 0.325
    create_progress_bar(ax, score, 100, x_start, score_y - 0.03, bar_width, bar_height,
                       'green' if score >= 70 else 'orange' if score >= 50 else 'red')
    for mark in [0, 50, 100]:
        x_pos = x_start + (bar_width * mark / 100)
        ax.text(x_pos, score_y - 0.06, str(mark),
                ha='center', va='top', fontsize=10)
    score_y -= 0.10
    readiness_status = short_res.get('readiness', 'NotReady')
    status_colors = {"Ready": "green", "PartialReady": "orange", "NotReady": "red"}
    status_text = {
        "Ready": "ГОТОВ К ИНВЕСТИЯМ",
        "PartialReady": "УСЛОВНО ГОТОВ",
        "NotReady": "НЕ ГОТОВ"
    }
    ax.text(0.5, score_y, status_text[readiness_status],
            ha='center', va='center', fontsize=14, fontweight='bold',
            color=status_colors[readiness_status])
    summary_y = 0.52
    ax.text(0.5, summary_y, 'СВОДНАЯ ИНФОРМАЦИЯ',
            ha='center', va='center', fontsize=18, fontweight='bold')
    summary_y -= 0.05
    final_status = short_res.get('readiness', 'NotReady')
    status_descriptions = {
        "Ready": "Ваше финансовое состояние позволяет начать инвестирование. Рекомендуем начинать с консервативных инструментов.",
        "PartialReady": "Есть некоторые аспекты, которые стоит улучшить перед началом инвестирования. Рассмотрите умеренно-рискованные инструменты.",
        "NotReady": "Рекомендуем улучшить финансовые показатели перед началом инвестирования. Сосредоточьтесь на создании подушки безопасности и снижении долговой нагрузки."
    }
    description = status_descriptions.get(final_status, "Рекомендуем проконсультироваться с финансовым советником.")
    wrapped_desc = wrap_text(description, 70)
    ax.text(0.5, summary_y, wrapped_desc,
            ha='center', va='center', fontsize=14, color='darkblue')
    summary_y -= 0.12
    ax.text(0.5, summary_y, 'КЛЮЧЕВЫЕ РЕКОМЕНДАЦИИ',
            ha='center', va='center', fontsize=16, fontweight='bold')
    recommendations = []
    if short_res and short_res.get('reasons'):
        for reason in short_res.get('reasons', [])[:3]:
            recommendations.append(f"• {reason}")
    if not recommendations:
        recommendations = [
            "• Начните с создания финансовой подушки безопасности",
            "• Регулярно откладывайте часть доходов",
            "• Рассмотрите консервативные инвестиционные инструменты"
        ]
    rec_y = summary_y - 0.05
    for i, recommendation in enumerate(recommendations[:4]):
        ax.text(0.3, rec_y - i * 0.04, recommendation,
                fontsize=12, color='darkgreen')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    plt.tight_layout()
    fig.set_size_inches(16,10)
    plt.savefig(filename, dpi=300, facecolor='white', pad_inches=0)
    plt.close(fig)
    return filename

def create_habits_profile_image(habits_res, filename="habits_profile.png"):
    fig, ax = plt.subplots(figsize=(16, 10))
    fig.patch.set_facecolor('white')
    add_background_image(ax)
    ax.set_facecolor('none')
    ax.text(0.5, 0.95, 'ВАШИ ФИНАНСОВЫЕ ПРИВЫЧКИ',
            ha='center', va='center', fontsize=24, fontweight='bold')
    y_position = 0.85
    discipline_score = habits_res.get('discipline_score', 0)
    ax.text(0.1, y_position, f'ФИНАНСОВАЯ ДИСЦИПЛИНА: {discipline_score:.0f}/100',
            fontsize=18, fontweight='bold')
    bar_width = 0.7
    bar_height = 0.03
    x_start = 0.1
    create_progress_bar(ax, discipline_score, 100, x_start, y_position - 0.04, bar_width, bar_height,
                       'green' if discipline_score >= 70 else 'orange' if discipline_score >= 50 else 'red')
    discipline_labels = ["Слабая", "Удовлетворительная", "Хорошая", "Отличная"]
    for i, label in enumerate(discipline_labels):
        x_pos = 0.1 + (i * 0.175)
        ax.text(x_pos + 0.087, y_position - 0.08, label,
                ha='center', va='center', fontsize=12, color='darkblue')
    y_position -= 0.15
    risky_score = habits_res.get('risky_score', 0)
    ax.text(0.1, y_position, f'ЭМОЦИОНАЛЬНАЯ УСТОЙЧИВОСТЬ: {risky_score:.0f}/100',
            fontsize=18, fontweight='bold')
    create_progress_bar(ax, risky_score, 100, x_start, y_position - 0.04, bar_width, bar_height,
                       'green' if risky_score >= 70 else 'orange' if risky_score >= 50 else 'red')
    risk_labels = ["Низкая", "Средняя", "Высокая", "Очень высокая"]
    for i, label in enumerate(risk_labels):
        x_pos = 0.1 + (i * 0.175)
        ax.text(x_pos + 0.087, y_position - 0.08, label,
                ha='center', va='center', fontsize=12, color='darkblue')
    y_position -= 0.2
    ax.text(0.1, y_position, 'РЕКОМЕНДАЦИИ ПО УЛУЧШЕНИЮ ПРИВЫЧЕК:',
            fontsize=18, fontweight='bold')
    adjustments = habits_res.get('adjustments', {})
    notes = adjustments.get('notes', [])
    equity_adj = adjustments.get('equity_adjustment_pct', 0)
    y_position -= 0.05
    general_recommendations = []
    if discipline_score < 50:
        general_recommendations.append("• Настройте автоматические переводы для регулярных накоплений")
        general_recommendations.append("• Ведите учет доходов и расходов хотя бы раз в неделю")
    if risky_score < 50:
        general_recommendations.append("• Начните с консервативных инструментов для привыкания к рынку")
        general_recommendations.append("• Установите лимиты на проверку инвестиций (раз в неделю/месяц)")
    if discipline_score >= 70 and risky_score >= 70:
        general_recommendations.append("• Ваши привычки оптимальны для инвестирования")
        general_recommendations.append("• Рассмотрите более сложные инвестиционные стратегии")
    if equity_adj != 0:
        color = 'darkred' if equity_adj < 0 else 'darkgreen'
        general_recommendations.append(f'• Корректировка доли акций: {equity_adj:+.1f}%')
    for note in notes:
        general_recommendations.append(f'• {note}')
    if not general_recommendations:
        general_recommendations = [
            "• Регулярно анализируйте свои финансовые привычки",
            "• Постепенно увеличивайте финансовую грамотность",
            "• Ставьте реалистичные финансовые цели"
        ]
    for i, recommendation in enumerate(general_recommendations[:6]):
        ax.text(0.12, y_position - i * 0.04, recommendation,
                fontsize=14, color='darkblue')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    plt.tight_layout()
    fig.set_size_inches(16,10)
    plt.savefig(filename, dpi=300, facecolor='white', pad_inches=0)
    plt.close(fig)
    return filename

def generate_all_result_images(user_data, short_answers, habits_answers, risk_answers):
    metrics = compute_metrics_from_numeric(user_data) if user_data else None
    readiness_numeric = evaluate_readiness_numeric(metrics) if metrics else None
    short_res = process_financial_short(short_answers)
    habits_res = process_habits(habits_answers)
    risk_tol = compute_risk_tolerance(risk_answers)
    if metrics and metrics.get("age", 0) > 0 :
        risk_cap = compute_risk_capacity(
            metrics["age"], metrics["emergency_months"], metrics["dti"],
            metrics["average_debt_rate"], metrics["net_worth"], metrics["total_monthly_expenses"]
        )
    else:
        risk_cap = risk_tol * 0.8
    final_risk = finalize_risk_profile(risk_tol, risk_cap)
    image_files = {}
    if metrics and readiness_numeric and metrics.get("age", 0) > 0:
        print("   [Analysis] Генерируем financial_metrics.png")
        image_files['financial'] = create_financial_metrics_image(metrics, readiness_numeric, "financial_metrics.png")
    else:
        print("   [Analysis] Генерируем financial_short.png (т.к. нет цифровых данных)")
        image_files['financial'] = create_financial_short_image(short_res, "financial_short.png")
    print("   [Analysis] Генерируем risk_combined.png")
    image_files['risk_combined'] = create_risk_combined_image(final_risk)
    print("   [Analysis] Генерируем habits_profile.png")
    image_files['habits_profile'] = create_habits_profile_image(habits_res)
    return image_files
# --- 5. ФУНКЦИИ БОТА ---
def check_token_and_connection():
    global BOT_USER_ID
    url = f"{BASE_URL}/me"
    try:
        response = requests.get(url, params=AUTH_PARAMS, timeout=10) 
        response.raise_for_status()
        data = response.json()
        BOT_USER_ID = data.get('user_id')
        print(f"  Проверка соединения успешна.")
        print(f"   Имя вашего бота: {data.get('first_name', 'Неизвестно')}")
        print(f"   ID вашего бота: {BOT_USER_ID}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Ошибка подключения или авторизации: {e}")
        try:
            print(f"   Ответ сервера: {response.status_code}, {response.text}")
        except NameError:
             pass
        print("   Убедитесь, что ваш TOKEN действителен и у вас есть доступ к сети.")
        return False

def send_message_with_attachments(chat_id: int, text: str, attachments: list):
    url = f"{BASE_URL}/messages"
    payload = {
        "text": text,
        "attachments": attachments
    }
    request_params = {**AUTH_PARAMS, "chat_id": chat_id}
    try:
        response = requests.post(url, headers=HEADERS, json=payload, params=request_params, timeout=5)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при отправке сообщения: {e}")

def send_simple_message(chat_id: int, text: str):
    print(f"   ↩️ Отправляем новое сообщение в чат {chat_id}: '{text}'")
    send_message_with_attachments(chat_id, text, [])

def send_callback_answer(callback_id: str, notification_text: str = None, message_body: dict = None):
    url = f"{BASE_URL}/answers"
    request_params = {**AUTH_PARAMS, "callback_id": callback_id}
    payload = {
        "notification": notification_text,
        "message": message_body
    }
    if not notification_text and not message_body:
        payload["notification"] = " " 
    elif message_body:
        print(f"Отвечаем на callback {callback_id} (редактируем сообщение)")
    elif notification_text:
         print(f"Отправляем уведомление на callback: '{notification_text}'")
    try:
        response = requests.post(url, headers=HEADERS, json=payload, params=request_params, timeout=5)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при ответе на callback: {e}")
        try:
            print(f"   [DEBUG] Ответ сервера: {response.status_code}, {response.text}")
        except NameError:
             pass

# --- 6. ФУНКЦИИ ОТПРАВКИ КАРТИНОК  ---
def send_image_to_chat(chat_id: int, filepath: str, caption: str = ""):
    print(f"Отправляем изображение {filepath} в чат {chat_id}...")
    try:
        print("      - Шаг 1: Запрос URL для загрузки...")
        url_get_upload = f"{BASE_URL}/uploads"
        params_get_upload = {**AUTH_PARAMS, "type": "image"}
        response = requests.post(url_get_upload, params=params_get_upload, timeout=10)
        response.raise_for_status()
        upload_url = response.json().get("url")
        if not upload_url:
            print("Ошибка: Не удалось получить URL для загрузки.")
            return

        print("      - Шаг 2: Загрузка файла...")
        with open(filepath, 'rb') as f:
            files = {'data': (os.path.basename(filepath), f, 'image/png')}
            upload_response = requests.post(upload_url, files=files, timeout=30)
            upload_response.raise_for_status()
            upload_data = upload_response.json()
        
        if "photos" not in upload_data or not upload_data["photos"]:
             print("Ошибка: Некорректный ответ от сервера загрузки (нет 'photos').")
             pp(upload_data)
             return
             
        first_photo_key = list(upload_data["photos"].keys())[0]
        image_token = upload_data["photos"][first_photo_key].get("token")
        
        if not image_token:
            print("Ошибка: Не удалось извлечь токен изображения из ответа.")
            pp(upload_data)
            return
            
        print("      - Шаг 3: Файл загружен, получен токен. Отправка сообщения...")
        url_send_message = f"{BASE_URL}/messages"
        request_params = {**AUTH_PARAMS, "chat_id": chat_id}
        payload = {
            "text": caption,
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "token": image_token
                    }
                }
            ]
        }
        response_send = requests.post(url_send_message, headers=HEADERS, json=payload, params=request_params, timeout=10)
        response_send.raise_for_status()
        print(f"Изображение {filepath} успешно отправлено.")

    except requests.exceptions.RequestException as e:
        print(f"Ошибка при отправке изображения {filepath}: {e}")
        if 'response' in locals():
            print(f"   [DEBUG] Ответ сервера: {response.text}")
    except Exception as e:
        print(f"Непредвиденная ошибка при отправке {filepath}: {e}")

# --- 7. ФУНКЦИИ ОПРОСНИКА ---

def initialize_user_state(chat_id: int):
    """Инициализирует состояние (с разделением ответов и стадией)."""
    user_states[chat_id] = {
        "current_stage": 'consent', 
        "current_question_index": 0,
        "answers": {
            "numeric": {}, "short": {}, "habits": {}, "risk": {}
        },
        "locked": False
    }
    return user_states[chat_id]

def get_current_question(chat_id: int):
    if chat_id not in user_states:
        return None
    index = user_states[chat_id]["current_question_index"]
    if index < len(ALL_QUESTIONS):
        return ALL_QUESTIONS[index]
    return None

def advance_question(chat_id: int):
    if chat_id in user_states:
        user_states[chat_id]["current_question_index"] += 1

def create_keyboard_attachments(question: dict):
    if "scale" in question:
        options = [str(i) for i in question["scale"]]
    elif "options" in question:
        options = question["options"]
    else:
        return []
    buttons_row = []
    for i, option in enumerate(options):
        payload = f"{question['id']}_{i}" 
        buttons_row.append({
            "type": "callback",
            "text": option,
            "payload": payload
        })
    buttons_layout = [[button] for button in buttons_row]
    keyboard_attachment = {
        "type": "inline_keyboard",
        "payload": {
            "buttons": buttons_layout
        }
    }
    return [keyboard_attachment]

def send_question(chat_id: int, question: dict):
    index = user_states[chat_id]["current_question_index"]
    total = len(ALL_QUESTIONS)
    # Не показываем номер вопроса для пропущенных числовых
    q_num_display = index + 1
    if user_states[chat_id]["current_stage"] == 'short':
         q_num_display = index + 1 - len(financial_numeric_questions)
         total = total - len(financial_numeric_questions)

    text = f"[{q_num_display}/{total}] {question['text']}"
    print(f"   📝 Задаем вопрос {index + 1} ({question['id']})")
    if question.get("options") or question.get("scale"):
        attachments = create_keyboard_attachments(question)
        send_message_with_attachments(chat_id, text, attachments)
    else:
        send_simple_message(chat_id, text)

# --- 8. НОВАЯ ФУНКЦИЯ ЗАПРОСА СОГЛАСИЯ ---

def send_consent_question(chat_id: int):
    """Отправляет самый первый вопрос о согласии на числовые данные."""
    print(f"Запрос согласия на (числовые) данные для чата {chat_id}")
    text = ("Здравствуйте! Чтобы предоставить вам полный финансовый анализ, "
            "мне потребуются некоторые личные данные (доход, расходы, активы). "
            "Эти данные используются только для расчетов и нигде не сохраняются.\n\n"
            "Вы готовы предоставить эти данные?\n\n"
            "(Если вы откажетесь, я проведу анализ на основе только общих вопросов.)")
    
    attachments = [{
        "type": "inline_keyboard",
        "payload": { "buttons": [[
            { "type": "callback", "text": "Да, готов", "payload": "CONSENT_YES" },
            { "type": "callback", "text": "Нет, пропустить", "payload": "CONSENT_NO" }
        ]]}
    }]
    send_message_with_attachments(chat_id, text, attachments)

# --- 9. ФУНКЦИИ АНАЛИЗА (run_analysis...) ---

def prepare_numeric_data(numeric_answers: dict) -> dict:
    processed_data = {}
    for q in financial_numeric_questions:
        q_id = q["id"]
        q_type = q["type"]
        text_val = numeric_answers.get(q_id, "0")
        try:
            if q_type == "int":
                processed_data[q_id] = int(text_val)
            elif q_type == "float":
                processed_data[q_id] = float(text_val.replace(",", "."))
            else:
                processed_data[q_id] = text_val
        except ValueError:
            processed_data[q_id] = 0
            print(f"   [Analysis] Не удалось конвертировать '{text_val}' для {q_id}, используем 0.")
    if "debts" not in processed_data:
        processed_data["debts"] = []
    if "goals" not in processed_data:
        processed_data["goals"] = []
    return processed_data

def run_analysis_and_send_results(chat_id: int):
    """(Эта функция теперь вызывается ИЗ потока)"""
    print(f"[Thread] Запуск анализа для чата {chat_id}...")
    if chat_id not in user_states:
        print("[Thread] Ошибка: Состояние пользователя не найдено для анализа.")
        return

    state = user_states[chat_id]
    answers = state["answers"].copy()

    print("   [Thread] Шаг 1: Подготовка цифровых данных...")
    user_data = prepare_numeric_data(answers["numeric"])
    short_answers = answers["short"]
    habits_answers = answers["habits"]
    risk_answers = answers["risk"]

    print("   [Thread] Шаг 2: Генерация изображений...")
    try:
        image_files = generate_all_result_images(
            user_data, short_answers, habits_answers, risk_answers
        )
        print(f"   [Thread] Изображения сгенерированы: {image_files}")

        print("   [Thread] Шаг 3: Отправка изображений пользователю...")
        if image_files.get('financial'):
            send_image_to_chat(chat_id, image_files['financial'], "Ваша финансовая диагностика:")
            time.sleep(1)
        if image_files.get('risk_combined'):
            send_image_to_chat(chat_id, image_files['risk_combined'], "Ваш инвестиционный профиль:")
            time.sleep(1)
        if image_files.get('habits_profile'):
            send_image_to_chat(chat_id, image_files['habits_profile'], "Ваши финансовые привычки:")
            
    except Exception as e:
        print(f"[Thread] КРИТИЧЕСКАЯ ОШИБКА во время анализа или генерации: {e}")
        send_simple_message(chat_id, f"Произошла ошибка при анализе ваших данных: {e}")

def run_analysis_in_thread(chat_id: int):
    """
    Эта функция-обертка запускается в отдельном потоке,
    чтобы не блокировать основной цикл бота.
    """
    try:
        run_analysis_and_send_results(chat_id)
    except Exception as e:
        print(f"[Thread] Неперехваченная ошибка в потоке анализа: {e}")
        send_simple_message(chat_id, "Произошла критическая ошибка при создании отчета.")
    finally:
        if chat_id in user_states:
            user_states[chat_id]["locked"] = False
            print(f"[Thread] Состояние для chat_id {chat_id} разблокировано.")


# --- 10. ГЛАВНЫЙ ЦИКЛ БОТА ---

def run_quiz_bot():
    marker = None
    timeout_sec = 2
    print("🔄 Бот запущен (v7 - С запросом согласия)...")
    
    while True:
        try:
            # 1. Запрос обновлений
            url = f"{BASE_URL}/updates"
            polling_params = {
                "limit": 100, "timeout": timeout_sec, "marker": marker,
                "types": "message_created,message_callback,bot_started"
            }
            polling_params = {k: v for k, v in polling_params.items() if v is not None} 
            request_params = {**AUTH_PARAMS, **polling_params}
            
            response = requests.get(url, headers=HEADERS, params=request_params, timeout=timeout_sec + 5)
            response.raise_for_status()
            update_data = response.json()
            
            updates = update_data.get("updates", [])
            new_marker = update_data.get("marker")
            
            if new_marker is not None:
                marker = new_marker

            if updates:
                for update in updates:
                    update_type = update.get("update_type")
                    
                    # 2. Определение CHAT_ID
                    chat_id = None
                    sender_id = None
                    
                    if update_type == "message_created":
                        recipient = update.get("message", {}).get("recipient", {})
                        chat_id = recipient.get("chat_id") or recipient.get("user_id")
                        sender_id = update.get("message", {}).get("sender", {}).get("user_id")
                    elif update_type == "message_callback":
                        message = update.get("message", {})
                        recipient = message.get("recipient", {})
                        chat_id = recipient.get("chat_id") or recipient.get("user_id")
                        sender_id = update.get("user", {}).get("user_id")
                    elif update_type == "bot_started":
                        chat_id = update.get("user", {}).get("user_id")
                        sender_id = chat_id 
                    
                    if not chat_id: continue
                    if update_type == "message_created" and sender_id == BOT_USER_ID:
                        continue 

                    # 3. Обработка BOT_STARTED / ИНИЦИАЦИЯ
                    if update_type == "bot_started" or (update_type == "message_created" and chat_id not in user_states):
                        print(f"   ➡️ Старт/инициация опроса для чата {chat_id}")
                        initialize_user_state(chat_id)
                        send_consent_question(chat_id)
                        continue 

                    if update_type == "message_created":
                        if chat_id not in user_states: continue
                        
                        if user_states[chat_id]["current_stage"] == 'consent':
                            print(f"   [Main] Получен текст во время стадии согласия. Повторяем вопрос.")
                            send_consent_question(chat_id) # Повторно отправляем вопрос с кнопками
                            continue
                        
                        if user_states[chat_id].get("locked", False):
                            print(f"   [Main] Текстовый ответ во время блокировки. Игнорируем.")
                            continue
                        
                        current_question = get_current_question(chat_id)
                        text_answer = update.get("message", {}).get("body", {}).get("text", "")
                        
                        if current_question and (current_question["type"] in ["int", "float", "list"]):
                            user_states[chat_id]["answers"]["numeric"][current_question["id"]] = text_answer
                            print(f"Текстовый ответ на {current_question['id']} записан: {text_answer}")
                            
                            advance_question(chat_id) 
                            next_question = get_current_question(chat_id)
                            
                            if next_question:
                                send_question(chat_id, next_question)
                            else:
                                print(f"   [Main] Опрос завершен (текстом) для {chat_id}.")
                                send_simple_message(chat_id, "Опрос завершен! Анализирую данные и генерирую ваши отчеты... Это может занять 10-20 секунд.")
                                user_states[chat_id]["locked"] = True
                                threading.Thread(target=run_analysis_in_thread, args=(chat_id,)).start()
                        
                    # 5. Обработка MESSAGE_CALLBACK (Нажатие кнопки)
                    elif update_type == "message_callback":
                        callback_data = update.get("callback", {})
                        callback_id = callback_data.get("callback_id")
                        payload = callback_data.get("payload")
                        
                        if not (chat_id and callback_id and payload): continue
                        if chat_id not in user_states:
                            send_callback_answer(callback_id, notification_text="Произошла ошибка, начните опрос заново.")
                            continue
                        

                        if payload == "CONSENT_YES" or payload == "CONSENT_NO":
                            try:
                                user_states[chat_id]["locked"] = True 
                                
                                if payload == "CONSENT_YES":
                                    print(f"   [Main] Согласие (numeric) получено от {chat_id}.")
                                    user_states[chat_id]["current_stage"] = 'numeric'
                                    user_states[chat_id]["current_question_index"] = 0 
                                
                                elif payload == "CONSENT_NO":
                                    print(f"   [Main] Согласие (numeric) НЕ получено от {chat_id}. Пропускаем...")
                                    user_states[chat_id]["current_stage"] = 'short'
                                    user_states[chat_id]["current_question_index"] = len(financial_numeric_questions)

                                next_question = get_current_question(chat_id)
                                if next_question:
                                    index = user_states[chat_id]["current_question_index"]
                                    total_questions = len(ALL_QUESTIONS)
                                    
                                    q_num_display = index + 1
                                    total_display = total_questions
                                    if user_states[chat_id]["current_stage"] == 'short':
                                         q_num_display = 1 
                                         total_display = total_questions - len(financial_numeric_questions)
                                         
                                    text = f"[{q_num_display}/{total_display}] {next_question['text']}"
                                    attachments = create_keyboard_attachments(next_question)
                                    
                                    new_message_body = { "text": text, "attachments": attachments }
                                    send_callback_answer(callback_id, message_body=new_message_body)
                                else:
                                    send_callback_answer(callback_id, message_body={"text": "Опрос завершен.", "attachments": []})
                                    
                            except Exception as e:
                                 print(f"Ошибка обработки callback согласия: {e}")
                                 send_callback_answer(callback_id, notification_text="Ошибка обработки.")
                            finally:
                                if chat_id in user_states:
                                    user_states[chat_id]["locked"] = False 
                            
                            continue # Выходим, т.к. это был callback согласия


                        if user_states[chat_id].get("locked", False):
                            send_callback_answer(callback_id, notification_text="Пожалуйста, подождите...")
                            continue

                        try:
                            user_states[chat_id]["locked"] = True 
                            
                            current_question = get_current_question(chat_id)
                            if not current_question:
                                send_callback_answer(callback_id, notification_text="Опрос уже завершен.")
                                user_states[chat_id]["locked"] = False 
                                continue

                            q_id, option_index_str = payload.split('_', 1) 
                            
                            if q_id != current_question["id"]:
                                send_callback_answer(callback_id, notification_text="Вы уже ответили на этот вопрос.") 
                                user_states[chat_id]["locked"] = False 
                                continue
                                
                            option_index = int(option_index_str)
                            
                            if q_id.startswith('q'):
                                answer_value = current_question["options"][option_index]
                                user_states[chat_id]["answers"]["short"][q_id] = answer_value
                                print(f"Ответ на {q_id} (short) записан: {answer_value}")
                            elif q_id.startswith('h'):
                                answer_value = current_question["scale"][option_index]
                                user_states[chat_id]["answers"]["habits"][q_id] = answer_value
                                print(f"Ответ на {q_id} (habits) записан: {answer_value}")
                            elif q_id.startswith('r'):
                                answer_value = option_index
                                user_states[chat_id]["answers"]["risk"][q_id] = answer_value
                                print(f"Ответ на {q_id} (risk) записан: {answer_value}")
                            
                            advance_question(chat_id)
                            next_question = get_current_question(chat_id)
                            
                            new_message_body = None
                            if next_question:
                                index = user_states[chat_id]["current_question_index"]
                                total_questions = len(ALL_QUESTIONS)

                                # Корректируем отображение номера вопроса
                                q_num_display = index + 1
                                total_display = total_questions
                                if user_states[chat_id]["current_stage"] == 'short':
                                     q_num_display = index + 1 - len(financial_numeric_questions)
                                     total_display = total_questions - len(financial_numeric_questions)

                                text = f"[{q_num_display}/{total_display}] {next_question['text']}"
                                attachments = create_keyboard_attachments(next_question)
                                new_message_body = { "text": text, "attachments": attachments }
                                send_callback_answer(callback_id, message_body=new_message_body)
                                user_states[chat_id]["locked"] = False 
                            else:
                                # ОПРОС ЗАВЕРШЕН (нажатием кнопки)
                                print(f"   [Main] Опрос завершен (кнопкой) для {chat_id}.")
                                new_message_body = {
                                    "text": "Опрос завершен! Анализирую данные и генерирую ваши отчеты... Это может занять 10-20 секунд.",
                                    "attachments": [] 
                                }
                                send_callback_answer(callback_id, message_body=new_message_body)
                                # Запускаем поток (Блокировка снимется в потоке)
                                threading.Thread(target=run_analysis_in_thread, args=(chat_id,)).start()

                        except Exception as e:
                            print(f"Ошибка обработки callback: {e}")
                            send_callback_answer(callback_id, notification_text="Ошибка обработки ответа.")
                            if chat_id in user_states:
                                user_states[chat_id]["locked"] = False 
                            
        except requests.exceptions.RequestException as e:
            print(f"Ошибка в цикле Long Polling: {e}. Повторный опрос через 5 секунд.")
            time.sleep(5)
        except Exception as e:
            print(f"Непредвиденная ошибка: {e}. Перезапуск через 5 секунд.")
            time.sleep(5)

if __name__ == "__main__":
    if check_token_and_connection():
        run_quiz_bot()
    else:
        sys.exit(1)