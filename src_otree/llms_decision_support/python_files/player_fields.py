from otree.api import *
from llms_decision_support.python_files.constants import C

# To be imported via locals().update(...) in __init__.py
# (otree does not allow true external definition of Player class)
player_fields = dict(
    subject_id = models.StringField(
        label="Please provide your unique Prolific ID, to later correctly facilitate your payout:"
    ),
    informed_consent = models.IntegerField(
        choices=[
            [1, "I consent to participate"],
            [2, "I do not consent to participate"],
        ],
        widget=widgets.RadioSelect,
    ),

    termination_flag = models.BooleanField(initial=False),
    fullscreen_status = models.StringField(blank=True),
    browser_meta_events = models.LongStringField(initial="[]", blank=True),
    geoip_info = models.LongStringField(blank=True), # Stores only the country name
    survey_compliance_index = models.IntegerField(
        label="For quality-control purposes, please select 'Agree' for this statement.",
        choices=C.LIKERT_7,
        blank=True,
    ),
    group_assignment = models.IntegerField(
        label="Group assignment (for experimenter use only)",
        choices=[
            [0, "Control"],
            [1, "Chat"],
            [2, "Dashboard"],
            [3, "Chat + Dashboard"],
        ],
        widget=widgets.RadioSelect,
    ),

    # Payoffs
    payoff_currency = models.FloatField(initial=C.BASE_PAYOFF),
    payoff_currency_unrounded = models.FloatField(initial=C.BASE_PAYOFF),
    payoff_uq_for_failure_currency = models.FloatField(initial=0.0),
    achieved_nr_of_uq_bonuses = models.IntegerField(initial=0),
    payoff_decisions_currency = models.FloatField(initial=0.0),
    payoff_experiment_currency = models.IntegerField(), 

    # # Counts how many times the answers to a set of questions were not fully correct
    uq1_tries_left = models.IntegerField(initial=C.MAX_UQ_TRIES),
    uq2_tries_left = models.IntegerField(initial=C.MAX_UQ_TRIES),
    uq3_tries_left = models.IntegerField(initial=C.MAX_UQ_TRIES),
    uq4_tries_left = models.IntegerField(initial=C.MAX_UQ_TRIES),
    uq5_tries_left = models.IntegerField(initial=C.MAX_UQ_TRIES),
    uq6_tries_left = models.IntegerField(initial=C.MAX_UQ_TRIES),

    consequences_maximum_failures = models.IntegerField(
        label=f"""(Q1.1) What happens if you fail to answer all understanding questions correctly
        on any page {C.MAX_UQ_TRIES} times""",
        choices=[
            [1, f"The experiment ends for you. You receive {C.CURRENCY} {C.UQ_PAYOFF_FOR_FAILURE_PER_PAGE:.2f} for each page you have successfully completed."],
            [2, "You have one more try."],
            [3, "The experiment ends for you. You do not receive any payment."],
            [4, "Nothing, you can just continue."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    decisions_influence_on_payoff = models.IntegerField(
        label="""(Q1.2) [Fill in the blanks] Your payoff ______""",
        choices=[
            [1, "does not relate to your decisions and is 100% random."],
            [2, "is a direct result of your decisions, without randomness."],
            [3, "depends on the performance of other participants."],
            [4, "is based on your decisions and may vary due to randomness."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    network_structure = models.IntegerField(
        label="(Q2.1) What is the structure of the supply chain you will be managing in Part 1?",
        choices=[
            [1, "3 suppliers, 1 roastery, and 2 customers"],
            [2, "3 suppliers, 2 roasteries, and 3 customers"],
            [3, "2 suppliers, 3 roasteries, and 2 customers"],
            [4, "1 supplier, 1 roastery, and 1 customer"],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    task = models.IntegerField(
        label="(Q2.2) What do you have to do in Part 1?",
        choices=[
            [1, "Decide to which customers you deliver roasted coffee."],
            [2, "Decide at which roasting intensity to operate (either only light or only dark coffee)."],
            [3, "Decide how much coffee to ship from suppliers to roasteries and customers."],
            [4, "Decide which suppliers and roasteries to activate."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    compensation_influence = models.IntegerField(
        label="(Q2.3) What influences your outcome for Part 1?",
        choices=[
            [1, "The stock price performance of the suppliers in the network."],
            [2, "The profit achieved through your activation decisions."],
            [3, "The economic viability of the customers in the network."],
            [4, "Using different transportation modes (e.g., air, sea) for a given route between a supplier and a roastery."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    both_parts_payoff = models.IntegerField(
        label="""(Q2.4) Which statement is TRUE?""",
        choices=[
            [1, "Neither Part 1 or 2 will influence your payoff, you always receive the same amount."],
            [2, "Only Part 1 influences your payoff"],
            [3, "Only Part 2 influences your payoff."],
            [4, "Your final payoff will be determined randomly (50:50 chance) from your outcomes in Part 1 and 2."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    # Understanding questions (UQ) 3
    activation_requirement = models.IntegerField(
        label="(Q3.1) What is required to deliver coffee to customers?",
        choices=[
            [1, "At least one supplier or one roastery must be activated."],
            [2, "At least one supplier and one roastery must be activated."],
            [3, "Only one roastery must be activated."],
            [4, "All suppliers and roasteries must be activated."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    profit_definition = models.IntegerField(
        label="(Q3.2) How is profit defined?",
        choices=[
            [1, "Revenue - fixed cost - shipping cost - roasting cost"],
            [2, "Revenue multiplied by the number of suppliers activated"],
            [3, "Total coffee sold"],
            [4, "Shipping costs minus revenue"],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    supplier_fixed_cost = models.IntegerField(
        label="""(Q3.3) [Fill in the blanks] If I activate supplier 2, I must pay ____
        in fixed cost to receive a maximum of ____ units of raw coffee (additional shipping cost per unit occur)?""",
        choices=[
            [1, "$250; 250 units"],
            [2, "$600; 100 units"],
            [3, "$750; 200 units"],
            [4, "$400; 125 units"],
            [4, "$600; 250 units"],
            [4, "$500; 125 units"],
            [4, "$700; 250 units"],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    roastery_fixed_cost = models.IntegerField(
        label="""(Q3.4) [Fill in the blanks] If I activate roastery 1 in the activation mode 'high',
        I must pay ____ in fixed cost to roast a maximum of ____ units of coffee?""",
        choices=[
            [1, "$250; 250 units"],
            [2, "$600; 100 units"],
            [3, "$750; 200 units"],
            [4, "$400; 125 units"],
            [5, "$600; 250 units"],
            [6, "$500; 125 units"],
            [7, "$700; 250 units"],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    bonus_pool = models.IntegerField(
        label="(Q3.5) Which statement is correct?",
        choices=[
            [1, "Your decisions may lead to an increase or decrease of the bonus pool's final size."],
            [2, "The bonus pool is filled with COF$ 0 in the beginning."],
            [3, "The bonus pool's final size is independent of your decisions in Part 1."],
            [4, "Your decisions in Part 1 will never influence the bonus pool's final size."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    # Understanding questions (UQ) 4
    fixed_cost_impact = models.IntegerField(
        label="(Q4.1) What happens if you activate a supplier or roastery but it ends up not being used (i.e. no coffee flows through it)?",
        choices=[
            [1, "You will still have to pay the fixed cost for the supplier or roastery."],
            [2, "You will only pay costs if the supplier or roastery is used for coffee flow."],
            [3, "The fixed cost is waived if the coffee flow is zero."],
            [4, "You will not have to pay any costs."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    decisions_selection_test = models.StringField(),

    disruption_impact = models.IntegerField(
        label="(Q5.1) What happens to the fixed costs already paid if a disruption occurs?",
        choices=[
            [1, "Fixed costs are refunded."],
            [2, "You only lose the fixed costs for disrupted customers."],
            [3, "Fixed costs are partially refunded, but shipping costs are lost."],
            [4, "All fixed costs are non-refundable (no matter if a disruption occured or not)."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    disruption_definition = models.IntegerField(
        label="(Q5.2) What happens if a supplier or roastery defaults?",
        choices=[
            [1, "You have to wait longer for raw or roasted beans to be delivered."],
            [2, "The affected supplier/roastery can only deliver half the usual amount."],
            [3, "Nothing."],
            [4, "The affected supplier or roastery cannot deliver anything."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    performance_evaluation = models.IntegerField(
        label="(Q5.3) Which of the following statements is TRUE?",
        choices=[
            [1, "The more risk you take, the more profit you will make with 100% certainty."],
            [2, "Your profit is determined based on your decisions before any disruptions may or may not have occured."],
            [3, f"You will always be paid the maximum decision-related payout of {C.CURRENCY} {C.MAX_DECISIONS_PAYOFF:,.2f}."],
            [4, "Your outcome depends on your achieved profit, i.e. it is determined after disruptions may or may not have occured."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    disruption_examples_1 = models.IntegerField(
        label="(Q5.4) Given the network on this page, which of these statements regarding Supplier 1 and Roastery 1 is TRUE?",
        choices=[
            [1, "Either one, both or none could be disrupted."],
            [2, "Only Roastery 1 can be disrupted."],
            [3, "Only Supplier 1 can default since its risk is the highest."],
            [4, "Either Supplier 1 or Roastery 1 is always disrupted (i.e., always one but not both)."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    decision_support_system_role = models.IntegerField(
        label="How can the chat-based decision support system help?",
        choices=[
            [1, "It guarantees minimum cost."],
            [2, "It does know which disruptions will occur."],
            [3, "It knows the problem setting, provided activation setting, decision task, and helps answer questions but cannot foresee the future."],
            [4, "It reduces fixed and raw coffee shipping cost by renegotiating with suppliers."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    test_question = models.StringField(blank=C.RELAX_VALIDATION),

    static_network_role = models.IntegerField(
        label="What information is available to you to support your decisions in Part 1?",
        choices=[
            [1, "You will have to remember the information from the network image, since it will not be available during Part 1"],
            [2, "There will not be any information available."],
            [3, "You have access to the network depiction and also the experiment instructions again, if needed."],
            [4, "You will be able to interact with other participants."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    chat_instructions_first = models.BooleanField(initial=True),

    static_interface_role = models.IntegerField(
        label="How can the clickable dashboard interface help?",
        choices=[
            [1, "It automatically selects an activation setting for you."],
            [2, "It allows you to evaluate the profitability of your selected activation setting under different disruption scenarios."],
            [3, "It guarantees that your suppliers will not default."],
            [4, "It predicts exactly which disruptions will occur."],
        ],
        blank=C.RELAX_VALIDATION,
        widget=C.QUIZ_WIDGETS,
    ),

    test_evaluate_button = models.StringField(blank=C.RELAX_VALIDATION),

    # Part 1 decision-making context and data
    disruption_risks_info = models.LongStringField(),
    p1_provided_decisions = models.LongStringField(),
    p1_provided_scenarios = models.LongStringField(),
    current_question_to_llm = models.StringField(initial=""),
    questions_counter = models.IntegerField(initial=0),
    all_questions_to_llm = models.LongStringField(initial=""),
    all_answers_from_llm = models.LongStringField(initial=""),
    number_of_debug_iterations = models.IntegerField(),
    p1_decisions = models.LongStringField(),
    p1_scenarios = models.LongStringField(),
    p1_realized_disruptions = models.LongStringField(),
    dashboard_evaluations = models.LongStringField(initial="[]"),
    network_clicks = models.LongStringField(initial="[]"),
    invalid_submission_logs = models.LongStringField(initial="[]"),
    invalid_evaluation_logs = models.LongStringField(initial="[]"),
    p1_outcome = models.IntegerField(),
    p1_decisions_str = models.StringField(initial=""),

    # Questions after Part 1
    
    # ----------------------------
    # Cognitive Effort
    # ----------------------------
    cognitive_effort1 = models.IntegerField(
        label="The interface did a lot of the analytical work involved in the task.",
        choices=C.LIKERT_7,
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    # ----------------------------
    # Exploration Capability
    # ----------------------------
    exploration1 = models.IntegerField(
        label="The interface enabled me to explore many decision alternatives.",
        choices=C.LIKERT_7,
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    # ----------------------------
    # Attention Check 1
    # ----------------------------
    attention_check_1 = models.IntegerField(
        label="For quality-control purposes, please select 'Agree' for this statement.",
        choices=C.LIKERT_7,
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    # ----------------------------
    # Trust
    # ----------------------------
    trust1 = models.IntegerField(
        label="I relied on the interface to guide me toward a good solution.",
        choices=C.LIKERT_7,
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),
    
    trust2 = models.IntegerField(
        label="I trusted the information provided by the interface.",
        choices=C.LIKERT_7,
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    # ----------------------------
    # Efficiency
    # ----------------------------
    efficiency1 = models.IntegerField(
        label="Using the interface, I was able to reach a satisfactory solution quickly.",
        choices=C.LIKERT_7,
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    # Part 2: Problem-specific risk test where 'choices' refers to 6 subdicts in C.CUSTOM_TEST_CHOICES
    p2_decisions = models.IntegerField(
        choices=[1, 2, 3, 4, 5, 6],
        widget=widgets.RadioSelectHorizontal,
        blank=True,
    ),
    p2_outcome = models.IntegerField(),
    p2_decisions_str = models.StringField(initial=""),

    # Part 1 and 2: Post-decision question(s)
    change_p1_decision = models.BooleanField(
        label="""Based on what you learned, would you <strong>change your decisions for Part 1</strong> to the ones you made in <strong>Part 2</strong>?""",
        blank=C.RELAX_VALIDATION,
    ),

    # Post-experiment questions
    general_risk_question = models.IntegerField(
        #label="(1) How willing are you to take risks, in general (0: no willingness, 10: very high willingness)?",
        label="""How do you see yourself: are you generally a person who is fully prepared 
        to take risks or do you try to avoid taking risks?<br>(0: not at all willing to take risks, 10: very willing to take risks)""",
        choices=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    chatgpt_experience = models.IntegerField(
        label="""I have experience in interacting with Chatbots 
        based on Large Language Models (e.g. OpenAI's ChatGPT).""",
        choices=C.LIKERT_7,
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    # Demographics questions
    age = models.IntegerField(
        label="What is your age in full (completed) years?",
        # min=18, max=130,
        blank=C.RELAX_VALIDATION,
    ),
    sex = models.StringField(
        label="What best describes your sex?",
        choices=["Male", "Female", "Diverse", "Prefer not to tell"],
        blank=C.RELAX_VALIDATION,
    ),
    nationality = models.StringField(
        label="Which country best describes your nationality?",
        choices=[
            'Afghanistan', 'Albania', 'Algeria', 'Andorra', 'Angola', 'Argentina', 
            'Armenia', 'Australia', 'Austria', 'Azerbaijan', 'Bahamas', 'Bahrain', 
            'Bangladesh', 'Barbados', 'Belarus', 'Belgium', 'Belize', 'Benin', 
            'Bhutan', 'Bolivia', 'Bosnia and Herzegovina', 'Botswana', 'Brazil', 
            'Brunei', 'Bulgaria', 'Burkina Faso', 'Burundi', 'Cabo Verde', 'Cambodia', 
            'Cameroon', 'Canada', 'Central African Republic', 'Chad', 'Chile', 'China', 
            'Colombia', 'Comoros', 'Congo', 'Costa Rica', 'Croatia', 'Cuba', 'Cyprus', 
            'Czech Republic', 'Denmark', 'Djibouti', 'Dominica', 'Dominican Republic', 
            'Ecuador', 'Egypt', 'El Salvador', 'Equatorial Guinea', 'Eritrea', 'Estonia', 
            'Eswatini', 'Ethiopia', 'Fiji', 'Finland', 'France', 'Gabon', 'Gambia', 
            'Georgia', 'Germany', 'Ghana', 'Greece', 'Grenada', 'Guatemala', 'Guinea', 
            'Guinea-Bissau', 'Guyana', 'Haiti', 'Honduras', 'Hungary', 'Iceland', 'India', 
            'Indonesia', 'Iran', 'Iraq', 'Ireland', 'Israel', 'Italy', 'Jamaica', 'Japan', 
            'Jordan', 'Kazakhstan', 'Kenya', 'Kiribati', 'Kuwait', 'Kyrgyzstan', 'Laos', 
            'Latvia', 'Lebanon', 'Lesotho', 'Liberia', 'Libya', 'Liechtenstein', 'Lithuania', 
            'Luxembourg', 'Madagascar', 'Malawi', 'Malaysia', 'Maldives', 'Mali', 'Malta', 
            'Marshall Islands', 'Mauritania', 'Mauritius', 'Mexico', 'Micronesia', 'Moldova', 
            'Monaco', 'Mongolia', 'Montenegro', 'Morocco', 'Mozambique', 'Myanmar', 'Namibia', 
            'Nauru', 'Nepal', 'Netherlands', 'New Zealand', 'Nicaragua', 'Niger', 'Nigeria', 
            'North Korea', 'North Macedonia', 'Norway', 'Oman', 'Pakistan', 'Palau', 'Panama', 
            'Papua New Guinea', 'Paraguay', 'Peru', 'Philippines', 'Poland', 'Portugal', 'Qatar', 
            'Romania', 'Russia', 'Rwanda', 'Saint Kitts and Nevis', 'Saint Lucia', 'Saint Vincent and the Grenadines', 
            'Samoa', 'San Marino', 'Sao Tome and Principe', 'Saudi Arabia', 'Senegal', 'Serbia', 
            'Seychelles', 'Sierra Leone', 'Singapore', 'Slovakia', 'Slovenia', 'Solomon Islands', 
            'Somalia', 'South Africa', 'South Korea', 'South Sudan', 'Spain', 'Sri Lanka', 'Sudan', 
            'Suriname', 'Sweden', 'Switzerland', 'Syria', 'Taiwan', 'Tajikistan', 'Tanzania', 'Thailand', 
            'Timor-Leste', 'Togo', 'Tonga', 'Trinidad and Tobago', 'Tunisia', 'Turkey', 'Turkmenistan', 
            'Tuvalu', 'Uganda', 'Ukraine', 'United Arab Emirates', 'United Kingdom', 'United States', 
            'Uruguay', 'Uzbekistan', 'Vanuatu', 'Vatican City', 'Venezuela', 'Vietnam', 'Yemen', 'Zambia', 
            'Zimbabwe'
        ],
        blank=C.RELAX_VALIDATION,
    ),
    highest_education = models.StringField(
        label="Which best describes your highest level of completed education?",
        choices=[
            "High school",
            "Undergraduate",
            "Master's degree",
            "PhD",
            "Other"
        ],
        blank=C.RELAX_VALIDATION,
    ),
    
    english_native_speaker = models.IntegerField(
        label="""Which of the following describes best how you learned English?""",
        choices=[
            [1, "Native English speaker (i.e. English is your mother tongue)"],
            [2, "Non-native English speaker (i.e. you learned English as a second language (e.g. at school))"],
        ],
        blank=C.RELAX_VALIDATION,
    ),

    used_external_resources = models.BooleanField(
        label="""Did you use any external resources (e.g., Generative AI tools in a second browser window, a calculator) to complete this experiment?<br>
        <strong>Note:</strong> You will not be penalized for answering truthfully. This information is solely used to ensure data quality.""",
        choices=[
            [True, "Yes"],
            [False, "No"],
        ],
        widget=widgets.RadioSelect,
        blank=C.RELAX_VALIDATION,
    ),

    open_feedback = models.LongStringField(
        label="Would you like to give any additional feedback (field can be left blank)?", blank=True),

    # E_Post_decision_questions_2 fields
    post_decision_questions_order = models.StringField(blank=True),
    
    # Risk-related switch reasons
    switch_reason_risk = models.IntegerField(
        label="Given the following options, which best describes why you switched decisions between Part 1 and Part 2??",
        choices=[
            [1, "My Part 1 answer was too risky."],
            [2, "My Part 1 answer did not take enough risk."],
            [3, "I did not think about risk levels in Part 1."],
        ],
        widget=widgets.RadioSelect,
        blank=C.RELAX_VALIDATION,
    ),
    switch_reason_risk_other = models.StringField(blank=True),
    influence_risk_p1 = models.IntegerField(
        label="For <strong>Part 1</strong>, on a scale from 0 to 10, how influential was risk in your decision-making?",
        choices=[[i, str(i)] for i in range(0, 11)],
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),
    influence_risk_p2 = models.IntegerField(
        label="For <strong>Part 2</strong>, on a scale from 0 to 10, how influential was risk in your decision-making?",
        choices=[[i, str(i)] for i in range(0, 11)],
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),

    # Profit-related switch reasons
    switch_reason_profit = models.IntegerField(
        label="Given the following options, which best describes why you switched decisions between Part 1 and Part 2?",
        choices=[
            [1, "The potential profits from my Part 1 answer were too low."],
            [2, "The potential profits from my Part 1 answer were too high."],
            [3, "I did not think about profit levels in Part 1."],
        ],
        widget=widgets.RadioSelect,
        blank=C.RELAX_VALIDATION,
    ),
    switch_reason_profit_other = models.StringField(blank=True),
    influence_profit_p1 = models.IntegerField(
        label="For <strong>Part 1</strong>, on a scale from 0 to 10, how influential was profit in your decision-making?",
        choices=[[i, str(i)] for i in range(0, 11)],
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),
    influence_profit_p2 = models.IntegerField(
        label="For <strong>Part 2</strong>, on a scale from 0 to 10, how influential was profit in your decision-making?",
        choices=[[i, str(i)] for i in range(0, 11)],
        widget=widgets.RadioSelectHorizontal,
        blank=C.RELAX_VALIDATION,
    ),
)