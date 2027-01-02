"""A made-up world of two towns, a road, a boat and a flight, small enough to work out by hand.

    x:   10     20  30  40      60      80          the land is x 0 to 50 and the sea 50 to 100
    y 50 home - 1 - 2 - 3 ~ 4 (sea) ~ far            home and far have an embassy
    y 20                  ham                        a village no road reaches, nearest to circle 3
"""


def world():
    return {
        'size': [100, 100], 'scale': {'km_per_px': 2},
        'places': [
            {'id': 'home', 'name': 'Home', 'kind': 'city', 'x': 10, 'y': 50},
            {'id': 'home-embassy', 'name': 'Embassy', 'kind': 'landmark', 'x': 11, 'y': 50, 'in': 'home'},
            {'id': 'far', 'name': 'Far', 'kind': 'city', 'x': 80, 'y': 50},
            {'id': 'far-embassy', 'name': 'Embassy', 'kind': 'landmark', 'x': 81, 'y': 50, 'in': 'far'},
            {'id': 'ham', 'name': 'Ham', 'kind': 'village', 'x': 42, 'y': 20},
            {'id': 'forway', 'name': 'Forway', 'kind': 'city', 'x': 10, 'y': 90},
            {'id': 'warm-inn', 'name': 'Warm Inn', 'kind': 'poi', 'x': 31, 'y': 52},
            {'id': 'lost-camp', 'name': 'Lost Camp', 'kind': 'poi', 'x': 5, 'y': 5},
            {'id': 'beyond', 'name': 'Beyond', 'kind': 'city', 'x': 100, 'y': 0, 'off_map': True},
        ],
        'unnamed': [],
        'circles': [
            {'id': 1, 'x': 20, 'y': 50, 'look': 'black'}, {'id': 2, 'x': 30, 'y': 50, 'look': 'black'}, {'id': 3, 'x': 40, 'y': 50, 'look': 'black'},
            {'id': 4, 'x': 60, 'y': 50, 'look': 'deep blue'}, {'id': 5, 'x': 99, 'y': 99, 'look': 'deep blue'}, {'id': 6, 'x': 10, 'y': 70, 'look': 'black'},
        ],
        'routes': [
            {'from': 'home', 'to': 'far', 'ids': [1, 2, 3, 4], 'look': 'black'},
            {'from': 'home', 'to': 'forway', 'ids': [6], 'look': 'black'},
        ],
        'lanes': [{'from': 'far', 'to': 'beyond', 'ids': [5], 'heading': 'east'}, {'from': 'far', 'ids': [4]}],
        'zones': [{'id': 'plain'}, {'id': 'sea'}],
        'economy': [{'id': 'east'}],
        'factions': [{'id': 'gang', 'areas': [{'id': 'gang-1', 'name': 'Gang', 'zones': ['land'], 'reach': ['water']}, {'id': 'gang-2', 'town': 'home'}, {'id': 'gang-3', 'village': 'ham', 'r': 4}]}],
        'danger': {'levels': [{'n': 1, 'title': 'Low'}], 'off_map': {'beyond': 3},
                   'places': {'home': {'r': 5}, 'far': {'r': 5, 'hash': 1}}, 'circles': {'2': {'bandits': 3}}},
    }


def zones():
    return {'size': [100, 100], 'regions': {'all': {}}, 'zones': [
        {'id': 'land', 'kind': 'land', 'region': 'all', 'hash': 4, 'nature': 1, 'bandits': 2, 'table': 'plain', 'economy': ['east'],
         'shapes': [[[0, 0], [50, 0], [50, 100], [0, 100]]]},
        {'id': 'water', 'kind': 'salt', 'region': 'all', 'hash': 2, 'nature': 2, 'bandits': 1, 'table': 'sea', 'economy': ['east'],
         'shapes': [[[50, 0], [100, 0], [100, 100], [50, 100]]]}]}


def water():
    return {'size': [50, 50], 'regions': [{'id': 'W1', 'zones': ['water']}]}


def habitats():
    return {'areas': [{'id': 'fields', 'zones': ['land'], 'towns': ['home']}, {'id': 'drawn', 'shapes': [[[1, 1], [2, 1], [2, 2]]]}]}


def stretches():
    walk, boat = ['shared', 'walk', 'private', 'winga'], ['private', 'winga']
    road, lane = ['home~far'], ['far~beyond']
    return [
        {'id': 'home~1', 'a': 'home', 'b': 1, 'on': 'land', 'who': walk, 'zones': ['land'], 'roads': road},
        {'id': '1~2', 'a': 1, 'b': 2, 'on': 'land', 'who': walk, 'zones': ['land'], 'roads': road},
        {'id': '2~3', 'a': 2, 'b': 3, 'on': 'land', 'who': walk, 'zones': ['land'], 'roads': road},
        {'id': '3~4', 'a': 3, 'b': 4, 'on': 'sea', 'who': boat, 'zones': ['land', 'water'], 'roads': road},
        {'id': 'far~4', 'a': 'far', 'b': 4, 'on': 'sea', 'who': boat, 'zones': ['water'], 'roads': road},
        {'id': 'home~6', 'a': 'home', 'b': 6, 'on': 'land', 'who': walk, 'zones': ['land'], 'roads': ['home~forway']},
        {'id': 'forway~6', 'a': 'forway', 'b': 6, 'on': 'land', 'who': walk, 'zones': ['land'], 'roads': ['home~forway']},
        {'id': 'far~5', 'a': 'far', 'b': 5, 'on': 'sea', 'who': ['private'], 'zones': ['water'], 'roads': lane},
    ]


def winga():
    return {'circles_per_day': 2, 'min_days': 1, 'same_town_days': 0, 'same_town_answer_days': 1, 'storm_days': 1, 'shore_km': 30,
            'outposts': {}, 'own_lines': [], 'open_ocean': [5], 'held_by': ['storm'], 'examples': [['home', 'far', 4, 2]], 'way_examples': [],
            'nearest_examples': [['ham', 'far']], 'storm_examples': [],
            'rest_stops': [{'id': 'stop', 'kind': 'winga-rest', 'by': [2]}]}


def rules():
    return {'_about': ['The rules.'], 'fares': {'main_roads': [['home', 'far']]}, 'ways': [{'id': 'shared'}, {'id': 'walk'}],
            'crossings': [{'name': 'ferry', 'place': 'far', 'sides': [['home'], []]}], 'private_only': {'places': ['far']},
            'guild_rides': [{'name': 'guild', 'house': 'home-embassy', 'stops': {'home': 'warm-inn'}, 'roads': [['home', 'far']]}], 'winga_mail': winga()}
