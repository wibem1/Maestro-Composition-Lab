"""German song-text analysis before score generation."""
import json
import re
from composition import ScoreError

PROMPT = """Analysiere den Liedtext als gesprochenes Gedicht, bevor Musik geschrieben wird.
Bestimme Aussage, Sprecherhaltung, Stimmung und Entwicklung über alle Strophen. Lies jede
Zeile im Satzzusammenhang: Wortakzent und Satzakzent sind verschieden. Berücksichtige Reime,
Rhythmus, Enjambements, Atemstellen und Spannungsverlauf. Empfiehl, wo ein Auftakt, eine
Dehnung oder ein Melisma dem Sinn dient, und wie die Begleitung diesen Verlauf trägt.
Bei mehreren Strophen erläutere Akzentkonflikte auf einer gemeinsamen Melodie.
Antworte nur als JSON: {"deutung":"...","strophen":[[{"woerter":[
{"silben":["nas","sen"],"akzent":1}],"sprechbogen":"...","vertonung":"..."}]]}.
Eine Liste je Strophe, ein Objekt je Originalzeile, ein Wortobjekt je durch Leerraum getrenntem
Originalwort. Silben ergeben einschließlich Satzzeichen exakt das Originalwort. akzent ist
der Index der Hauptakzentsilbe ab 1, 0 für unbetonte Wörter. Im Sprechbogen die tatsächlich
hervorgehobenen Wörter benennen. Eine gedruckte Zeilengrenze erfordert keine Atempause."""


def source_lines(text):
    blocks = re.split(r'\n\s*\n', text.strip().replace('\r\n', '\n').replace('\r', '\n'))
    return [[line.strip() for line in block.splitlines() if line.strip()] for block in blocks]


def aligned(items, source, label):
    if not isinstance(items, list) or len(items) != len(source):
        raise ScoreError(f'Liedtextanalyse: {label} stimmen nicht mit dem Original überein.')
    return zip(items, source)


def description(value):
    return isinstance(value, str) and bool(value.strip())


def validate(plan, lines):
    if not isinstance(plan, dict) or not description(plan.get('deutung')):
        raise ScoreError('Liedtextanalyse: Die Deutung des Gesamttextes fehlt.')
    for stanza, original in aligned(plan.get('strophen'), lines, 'Strophen'):
        for line, text in aligned(stanza, original, 'Zeilen'):
            if not isinstance(line, dict) or not all(description(line.get(k)) for k in ('sprechbogen', 'vertonung')):
                raise ScoreError('Liedtextanalyse: Sprechbogen oder musikalische Deutung fehlt.')
            for word, spelling in aligned(line.get('woerter'), text.split(), 'Wörter'):
                syllables = word.get('silben') if isinstance(word, dict) else None
                if not isinstance(syllables, list) or not all(description(s) for s in syllables) or ''.join(syllables) != spelling:
                    raise ScoreError(f'Liedtextanalyse: Die Silben ergeben nicht „{spelling}“.')
                accent = word.get('akzent')
                if type(accent) != int or not 0 <= accent <= len(syllables):
                    raise ScoreError(f'Liedtextanalyse: Ungültiger Wortakzent bei „{spelling}“.')


def analyse(api, body, lyrics, task):
    lines = source_lines(lyrics)
    response = api.query_model(body['provider'], body['key'], body['model'], PROMPT,
                               json.dumps({'Auftrag': task, 'Zeilen': lines}, ensure_ascii=False),
                               body.get('limit', 32768), json_output=True)
    try:
        plan = json.loads(response['answer'])
    except (ValueError, TypeError) as error:
        raise ScoreError('Liedtextanalyse unvollständig. Die Vertonung wurde nicht gestartet.') from error
    validate(plan, lines)
    return plan, response.get('usage', {})


def check_setting(score, plan):
    rows = score['staves'][0].get('lyrics', [])
    for verse, stanza in enumerate(plan['strophen'], 1):
        expected = [(s, i < len(word['silben']) - 1) for line in stanza for word in line['woerter']
                    for i, s in enumerate(word['silben'])]
        actual = [(row[3], row[4]) for row in rows if row[2] == verse]
        if actual != expected:
            raise ScoreError(f'Strophe {verse}: Die vertonten Silben weichen von der Textanalyse ab.')
