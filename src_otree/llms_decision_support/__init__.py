# import behavioral experiment software
from otree.api import *
import os
from pathlib import Path

# Make Gurobi license available throughout app (before first import gurobipy)
BASE_DIR = Path(__file__).resolve().parent
os.environ["GRB_LICENSE_FILE"] = str(BASE_DIR / "api_keys/gurobi.lic")

# import externalized otree modules
from llms_decision_support.python_files.constants import C
from llms_decision_support.python_files.player_fields import player_fields

# Player class and players_agent_dict needed before utils and pages imports
# (due to oTree; otherwise circular import error)
class Player(BasePlayer):
    # otree does not allow true external definition of Player class
    # Thus: import only externally defined fields
    locals().update(player_fields)
# Ensure each player has its own agent environment
players_agent_dict = {}

from llms_decision_support.python_files.pages import *
from llms_decision_support.python_files.utils import *

doc = """
This is an application to deploy our behavioral experiment setting for our
research topic large language models for supply chain decision support
"""

class Subsession(BaseSubsession):
    # Not needed
    pass

class Group(BaseGroup):
    # Not needed
    pass

if C.TESTING_MODE == True:
    start = [
        A0_Test_mode_choose_group,
    ]
else:
    start = [
        A0_Idle_before_start,
        A1_Introduction,
        A2_Experiment_overview,
    ]
uq_pages = [
    B_UQ1_Non_performance_payoff,
    B_UQ2_Setting_and_task,
    B_UQ3_Decisions_profit_etc,
    B_UQ4_Decision_selection,
    B_UQ5_Disruptions,
    B_UQ6_Decision_support,
    B_UQX_Summary,
]
experiment = [
    C_P1_Decision_making,
    C_P1_Post_decision_questions,
    D_P2_Decision_making,
    E1_Post_P2_Switch,
    E2_Post_P2_Reasons,
    F_Add_experiment_questions,
    G_P1_Outcome,
    H_P2_Outcome,
]
end = [
    I_Demographics,
    J_Final_page,
    K_No_consent,
]
page_sequence = start + uq_pages + experiment + end

# auto-define form fields to capture page start and end time
# (only possible after page sequence is set)
for page_class in page_sequence:
    page_name_str = page_class.__name__
    # use setattrb() outside of Player class to batch-define form fields
    # (no loops allowed in Player class)
    setattr(Player, f"{page_name_str}_start_time", models.StringField())
    setattr(Player, f"{page_name_str}_end_time", models.StringField())

    # Dynamically inject browser_meta_events into every page's form fields
    if C.ENABLE_BROWSER_MONITOR:
        if hasattr(page_class, 'get_form_fields'):
            original_get_form_fields = page_class.get_form_fields.__func__ if isinstance(page_class.get_form_fields, staticmethod) else page_class.get_form_fields
            def make_wrapper(orig):
                def wrapped(player):
                    fields = orig(player)
                    if fields is None:
                        fields = []
                    if "browser_meta_events" not in fields:
                        fields.append("browser_meta_events")
                    return fields
                return staticmethod(wrapped)
            page_class.get_form_fields = make_wrapper(original_get_form_fields)
        else:
            if hasattr(page_class, 'form_fields'):
                if "browser_meta_events" not in page_class.form_fields:
                    page_class.form_fields.append("browser_meta_events")
            else:
                page_class.form_fields = ["browser_meta_events"]