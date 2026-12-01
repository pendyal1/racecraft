"""Curated questions. Answers stay on the server, separate from public case metadata."""
CASES = {
    'zandvoort': {
        'id': 'zandvoort', 'number': '01', 'title': 'The first-lap gamble',
        'location': 'Zandvoort', 'country': 'Netherlands', 'year': 2023,
        'date': '27 AUG 2023', 'difficulty': 'Rookie', 'minutes': '6–8',
        'question': 'Pérez stopped first. So why did Norris end up behind?',
        'intro': 'Two drivers. Two different calls. The opening laps turn the order inside out. Trace the moment their races diverged.',
        'window': [1, 10], 'focus': [11, 4], 'session_key': 9149,
        'drivers': [{'number':11,'code':'PER','name':'Sergio Pérez','color':'#54c7f6'}, {'number':4,'code':'NOR','name':'Lando Norris','color':'#ff9c45'}],
        'theme': 'rain', 'skill': 'Read a changing race',
        'analysis_window': [3, 4],
        'interpretation': 'The earlier switch to intermediates is consistent with Pérez gaining relative to Norris in the opening wet conditions. Their different tyre timing, the grip warning, and the crossing-time reversal support that reconstruction. The data does not isolate the exact contribution of tyres, traffic, or driving.',
        'unresolved': 'Timing cannot tell us who made the call, what either driver knew, or how a different decision would have played out.',
        'report': 'https://www.mclaren.com/racing/formula-1/2023/dutch-grand-prix/2023-dutch-grand-prix/',
        'report_label': 'McLaren · Dutch GP race report',
        'concepts': [['intermediate','inters','tyre','tire'], ['earlier','early','lap 1','first lap','later','lap 3'], ['rain','wet','grip','conditions']],
    },
    'silverstone': {
        'id': 'silverstone', 'number': '02', 'title': 'A lead in the balance',
        'location': 'Silverstone', 'country': 'United Kingdom', 'year': 2024,
        'date': '07 JUL 2024', 'difficulty': 'Contender', 'minutes': '7–9',
        'question': 'Norris was ahead. Where did Hamilton find the way past?',
        'intro': 'The track is changing again. A narrow lead becomes a chase without a conventional pass. Rebuild the sequence, one lap at a time.',
        'window': [35, 45], 'focus': [4, 44], 'session_key': 9558,
        'drivers': [{'number':4,'code':'NOR','name':'Lando Norris','color':'#ff9c45'}, {'number':44,'code':'HAM','name':'Lewis Hamilton','color':'#53d5bd'}],
        'theme': 'crossover', 'skill': 'Separate timing from causation',
        'analysis_window': [40, 42],
        'interpretation': 'Hamilton changed from intermediates to softs before Norris. The crossing-time order reversed after both changes were complete. This supports a pit-cycle crossover explanation, consistent with the published race account. The timing snapshot cannot allocate the entire reversal between the extra lap on intermediates, pit execution, and out-lap performance.',
        'unresolved': 'Pit-lane duration is not stationary wheel-change time or time lost relative to staying on track. This snapshot cannot establish a counterfactual result or team intent.',
        'report': 'https://www.fia.com/news/f1-hamilton-takes-emotional-record-breaking-ninth-win-silverstone-ahead-verstappen-and-norris',
        'report_label': 'FIA · British GP race report',
        'concepts': [['soft','slick','dry'], ['earlier','before','lap 38','lap 39','pit','stop'], ['intermediate','inters','crossover','drying']],
    },
    'singapore': {
        'id': 'singapore', 'number': '03', 'title': 'The night-time pursuit',
        'location': 'Marina Bay', 'country': 'Singapore', 'year': 2023,
        'date': '17 SEP 2023', 'difficulty': 'Strategist', 'minutes': '8–10',
        'question': 'Russell dropped back. What made his next charge possible?',
        'intro': 'Under the lights, the gap opens before it begins to disappear. Was it lost pace, a trade-off, or something else? Follow the evidence.',
        'window': [43, 59], 'focus': [63, 4], 'session_key': 9165,
        'drivers': [{'number':63,'code':'RUS','name':'George Russell','color':'#53d5bd'}, {'number':4,'code':'NOR','name':'Lando Norris','color':'#ff9c45'}],
        'theme': 'night', 'skill': 'Connect a strategic trade-off',
        'analysis_window': [46, 50],
        'interpretation': 'Russell traded immediate track time for a newer set of medium tyres during the virtual safety car. Norris stayed on his existing hards. Faster subsequent laps and a shrinking crossing-time deficit support the tyre-offset pursuit explanation. Neither the compound effect nor tyre age can be isolated from traffic and pace management.',
        'unresolved': 'A closing gap is not evidence that an overtake or win was inevitable. This case ends before the final laps and does not infer a mechanical issue or team instruction.',
        'report': 'https://www.mercedesamgf1.com/reports/race-report-2023-singapore-gp',
        'report_label': 'Mercedes · Singapore GP race report',
        'concepts': [['medium','fresh','newer','tyre','tire'], ['virtual','vsc','safety'], ['gap','faster','clos','pace','catch']],
    },
}
KINDS = ['laps', 'tyres', 'pits', 'gaps', 'weather', 'control']
PURPOSES = {
    'laps': ('Lap-time comparison', 'Locate a pace change. In-laps, out-laps and neutralised laps remain visible; do not treat them as clean pace.'),
    'tyres': ('Tyre stints', 'Establish which compound each driver used and when it changed. This alone cannot measure the compound advantage.'),
    'pits': ('Pit-stop log', 'Establish the stop sequence. The recorded duration covers the pit lane, not the stationary wheel change or net race-time loss.'),
    'gaps': ('Crossing-time gap', 'Compare completion timestamps for the same numbered lap. Positive means the first driver crossed later; this is not a live interval or official classification.'),
    'weather': ('Weather station', 'Check recorded rainfall and temperature near the race window. A station reading is not a track-wide grip measurement.'),
    'control': ('Race-control log', 'Find contemporary grip warnings and neutralisations. Messages may use the leader’s lap and need not concern either selected driver.'),
}

def public_case(case):
    return {k:v for k,v in case.items() if k not in {'analysis_window','interpretation','unresolved','concepts','report','report_label'}}
