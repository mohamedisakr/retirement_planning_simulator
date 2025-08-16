def generate_planner_notes(success_rate, p10, median_balance, real_income):
    notes = []

    if success_rate >= 85:
        notes.append(
            "Sarah’s retirement plan appears robust, with a high probability of sustaining her desired income until age 90.")
    elif success_rate >= 70:
        notes.append("Sarah’s plan is moderately strong, but she may want to consider increasing contributions or delaying retirement by 2–3 years to improve confidence.")
    else:
        notes.append("Sarah’s retirement outlook is at risk. A lower success rate suggests she should reassess her retirement age, contribution level, or spending expectations.")

    if p10 < 50000:
        notes.append(
            "The 10th percentile outcome is quite low, indicating vulnerability to poor market conditions or unexpected expenses.")
    if median_balance < real_income * 2:
        notes.append(
            "The median final balance may not provide much cushion beyond basic retirement needs.")

    notes.append(
        "Consider modeling additional goals such as university savings or mortgage payoff to create a more holistic plan.")

    return notes
