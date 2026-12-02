"""Authored integration expectations for Production customer gates."""
import json
from pathlib import Path


DATA = json.loads(Path(__file__).with_name('customer_identity_integration.json').read_text(encoding='utf8'))
BY_CLASS = DATA['customer_classes']
TUTORIAL = DATA['tutorial']


def additions(customer, visit):
    return {f'{customer}{visit}_PR24_{item["source"]}': item
            for item in DATA['additions'].get(f'{customer}{visit}', [])}


def integrated_rows(rows, customer, visit):
    extra = additions(customer, visit)
    merged = []
    for row in rows:
        merged.extend(key for key, item in extra.items() if item['before'] == row)
        merged.append(row)
    return merged


def integrated_lines(authored, customer, visit):
    return {**authored, **{key: item['text'] for key, item in additions(customer, visit).items()}}


def memory_line(line, title):
    return f'{line}\n지난 추천 음반 〈{title}〉'


def score_for_tags(tags, fields):
    return sum(value == fields[key] for key, value in zip(('Mood', 'Genre', 'Theme'), tags))
