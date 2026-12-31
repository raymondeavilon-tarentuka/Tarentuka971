PLANS = {
    "internat": {"weekly_fee": 500, "weekly_progress": 2},
    "demi": {"weekly_fee": 250, "weekly_progress": 1},
}


def _household_records(state, household_id):
    household = state.setdefault(str(household_id), {})
    household.setdefault("children", {})
    household.setdefault("educators", [])
    return household["children"]


def set_educator(state, household_id, sim_id, assigned):
    household = state.setdefault(str(household_id), {})
    household.setdefault("children", {})
    educators = household.setdefault("educators", [])
    sim_id = str(sim_id)
    if assigned and sim_id not in educators:
        educators.append(sim_id)
    elif not assigned and sim_id in educators:
        educators.remove(sim_id)


def educators_for(state, household_id):
    household = state.setdefault(str(household_id), {})
    household.setdefault("children", {})
    return household.setdefault("educators", [])


def enroll(state, household_id, sim_id, plan):
    if plan not in PLANS:
        raise ValueError("La formule doit être 'internat' ou 'demi'.")
    household = _household_records(state, household_id)
    if str(sim_id) in household:
        raise ValueError("Ce Sim est déjà inscrit.")
    household[str(sim_id)] = {
        "plan": plan,
        "status": "home",
        "visits_allowed": False,
        "visits": 0,
        "weeks": 0,
        "progress": 0,
        "arrears": 0,
    }


def withdraw(state, household_id, sim_id):
    household = _household_records(state, household_id)
    if str(sim_id) not in household:
        raise ValueError("Ce Sim n'est pas inscrit.")
    del household[str(sim_id)]


def get_record(state, household_id, sim_id):
    return _household_records(state, household_id).get(str(sim_id))


def set_status(state, household_id, sim_id, status):
    record = get_record(state, household_id, sim_id)
    if record is None:
        raise ValueError("Ce Sim n'est pas inscrit.")
    if status not in ("home", "internat"):
        raise ValueError("Statut inconnu.")
    record["status"] = status


def set_visits_allowed(state, household_id, sim_id, allowed):
    record = get_record(state, household_id, sim_id)
    if record is None:
        raise ValueError("Ce Sim n'est pas inscrit.")
    record["visits_allowed"] = allowed


def record_visit(state, household_id, sim_id):
    record = get_record(state, household_id, sim_id)
    if record is None:
        raise ValueError("Ce Sim n'est pas inscrit.")
    if record["plan"] != "internat":
        raise ValueError("Les visites concernent uniquement l'internat complet.")
    if not record["visits_allowed"]:
        raise ValueError("Les visites n'ont pas été autorisées par le parent.")
    if record["status"] != "internat":
        raise ValueError("Le Sim doit être à l'internat pour enregistrer une visite.")
    record["visits"] += 1


def record_week(state, household_id, sim_id, paid, supervised=True):
    record = get_record(state, household_id, sim_id)
    if record is None:
        raise ValueError("Ce Sim n'est pas inscrit.")

    plan = PLANS[record["plan"]]
    due = plan["weekly_fee"] + record["arrears"]
    if not paid:
        record["arrears"] = due
        return due, 0

    record["arrears"] = 0
    record["weeks"] += 1
    progress = plan["weekly_progress"] if supervised else 0
    record["progress"] += progress
    record["status"] = "home"
    return due, progress

