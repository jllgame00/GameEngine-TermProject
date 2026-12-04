"""Print only aggregate operator metrics; never emit raw log rows or ledger IDs."""
import collections
import json
from http.client import HTTPSConnection, HTTPException
from urllib.parse import urlsplit
from pathlib import Path
import re
import sqlite3
import sys
from contextlib import closing


def main(directory, client_logs):
    directory = Path(directory)
    statuses, errors, proxy, outcomes = (collections.Counter() for _ in range(4))
    ledger = directory / 'attempts.sqlite3'
    report = {}
    if ledger.is_file():
        with closing(sqlite3.connect(ledger.as_uri() + '?mode=ro', uri=True, timeout=2)) as db:
            count, participants = db.execute('SELECT COUNT(*), COUNT(DISTINCT invite) FROM attempts').fetchone()
        report.update(admitted=count, remaining=max(0, 220 - count), participants=participants)

    log = directory / 'backend.jsonl'
    if log.is_file():
        for line in log.read_text(encoding='utf8').splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get('event') == 'reaction' and type(row.get('status')) is int:
                statuses[row['status']] += 1
                tag = row.get('error')
                if isinstance(tag, str) and re.fullmatch(r'[a-z_]{1,48}', tag):
                    errors[tag] += 1
    counts = directory / 'proxy-counts.log'
    if counts.is_file():
        for line in counts.read_text(encoding='utf8').splitlines():
            match = re.fullmatch(r'([1-5][0-9]{2}) [0-9.]+', line)
            if match:
                proxy[match[1]] += 1
    for path in map(Path, client_logs):
        pattern = r'NPC result source=(mock|live|fallback|legacy) ready=[01] '
        outcomes.update(re.findall(pattern, path.read_text(encoding='utf8', errors='replace')))
    if outcomes:
        total = sum(outcomes.values())
        report['observed_client_results'] = dict(outcomes)
        report['fallback_fraction'] = outcomes['fallback'] / total
        report['generated_before_result_fraction'] = (outcomes['mock'] + outcomes['live']) / total
    report.update(backend_http_this_run=statuses, backend_errors_this_run=errors, proxy_http_all_runs=proxy)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    if sys.argv[1] == '--probe':
        url = urlsplit(sys.argv[2])
        try:
            with closing(HTTPSConnection(url.hostname, timeout=5)) as connection:
                connection.request('POST', url.path, headers={'Content-Type': 'application/json'}, body=b'')
                print(connection.getresponse().status)
        except (OSError, HTTPException):
            print(0)
    else:
        main(Path(sys.argv[1]).resolve(), sys.argv[2:])
