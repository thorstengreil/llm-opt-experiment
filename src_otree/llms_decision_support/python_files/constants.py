from otree.api import *
from otree.api import BaseConstants
from openai import OpenAI
from autogen import config_list_from_json 
import os
import json
from pathlib import Path
import importlib
import numpy as np

class C(BaseConstants):
    NAME_IN_URL = 'supply_chain_decision_making'
    PLAYERS_PER_GROUP = None
    CURRENCY = "USD"
    NUM_ROUNDS = 1

    APP_NAME = "llms_decision_support"
    TESTING_MODE = False
    EXPERIMENT_MODE = "online"  # "online" or "in-person"
    RELAX_VALIDATION = False
    QUIZ_WIDGETS = None # Use None for dropdown, widgets.RadioSelect for toggle/radio buttons
    ENABLE_BROWSER_MONITOR = True

    REQUIRE_SUBJECT_ID = True

    # If True, alternatingly put players in the different groups (starting with group 0)
    # If False, all players are in one group, dependent on START_WITH_WHICH_GROUP
    ALTERNATING_GROUP_ASSIGNMENT = True
    START_WITH_WHICH_GROUP = 0   # 0, 1, 2, 3; if ALTERNATING_GROUP_ASSIGNMENT is False, otherwise this is ignored

    # Problem data (entity names)
    SUPPLIERS = ["supplier1", "supplier2", "supplier3"]
    ROASTERIES = ["roastery1", "roastery2"]
    CUSTOMERS = ["customer1", "customer2", "customer3"]

    FLAG_RANDOM_DISRUPTIONS = False
    FLAG_CALCULATE_PROVIDED_SOLUTION = False
    ENABLE_REMINDER_POPUP = True
    MIN_TIME_P1_DECISION = 45           # Minimum seconds recommended on the Part 1 decision page, i.e., before submitting without an early-warning note
    FLAG_KEEP_PREVIOUS_EVALUATIONS = False
    
    # LLM settings and relevant data
    FLAG_LLM_ACTIVE = True
    LLM_API_CALL_TIMEOUT = 20
    LLM_TOTAL_TIMEOUT = 30
    FAILED_ANSWER = "A technical error occurred. Please try again."

    # Load (private) OpenAI API key (needs to be put in a separate file named OAI_CONFIG_LIST in this json format: [{"api_key": "sk-xxxx..."}])
    openai_api_key = config_list_from_json(
        env_or_file=f"{APP_NAME}/api_keys/OAI_CONFIG_LIST",
    )
    os.environ["OPENAI_API_KEY"] = openai_api_key[0]["api_key"]

    # Test
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    # Get the source code from a local file in the same directory
    code_path_stoch = Path(__file__).with_name("coffee_stochastic.py")
    SRC_CODE_STOCH = open(code_path_stoch, "r").read()

    # Get example questions for in-context learning (i.e. add to prompt)
    try:
        with open(f"{APP_NAME}/data_files/icl_questions.json", 'r') as f:
            icl_qs = json.load(f)
            EXAMPLE_QA = json.dumps(icl_qs)
    except:
        EXAMPLE_QA = ""

    # Get helper documentation
    try:
        with open(f"{APP_NAME}/data_files/helper_doc.txt", 'r') as f:
            HELPER_DOC = f.read()
    except:
        HELPER_DOC = ""

    MODULE = importlib.import_module(APP_NAME)

    # PAYOFF DATA
    SHOW_UP_FEE = 0.05                   # For non-consenting participants
    if EXPERIMENT_MODE == "in-person":
        BASE_PAYOFF = 0.0              # For consenting in-person participants
    else:
        BASE_PAYOFF = 5.0               # For consenting online participants
    SCREEN_OUT_NO_UQ_PAGES_COMPL_FEE = 0.15

    # Settings for bonus regarding understanding questions
    DEACTIVATE_UQS = False   # Answering understanding questions not required if True
    NR_OF_UQ_PAGES = 6
    MAX_UQ_TRIES = 2
    UQ_PAYOFF_FOR_FAILURE_PER_PAGE = 0.50            # Adapt as needed
    
    # For provided Stochastic Programming Solution (max EV) excl. endowment
    DESIRED_AVG_MAX_PAYOFF = 14.0       # Adapt as needed
    
    # Problem-specific; adapt if different setting is used
    EXP_VALUE_OF_SP_SOLUTION = 2043     # [COF$]
    MAX_POSSIBLE_PROFIT = 3050          # [COF$]
    MIN_PROFIT = -2200                  # [COF$]
    MAX_EXP_VALUE_SOLUTION_SCENARIO_PROFIT = 4800     # [COF$]

    # Adjust endowment to get strightly positive payoffs (i.e. not == 0)
    ENDOWMENT_ADJUSTMENT = 10           # [COF$]
    
    # Calculate share of endowment
    AVAILABLE_FOR_DECISIONS_PAYOFF = DESIRED_AVG_MAX_PAYOFF - BASE_PAYOFF
    DISTANCE_MIN_TO_SP_MAX_EV_PROFIT = abs(MIN_PROFIT) + EXP_VALUE_OF_SP_SOLUTION
    MIN_PROFIT_SHARE_OF_DISTANCE = abs(MIN_PROFIT / DISTANCE_MIN_TO_SP_MAX_EV_PROFIT)

    ENDOWMENT_CURRENCY = AVAILABLE_FOR_DECISIONS_PAYOFF * MIN_PROFIT_SHARE_OF_DISTANCE
    EV_DECISIONS_ADD_ON_PAYOFF_CURRENCY = AVAILABLE_FOR_DECISIONS_PAYOFF - ENDOWMENT_CURRENCY

    # Calculate conversion rates
    CURRENCY_TO_COFD = EXP_VALUE_OF_SP_SOLUTION / EV_DECISIONS_ADD_ON_PAYOFF_CURRENCY
    COFD_TO_CURRENCY = 1 / CURRENCY_TO_COFD

    ENDOWMENT = ENDOWMENT_CURRENCY * CURRENCY_TO_COFD + ENDOWMENT_ADJUSTMENT

    # Calculate max payoffs
    MAX_DECISIONS_PAYOFF = (ENDOWMENT + MAX_POSSIBLE_PROFIT) * COFD_TO_CURRENCY
    TOTAL_MAX_PAYOFF = BASE_PAYOFF + MAX_DECISIONS_PAYOFF

    # Self-defined risk-aversion test (=Part 2)
    # 000001 added/subtracted to force rounding up (otherwise, sum is not 100% for this example when rounding to percentages with 0 decimal digits)
    # (numpy uses "banker's rounding", i.e. .5 figures are rounded up (down) if they are odd (even))
    # => we only have one .5 case (i.e. 0.285 or 28.5%) so it does not cancel out...
    ROUND = 0.000000001
    CUSTOM_TEST_CHOICES = [
        {'id': 1, 'ev': '$4,253', "cv": "29%", "sd": "$1,242", "scenarios": {4800: 0.613-ROUND, 4380: 0.285+ROUND, 610: 0.102}},
        {'id': 2, 'ev': "$4,250", "cv": "16%", "sd": "$678", "scenarios": {4690: 0.613-ROUND, 3925: 0.285+ROUND, 2600: 0.078, 2225: 0.024}},
        {'id': 3, 'ev': "$4,208", "cv": "9%", "sd": "$385", "scenarios": {4490: 0.613-ROUND, 4110: 0.078, 3725: 0.285+ROUND, 3050: 0.024}},
        {'id': 4, 'ev': "$4,148", "cv": "6%", "sd": "$228", "scenarios": {4225: 0.898, 3470: 0.102}},
        {'id': 5, 'ev': "$3,938", "cv": "4%", "sd": "$151", "scenarios": {3990: 0.613-ROUND, 3975: 0.285+ROUND, 3610: 0.078, 3220: 0.024}},
        {'id': 6, 'ev': "$3,870", "cv": "0%", "sd": "$0", "scenarios": {3870: 1.0}},
    ]

    # Common 7-point Likert scale
    LIKERT_7 = [
        [1, "Strongly<br>disagree"],
        [2, "Disagree"],
        [3, "Somewhat<br>disagree"],
        [4, "Neutral"],
        [5, "Somewhat<br>agree"],
        [6, "Agree"],
        [7, "Strongly<br>agree"],
    ]
    
    try:
        with open(f"{APP_NAME}/data_files/scenarios_and_probabilities.json", 'r') as f:
            s_and_ps_dict = json.load(f)
    except:
        pass
    
    def round_shares(shares):
        # total = sum(shares.values())
        rounded_shares = {k: round(v, 2) for k, v in shares.items()}  # Initial rounding
        remainder = round(1.00 - sum(rounded_shares.values()), 2)  # Compute remainder

        # Compute decimal remainders for ranking
        remainders = sorted(shares.keys(), key=lambda k: shares[k] - rounded_shares[k], reverse=True)

        # Distribute the remainder (add or subtract 0.01 to highest remainders)
        for i in range(int(remainder * 100)):  # Convert to cent units
            rounded_shares[remainders[i]] += 0.01  # Adjust top remainders first

        return rounded_shares

    # Transform values into nested dictionaries
    SCENARIOS_PROBS_DICT = {}
    for key, value in s_and_ps_dict.items():
        # Split by semicolon to get multiple key-value pairs
        nested_items = value.split("; ")
        
        # Convert to dictionary (splitting each "key: value" pair)
        nested_dict = {int(k.strip()): float(v) for k, v in (item.split(": ") for item in nested_items)}
        
        nested_dict = round_shares(nested_dict)
        
        # Store in the transformed dictionary
        SCENARIOS_PROBS_DICT[key] = nested_dict

    try:
        with open(f"{APP_NAME}/data_files/dashboard_evaluations_mapping.json", 'r') as f:
            DASHBOARD_MAPPING_DICT = json.load(f)
    except:
        DASHBOARD_MAPPING_DICT = {}