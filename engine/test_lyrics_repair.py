import copy
import json
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import composition as c
import workflows


class FakeAPI:
    VERSION = 'test'

    def __init__(self, answer):
        self.answer = answer
        self.saved = []

    def query_model(self, provider, key, model, prompt, user, limit, json_output=False):
        self.request = {'provider': provider, 'model': model, 'prompt': prompt,
                        'user': json.loads(user), 'limit': limit, 'json_output': json_output}
        return {'answer': json.dumps(self.answer, ensure_ascii=False), 'usage': {'totalTokenCount': 12}}

    def save_composition(self, record):
        self.saved.append(copy.deepcopy(record))
        return 'saved.json'


def score_with_bad_lyrics():
    return {
        'title': 'Guten Tag', 'composer': '', 'time': [4, 4], 'key': [0, 'major'],
        'tempo': 90,
        'staves': [{
            'name': 'Gesang', 'clef': 'treble', 'program': 53,
            'bars': [{'voices': [[['q', ['C4']], ['q', ['D4']], ['h', ['E4']]]]}],
            'lyrics': [[1, 1, 1, 'Gu', True], [1, 2, 1, 'ten', False],
                       [1, 3, 1, 'Tagg', False]]
        }]
    }


class LyricsRepairTests(unittest.TestCase):
    def make_record(self):
        raw = json.dumps(score_with_bad_lyrics(), ensure_ascii=False)
        return {
            'id': 'original', 'mode': 'compose', 'task': 'Singstimme',
            'raw_response': raw, 'validation_error':
                'Die zugeordneten Silben ergeben nicht den vollständigen Originaltext von Strophe 1.',
            'lyrics': 'Guten Tag', 'prosody': {}, 'bars': 1, 'ensemble': [],
            'source': None, 'transition_bars': 0, 'setting_constraints': []
        }

    def test_repairs_only_lyrics_and_keeps_music_unchanged(self):
        answer = {'lyrics': [[1, 1, 1, 'Gu', True], [1, 2, 1, 'ten', False],
                             [1, 3, 1, 'Tag', False]]}
        api = FakeAPI(answer)
        record = self.make_record()
        original_score = json.loads(record['raw_response'])
        body = {'provider': 'Google', 'key': 'secret', 'model': 'test-model', 'limit': 8192}
        with patch.object(workflows.w, 'ensemble', return_value=[{'name': 'Gesang', 'clef': 'treble'}]), \
             patch.object(workflows.prosody, 'check_setting'):
            result = workflows.repair(api, record, body)
        self.assertIsNone(result['validation_error'])
        self.assertEqual(result['composition']['staves'][0]['lyrics'], answer['lyrics'])
        repaired_raw = json.loads(result['raw_response'])\n        self.assertEqual(repaired_raw['staves'][0]['bars'], original_score['staves'][0]['bars'])\n        self.assertEqual(repaired_raw['staves'][1:], original_score['staves'][1:])
        self.assertEqual(result['repair_of'], 'original')
        self.assertEqual(result['repair_location'], {'kind': 'lyrics'})
        self.assertEqual(record['validation_error'],
                         'Die zugeordneten Silben ergeben nicht den vollständigen Originaltext von Strophe 1.')
        self.assertTrue(api.request['json_output'])
        self.assertEqual(api.saved[-1]['raw_response'], result['raw_response'])
        self.assertNotIn('secret', json.dumps(result))

    def test_load_preserves_invalid_lyrics_draft_for_repair(self):
        api = FakeAPI({'lyrics': []})
        record = self.make_record()
        body = json.dumps(record, ensure_ascii=False)
        with patch.object(workflows.w, 'ensemble', return_value=[{'name': 'Gesang', 'clef': 'treble'}]), \
             patch.object(workflows.prosody, 'validate'), \
             patch.object(workflows.prosody, 'check_setting'):
            loaded = workflows.load(api, body)
        self.assertIsNone(loaded['composition'])
        self.assertEqual(loaded['validation_error'],
                         'Die zugeordneten Silben ergeben nicht den vollständigen Originaltext von Strophe 1.')
        self.assertEqual(json.loads(loaded['raw_response'])['staves'][0]['lyrics'],
                         score_with_bad_lyrics()['staves'][0]['lyrics'])

    def test_rejects_bad_repair_and_keeps_original(self):
        api = FakeAPI({'lyrics': [[1, 1, 1, 'Gu', True], [1, 2, 1, 'ten', False],
                                  [1, 3, 1, 'Tagg', False]]})
        record = self.make_record()
        body = {'provider': 'Google', 'key': 'secret', 'model': 'test-model', 'limit': 8192}
        with patch.object(workflows.w, 'ensemble', return_value=[{'name': 'Gesang', 'clef': 'treble'}]), \
             patch.object(workflows.prosody, 'check_setting'):
            with self.assertRaises(c.ScoreError):
                workflows.repair(api, record, body)
        self.assertEqual(record['id'], 'original')
        self.assertIsNone(record.get('composition'))


if __name__ == '__main__':
    unittest.main()
