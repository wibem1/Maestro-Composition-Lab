import copy
import json
import unittest
from unittest.mock import patch

import composition
import maestro_analyse as api
import workflows
import workspace
from test_workspace import MODEL, execute, fragment


class GermanSongTests(unittest.TestCase):
    def setUp(self):
        self.text = 'Grüße\nWelt!\n\nSüße Nacht.'
        self.score = fragment(2, 2)
        vocal = self.score['staves'][0]
        vocal['bars'][0]['voices'] = [[['q', ['C4']], ['q', ['D4']]]]
        vocal['lyrics'] = [
            [1, 1, 1, 'Grü', True], [1, 2, 1, 'ße', False],
            [2, 1, 1, 'Welt!', False], [1, 1, 2, 'Sü', True],
            [1, 2, 2, 'ße', False], [2, 1, 2, 'Nacht.', False],
        ]

    def plan(self):
        def line(*words):
            return {'woerter': [{'silben': w, 'akzent': 1} for w in words],
                    'sprechbogen': 'Zielwort hervorheben.', 'vertonung': 'Am Satzende atmen.'}
        return {'deutung': 'Ein Gruß.', 'strophen': [[line(['Grü', 'ße']), line(['Welt!'])],
                                                     [line(['Sü', 'ße'], ['Nacht.'])]]}

    def generate(self, score, plan=None):
        body = dict(mode='compose', lyrics=self.text, task='', ensemble=[
            dict(name='Klavier', clef='bass', program=0)
        ], bars=2, provider='Test', key='test', model='test')
        with patch.object(api, 'query_model', side_effect=[{'answer': json.dumps(self.plan() if plan is None else plan)}, {'answer': json.dumps(score)}]) as query, \
             patch.object(api, 'save_composition', return_value='saved'):
            record = workflows.run(api, body, None)
        self.assertEqual(query.call_count, 2)
        self.assertEqual(json.loads(query.call_args_list[0].args[4])['Zeilen'][0], ['Grüße', 'Welt!'])
        context = json.loads(query.call_args.args[4])
        self.assertEqual(context['Liedtextanalyse'], record['prosody'])
        self.assertEqual(context['Liedtext_Strophen'], ['Grüße Welt!', 'Süße Nacht.'])
        return record

    def test_invalid_analysis_stops_before_composing(self):
        plan = self.plan()
        plan['strophen'][0][0]['woerter'][0]['akzent'] = 3
        with self.assertRaisesRegex(ValueError, 'Wortakzent'):
            self.generate(self.score, plan)

    def test_wrong_syllable_boundary_rejected_even_with_correct_spelling(self):
        rows = self.score['staves'][0]['lyrics']
        rows[0][3], rows[1][3] = 'Gr', 'üße'
        self.assertIn('Textanalyse', self.generate(self.score)['validation_error'])

    def test_composition_import_and_lua_readback(self):
        record = self.generate(self.score)
        self.assertIsNone(record['validation_error'])
        restored = workflows.load(api, json.dumps(record), save=False)
        score = restored['composition']
        self.assertEqual([s['name'] for s in score['staves']], ['Gesang', 'Klavier'])
        blank = 'for _,s in ipairs(music.staves) do for _,m in ipairs(s.measures) do m.entries={} end end\n'
        result = execute(MODEL + blank + workspace.score_lua(score, 'compose') + '\nreturn json(score:raw())')
        first, accompaniment = result['staves']
        notes = [note for bar in first['measures'] for note in bar['entries']]
        self.assertEqual([note['lyrics'] for note in notes], [
            [dict(verse=1, text='Grü', hyphen=True), dict(verse=2, text='Sü', hyphen=True)],
            [dict(verse=1, text='ße', hyphen=False), dict(verse=2, text='ße', hyphen=False)],
            [dict(verse=1, text='Welt!', hyphen=False), dict(verse=2, text='Nacht.', hyphen=False)],
        ])
        for bar in accompaniment['measures']:
            self.assertTrue(all('lyrics' not in e for e in bar['entries']))

    def test_modified_or_missing_text_blocks_application_and_recovery(self):
        for rows in ([], self.score['staves'][0]['lyrics'][1:]):
            score = copy.deepcopy(self.score)
            score['staves'][0]['lyrics'] = rows
            record = self.generate(score)
            self.assertIsNone(record['composition'])
            self.assertIn('Originaltext', record['validation_error'])
            loaded = workflows.load(api, json.dumps(record), save=False)
            self.assertIsNone(loaded['composition'])
            self.assertIn('Originaltext', loaded['validation_error'])
            with self.assertRaisesRegex(ValueError, 'Originaltext'):
                workflows.apply(api, loaded, 'target', '')

    def test_vocal_melody_cannot_continue_after_last_lyric_bar(self):
        score = copy.deepcopy(self.score)
        vocal = score['staves'][0]
        vocal['bars'].append({'voices': [[['w', ['G4']]]]})
        with self.assertRaisesRegex(ValueError, 'nach dem Liedtext'):
            composition.check_song_text(score, self.text)

    def test_vocal_tie_may_sustain_after_last_lyric_bar(self):
        score = copy.deepcopy(self.score)
        vocal = score['staves'][0]
        last_sung_note = vocal['bars'][1]['voices'][0][0]
        last_sung_note[1] = ['G4']
        last_sung_note.extend([[], True])
        vocal['bars'].append({'voices': [[['w', ['G4'], [], False]]]})
        composition.check_song_text(score, self.text)

    def test_duplicate_rest_tie_and_invalid_word_ending(self):
        for case in ('duplicate', 'rest', 'tie', 'ending'):
            score = copy.deepcopy(self.score)
            vocal = score['staves'][0]
            if case == 'duplicate':
                vocal['lyrics'].append(vocal['lyrics'][0])
            elif case == 'rest':
                vocal['bars'][1]['voices'] = [[['h', None]]]
            elif case == 'tie':
                vocal['bars'][0]['voices'][0][1] = ['q', ['F4'], [], True]
            else:
                vocal['lyrics'][-1][-1] = True
            with self.subTest(case=case), self.assertRaises(ValueError):
                composition.validate(score)
