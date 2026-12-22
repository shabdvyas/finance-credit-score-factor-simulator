"""Credit score factor simulator (educational model, 300-900 scale).

Scores five commonly cited factors with weights and shows how changing
behaviour (paying on time, lowering utilisation, etc.) moves the score.
This is a teaching model, not any bureau's real formula.
"""
from dataclasses import dataclass


WEIGHTS = {
    "payment_history": 0.35,
    "utilisation": 0.30,
    "credit_age": 0.15,
    "credit_mix": 0.10,
    "new_enquiries": 0.10,
}


@dataclass
class CreditProfile:
    on_time_payments_pct: float      # 0-100
    card_limit: float
    card_balance: float
    oldest_account_years: float
    has_card: bool = True
    has_loan: bool = False
    hard_enquiries_6m: int = 0
    missed_payments_12m: int = 0

    @property
    def utilisation_pct(self):
        if self.card_limit <= 0:
            return 0.0
        return 100 * self.card_balance / self.card_limit


def payment_score(profile):
    score = profile.on_time_payments_pct
    score -= profile.missed_payments_12m * 12
    return max(0.0, min(100.0, score))


def utilisation_score(profile):
    util = profile.utilisation_pct
    if util <= 10:
        return 100.0
    if util <= 30:
        return 85.0 - (util - 10)
    if util <= 50:
        return 65.0 - (util - 30) * 1.2
    if util <= 80:
        return 41.0 - (util - 50) * 0.8
    return max(0.0, 17.0 - (util - 80) * 0.8)


def age_score(profile):
    return min(100.0, profile.oldest_account_years * 12)


def mix_score(profile):
    kinds = int(profile.has_card) + int(profile.has_loan)
    return {0: 20.0, 1: 65.0, 2: 100.0}[kinds]


def enquiry_score(profile):
    return max(0.0, 100.0 - profile.hard_enquiries_6m * 18)


FACTOR_FUNCS = {
    "payment_history": payment_score,
    "utilisation": utilisation_score,
    "credit_age": age_score,
    "credit_mix": mix_score,
    "new_enquiries": enquiry_score,
}


def factor_breakdown(profile):
    return {name: round(func(profile), 1) for name, func in FACTOR_FUNCS.items()}


def credit_score(profile):
    breakdown = factor_breakdown(profile)
    weighted = sum(breakdown[name] * WEIGHTS[name] for name in WEIGHTS)
    return round(300 + weighted * 6)  # 0-100 -> 300-900


def band(score):
    if score >= 750:
        return "Excellent"
    if score >= 700:
        return "Good"
    if score >= 650:
        return "Fair"
    if score >= 550:
        return "Poor"
    return "Very poor"


def improvement_tips(profile):
    tips = []
    if profile.utilisation_pct > 30:
        pay = profile.card_balance - 0.30 * profile.card_limit
        tips.append(f"Pay Rs {pay:,.0f} to bring utilisation to 30%")
    if profile.missed_payments_12m:
        tips.append("Set autopay for at least the minimum due")
    if profile.hard_enquiries_6m >= 3:
        tips.append("Pause new credit applications for 6 months")
    if not profile.has_loan and not profile.has_card:
        tips.append("Start with one secured card and use it lightly")
    return tips or ["Keep doing what you are doing"]

def simulate(profile, **changes):
    """Return (new_score, delta) for a hypothetical change."""
    import copy
    clone = copy.deepcopy(profile)
    for key, value in changes.items():
        setattr(clone, key, value)
    new = credit_score(clone)
    return new, new - credit_score(profile)
def main():
    me = CreditProfile(on_time_payments_pct=92, card_limit=200000,
                       card_balance=110000, oldest_account_years=4,
                       has_card=True, has_loan=True,
                       hard_enquiries_6m=2, missed_payments_12m=1)
    score = credit_score(me)
    print(f"Utilisation: {me.utilisation_pct:.0f}% of Rs {me.card_limit:,.0f}")
    print("Factor scores (0-100):")
    for name, value in factor_breakdown(me).items():
        bar = "#" * int(value / 5)
        print(f"  {name:<16} {value:>5}  {bar}")
    print(f"\nSimulated score: {score} ({band(score)})")
    print("\nWhat-if scenarios:")
    scenarios = [
        ("Pay balance down to Rs 40,000", {"card_balance": 40000}),
        ("No missed payments for a year", {"missed_payments_12m": 0,
                                            "on_time_payments_pct": 100}),
        ("Three more hard enquiries", {"hard_enquiries_6m": 5}),
        ("Both fixes together", {"card_balance": 40000,
                                 "missed_payments_12m": 0,
                                 "on_time_payments_pct": 100}),
    ]
    for label, change in scenarios:
        new, delta = simulate(me, **change)
        print(f"  {label:<34} -> {new} ({delta:+d})")
    print("\nTips:")
    for tip in improvement_tips(me):
        print(f"  - {tip}")
if __name__ == "__main__":
    main()
