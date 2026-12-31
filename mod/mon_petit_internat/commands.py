import json
import os

import services
import sims4
import sims4.log
import sims4.paths
from protocolbuffers import Consts_pb2
from sims.sim_info_types import Age

from . import rules


logger = sims4.log.Logger("MonPetitInternat")
STATE_PATH = os.path.join(sims4.paths.USER_DATA_ROOT, "mon_petit_internat.json")
ELIGIBLE_AGES = (Age.TODDLER, Age.CHILD, Age.TEEN)
EDUCATOR_AGES = (Age.YOUNGADULT, Age.ADULT, Age.ELDER)


def _output(connection):
    return sims4.commands.CheatOutput(connection)


def _load_state():
    try:
        with open(STATE_PATH, "r") as state_file:
            return json.load(state_file)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as error:
        logger.error("Fichier de sauvegarde internat invalide: {}".format(error))
        raise


_state = _load_state()


def _save_state():
    temporary_path = STATE_PATH + ".tmp"
    with open(temporary_path, "w") as state_file:
        json.dump(_state, state_file, sort_keys=True)
    os.replace(temporary_path, STATE_PATH)


def _active_household_or_report(output):
    household = services.active_household()
    if household is None:
        output("Charge un foyer actif avant d'utiliser le mod.")
        return None
    return household


def _sim_or_report(sim_id, household, output, educator=False):
    try:
        if educator:
            return _get_educator(sim_id, household)
        return _get_sim(sim_id, household)
    except ValueError as error:
        output(str(error))
        return None


def _household_id(household):
    return household.id


def _get_sim(sim_id, household):
    sim_info = services.sim_info_manager().get(sim_id)
    if sim_info is None:
        raise ValueError("Sim introuvable. Utilise internat.liste pour voir les identifiants.")
    if sim_info.household is None or sim_info.household.id != household.id:
        raise ValueError("Le Sim doit appartenir au foyer actif.")
    if sim_info.age not in ELIGIBLE_AGES:
        raise ValueError("Seuls les bambins, enfants et ados peuvent être inscrits.")
    return sim_info


def _get_educator(sim_id, household):
    sim_info = services.sim_info_manager().get(sim_id)
    if sim_info is None:
        raise ValueError("Sim introuvable. Utilise internat.liste pour voir les identifiants.")
    if sim_info.household is None or sim_info.household.id != household.id:
        raise ValueError("L'éducateur doit appartenir au foyer actif.")
    if sim_info.age not in EDUCATOR_AGES:
        raise ValueError("Un éducateur doit être un jeune adulte, adulte ou senior.")
    return sim_info


def _name(sim_info):
    return "{} {}".format(sim_info.first_name, sim_info.last_name).strip()


def _skill_progress(sim_info):
    tracker = getattr(sim_info, "skill_tracker", None)
    if tracker is None:
        return False

    age_name = str(sim_info.age).lower()
    matching_skills = []
    for skill in tracker:
        stat_type = getattr(skill, "stat_type", None)
        name = getattr(stat_type, "__name__", "").lower()
        if "toddler" in age_name and "toddler" not in name:
            continue
        if "child" in age_name and "child" not in name:
            continue
        if "teen" in age_name and ("toddler" in name or "child" in name):
            continue
        matching_skills.append(skill)

    if not matching_skills:
        return False
    skill = min(matching_skills, key=lambda item: item.get_user_value())
    skill.add_value(0.25)
    return True


