CASES_BY_AREA = {
    'OR': [
        'Appendectomy',
        'Cesarean section',
        'Cholecystectomy',
        'Exploratory laparotomy',
        'Herniorrhaphy',
        'Mastectomy',
        'Thyroidectomy',
        'Other',
    ],
    'DR': [
        'Normal spontaneous vaginal delivery',
        'Cesarean delivery',
        'Assisted vaginal delivery',
        'Breech delivery',
        'Postpartum care',
        'Newborn resuscitation',
        'Assist',
        'Handle',
        'Newborn care',
        'Other',
    ],
}

CASES_BY_AREA['OTHER'] = list(dict.fromkeys(CASES_BY_AREA['OR'] + CASES_BY_AREA['DR']))
