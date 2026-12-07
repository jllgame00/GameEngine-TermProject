import json, unittest
from pathlib import Path
from unittest.mock import patch
import backend

class CampaignTest(unittest.TestCase):
    def test_production_catalog_matches_the_five_day_schedule(self):
        catalog = json.loads(Path(backend.__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        schedule = [
            ('A_Visit1', 'B_V1'), ('C_V1', 'D_Final_V1'), ('A_Visit2', 'B_V2'),
            ('C_V2', 'E_Final_V1'), ('A_Visit3', 'B_V3', 'F_Final_V1'),
        ]
        self.assertEqual(list(catalog['visits']), [visit for day in schedule for visit in day])
        for number, day in enumerate(schedule, 1):
            self.assertEqual([catalog['visits'][visit]['day'] for visit in day], [number] * len(day))
        backend.verify_catalog(catalog)

    def test_final_first_visits_match_record_metadata_and_keep_their_exit(self):
        root = Path(backend.__file__).resolve().parents[1]
        catalog = json.loads((root / 'LLM/catalog.json').read_text(encoding='utf-8-sig'))
        authored = json.loads((root / 'Unreal/phase10_customer_content.json').read_text(encoding='utf-8'))
        for customer, best in zip('DEF', ('RS008', 'RS006', 'RS010'), strict=True):
            visit = catalog['visits'][f'{customer}_Final_V1']
            source = authored[customer]
            self.assertEqual(visit['story'], source['story'])
            self.assertEqual(len(visit['results']), 12)
            self.assertEqual([rid for rid, r in visit['results'].items() if r['grade'] == 'BEST'], [best])
            for rid, result in visit['results'].items():
                record = catalog['records'][rid]
                score = sum(a == record[k] for k, a in zip(('mood', 'genre', 'theme'), source['tags'], strict=True))
                self.assertEqual(result['grade'], ('POOR', 'POOR', 'GOOD', 'BEST')[score])
                for ordering in ('music_first', 'action_first'):
                    self.assertTrue(result[ordering].endswith('\n\n' + source['exit']))
            self.assertEqual(len({r['music_first'] for r in visit['results'].values()}), 12)

    def test_diagnostic_samples_use_only_active_visits(self):
        catalog = json.loads(Path(backend.__file__).with_name('catalog.json').read_text(encoding='utf-8-sig'))
        for suite, grades in (('first-visits', ['BEST', 'GOOD', 'POOR']), ('revisits', ['BEST', 'POOR', 'BEST'])):
            observed = []
            def react(_, body, *, generative):
                self.assertTrue(generative)
                observation = backend.build_generative_observation(catalog, body)
                observed.append(observation['grade'])
                return backend.generate_mock(observation)
            with patch('backend.ExaoneProvider'), patch('backend.ReactionService') as service, \
                    patch('backend.time.sleep'), patch('backend.metrics'):
                service.return_value.react.side_effect = react
                self.assertEqual(backend.sample_generative(catalog, None, ['fixture'], '', {}, suite), 0)
            self.assertEqual(observed, grades)