@sims4.commands.Command("internat.liste", command_type=sims4.commands.CommandType.Live)
def list_eligible_sims(_connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    found = False
    for sim_info in services.sim_info_manager().values():
        if (
            sim_info.household is not None
            and sim_info.household.id == household.id
            and sim_info.age in ELIGIBLE_AGES
        ):
            output("{} — ID {}".format(_name(sim_info), sim_info.sim_id))
            found = True
    if not found:
        output("Aucun bambin, enfant ou ado dans le foyer actif.")


@sims4.commands.Command("internat.inscrire", command_type=sims4.commands.CommandType.Live)
def enroll_sim(sim_id: int, plan: str, _connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    sim_info = _sim_or_report(sim_id, household, output)
    if sim_info is None:
        return
    try:
        rules.enroll(_state, _household_id(household), sim_id, plan.lower())
        _save_state()
    except ValueError as error:
        output(str(error))
        return
    output("{} inscrit en {}.".format(_name(sim_info), plan.lower()))


@sims4.commands.Command("internat.retirer", command_type=sims4.commands.CommandType.Live)
def withdraw_sim(sim_id: int, _connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    sim_info = _sim_or_report(sim_id, household, output)
    if sim_info is None:
        return
    try:
        rules.withdraw(_state, _household_id(household), sim_id)
        _save_state()
    except ValueError as error:
        output(str(error))
        return
    output("Inscription annulée.")


@sims4.commands.Command("internat.autoriser_visites", command_type=sims4.commands.CommandType.Live)
def authorize_visits(sim_id: int, choice: str, _connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    sim_info = _sim_or_report(sim_id, household, output)
    if sim_info is None:
        return
    if choice.lower() not in ("oui", "non"):
        output("Utilisation: internat.autoriser_visites <sim_id> oui|non")
        return
    try:
        rules.set_visits_allowed(
            _state, _household_id(household), sim_id, choice.lower() == "oui"
        )
        _save_state()
    except ValueError as error:
        output(str(error))
        return
    output("Autorisation des visites mise à jour.")


@sims4.commands.Command("internat.educateur", command_type=sims4.commands.CommandType.Live)
def set_educator(sim_id: int, choice: str, _connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    sim_info = _sim_or_report(sim_id, household, output, educator=True)
    if sim_info is None:
        return
    if choice.lower() not in ("oui", "non"):
        output("Utilisation: internat.educateur <sim_id> oui|non")
        return
    rules.set_educator(
        _state, _household_id(household), sim_id, choice.lower() == "oui"
    )
    _save_state()
    output(
        "{} {} comme éducateur.".format(
            _name(sim_info),
            "est inscrit" if choice.lower() == "oui" else "n'est plus inscrit",
        )
    )


@sims4.commands.Command("internat.depart", command_type=sims4.commands.CommandType.Live)
def depart_sim(sim_id: int, _connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    sim_info = _sim_or_report(sim_id, household, output)
    if sim_info is None:
        return
    try:
        rules.set_status(_state, _household_id(household), sim_id, "internat")
        _save_state()
    except ValueError as error:
        output(str(error))
        return
    output("{} est marqué comme présent à l'internat.".format(_name(sim_info)))


@sims4.commands.Command("internat.retour", command_type=sims4.commands.CommandType.Live)
def return_home(sim_id: int, _connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    sim_info = _sim_or_report(sim_id, household, output)
    if sim_info is None:
        return
    try:
        rules.set_status(_state, _household_id(household), sim_id, "home")
        _save_state()
    except ValueError as error:
        output(str(error))
        return
    output("{} est marqué comme rentré à la maison.".format(_name(sim_info)))


@sims4.commands.Command("internat.visite", command_type=sims4.commands.CommandType.Live)
def record_parent_visit(sim_id: int, _connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    sim_info = _sim_or_report(sim_id, household, output)
    if sim_info is None:
        return
    try:
        rules.record_visit(_state, _household_id(household), sim_id)
        _save_state()
    except ValueError as error:
        output(str(error))
        return
    record = rules.get_record(_state, _household_id(household), sim_id)
    output("Visite enregistrée pour {} ({} au total).".format(_name(sim_info), record["visits"]))


@sims4.commands.Command("internat.semaine", command_type=sims4.commands.CommandType.Live)
def process_week(_connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    household_state = _state.get(str(_household_id(household)), {})
    records = household_state.get("children", {})
    if not records:
        output("Aucun enfant inscrit dans le foyer actif.")
        return

    supervised = bool(household_state.get("educators", []))
    sim_manager = services.sim_info_manager()
    for sim_id, record in records.items():
        sim_info = sim_manager.get(int(sim_id))
        if (
            sim_info is None
            or sim_info.household is None
            or sim_info.household.id != household.id
        ):
            continue
        plan = rules.PLANS[record["plan"]]
        due = plan["weekly_fee"] + record["arrears"]
        paid = household.funds.money >= due
        if paid:
            household.funds.add(-due, Consts_pb2.TELEMETRY_MONEY_CHEAT, None)
        charged, progress = rules.record_week(
            _state, _household_id(household), sim_info.sim_id, paid, supervised
        )
        skill_gained = _skill_progress(sim_info) if paid and supervised else False
        if paid:
            output(
                "{}: -{} §, progression +{}, compétence {}.".format(
                    _name(sim_info),
                    charged,
                    progress,
                    (
                        "améliorée"
                        if skill_gained
                        else "indisponible ou aucun éducateur"
                    ),
                )
            )
        else:
            output(
                "{}: fonds insuffisants, {} § dus.".format(
                    _name(sim_info), record["arrears"]
                )
            )
    _save_state()


@sims4.commands.Command("internat.etat", command_type=sims4.commands.CommandType.Live)
def show_status(_connection=None):
    output = _output(_connection)
    household = _active_household_or_report(output)
    if household is None:
        return
    household_state = _state.get(str(_household_id(household)), {})
    records = household_state.get("children", {})
    if not records:
        output("Aucun enfant inscrit dans le foyer actif.")
    educator_ids = household_state.get("educators", [])
    sim_manager = services.sim_info_manager()
    for educator_id in educator_ids:
        educator = sim_manager.get(int(educator_id))
        if educator is not None:
            output("Éducateur : {}".format(_name(educator)))
    for sim_id, record in records.items():
        sim_info = sim_manager.get(int(sim_id))
        name = _name(sim_info) if sim_info is not None else "Sim {}".format(sim_id)
        output(
            "{} — {}, {}, semaines {}, progression {}, visites {}, impayés {} §.".format(
                name,
                record["plan"],
                "à l'internat" if record["status"] == "internat" else "à la maison",
                record["weeks"],
                record["progress"],
                record["visits"],
                record["arrears"],
            )
        )

