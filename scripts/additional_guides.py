"""Line notes for the first Python page and the ten optional lab extensions.

Each probe is executed against the names defined by the example next to it.
No static "expected output" is displayed unless the live calculation agrees.
"""
from contextlib import redirect_stdout
import html
import io
import json
import re

from python_walkthrough import (ROOT, articles, esc, explain_lines, inline,
                                inspect_cell, nbcode, paint, printed)


def notes_for(name):
    path = ROOT / 'content' / 'python' / (name + '.json')
    return json.loads(path.read_text(encoding='utf-8'))


def read_example(spec, snippet, env):
    notes = articles(spec['lines'], snippet)
    with redirect_stdout(io.StringIO()):
        exec(compile(snippet, '<' + spec['title'] + '>', 'exec'), env)
    output = inspect_cell(spec['probe'], env)
    assert output == spec['expected'], (spec['title'], output, spec['expected'])
    return notes, output


def help_with_errors():
    return (
        '<details class="py-help" id="python-errors"><summary>If the cell stops or prints nothing</summary>'
        '<p>Read the last line of the message, then the code line it names. Rerun the smallest relevant example '
        'in a new cell. Keep an unchanged copy so you can start again.</p>'
        '<dl>'
        '<dt>No output</dt><dd>Giving a result a name usually prints nothing. After running the first example, '
        'try <code>print(row)</code>. A successful <code>assert</code> is also quiet.</dd>'
        '<dt><code>NameError</code></dt><dd>Python cannot find a name. Run the setup and earlier cells in order, '
        'especially after restarting. Check spelling and capitals. <code>X</code> and <code>x</code> are separate names.</dd>'
        '<dt><code>KeyError</code></dt><dd>Check which labels exist. After creating the table, use '
        '<code>print(clean.columns.tolist())</code>. For the first dictionary try <code>print(row.keys())</code>. '
        'Keep the quotes around a column name.</dd>'
        '<dt><code>SyntaxError</code> or <code>IndentationError</code></dt>'
        '<dd>Copy the entire example into a code cell, including the spaces under an <code>if</code> or a loop. '
        'Check closing brackets and use straight quotation marks. A long line can wrap on screen without being two instructions.</dd>'
        '<dt><code>ValueError</code></dt><dd>Read the words after the error name. If a truth value is ambiguous, '
        'write one condition per row, such as <code>(rates &gt; 10) &amp; (rates &lt; 15)</code>, with parentheses around each test. '
        'If sizes disagree, print the shapes of both arrays. In <code>X @ beta</code> with a coefficient vector, '
        'the number of columns in <code>X</code> must match the number of entries in <code>beta</code>.</dd>'
        '<dt><code>IndexError</code></dt><dd>Check the length and the starting position. A row of three numbers '
        'has positions 0, 1 and 2. For an array, <code>rates[3]</code> would ask for a fourth number.</dd>'
        '<dt><code>AssertionError</code></dt><dd>Python ran the calculation and found an unexpected result. '
        'In Lesson 1, after creating clean and expected, try <code>print(len(clean), len(expected))</code>. '
        'Check the filter or data that produced the two numbers.</dd>'
        '<dt><code>ModuleNotFoundError</code></dt><dd>The running Python environment lacks a package. '
        'Use the course environment in <a href="resources.html#notebooks">Notebook help</a>, '
        'restart the notebook kernel and run the setup again.</dd>'
        '</dl></details>'
    )


def explain_primer(page):
    """Keep the original exercises and the order of their optional answers."""
    import retail_case
    specs = notes_for('first_steps')
    env = dict(retail_case.__dict__)
    def read_csv(name, **kwargs):
        # Only the final, optional file-reading exercise needs the downloaded CSV.
        assert name == 'stores.csv'
        return (ROOT / 'dist' / 'assets' / name).open(**kwargs)
    env['open'] = read_csv
    parts = re.split('(<pre><code>.*?</code></pre>)', page, flags=re.S)
    assert len(parts) == 2 * len(specs) + 1
    for number, spec in enumerate(specs, 1):
        k = 2 * number - 1
        source = html.unescape(parts[k][11:-13])
        notes, output = read_example(spec, source, env)
        first = ('<p>Read from the top. Run one complete example at a time. The optional explanations '
                 'use the line numbers beside the code. For a shorter session, stop after finding the chain '
                 'rate. When you return, rerun the setup and the earlier examples.</p>' + help_with_errors()) if number == 1 else ''
        expanded = ''.join(f'<div class="py-explain"><dt><span>{label}</span> {esc(name)}</dt>'
                           f'<dd>{inline(body)}</dd></div>' for label, name, body, *_ in notes)
        parts[k] = (f'<div class="py-guide py-primer" id="example-{number}">{first}{paint(source)}'
                    f'<details class="py-help"><summary>Read the code · {esc(spec["title"])}</summary>'
                    f'<dl>{expanded}</dl>'
                    '<div class="py-probe"><p><strong>Try after this example.</strong> Predict the result before running this line.</p>'
                    + paint(spec['probe'], False) +
                    f'<details><summary>Check the output</summary>{printed(output)}'
                    f'<p>{inline(spec["why"])}</p></details></div></details></div>')
    return ''.join(parts)


class ExtensionGuide:
    """One tested source for the web and the reading cells in the lab."""
    def __init__(self, number, snippet, namespace):
        self.spec = notes_for('extensions')[number-1]
        self.snippet = snippet.strip()
        self.number = number
        self.steps, self.output = read_example(self.spec, self.snippet, dict(namespace))

    def chunks(self):
        if self.number != 9:
            yield '', self.snippet, self.steps
            return
        boundary = '# Inspect balance before running the remaining lines.'
        before, after = self.snippet.split(boundary)
        before, after = before.rstrip(), after.lstrip()
        offset = len(self.snippet.splitlines()) - len(after.splitlines())
        first = [s for s in self.steps if s[4] <= len(before.splitlines())]
        second = []
        for _, heading, body, start, stop in self.steps[len(first):]:
            start, stop = start - offset, stop - offset
            assert 1 <= start <= stop <= len(after.splitlines())
            label = f'Line {start}' if start == stop else f'Lines {start}–{stop}'
            second.append((label, heading, body, start, stop))
        yield 'First cell · Match on profiles and check balance', before, first
        yield 'Second cell · Inspect outcomes and correct one store', after, second

    def render(self, notebook=False):
        spec = self.spec
        out = [f'<p><strong>{esc(spec["title"])}</strong></p>', f'<p>{inline(spec["goal"])}</p>']
        for name, block, lines in self.chunks():
            if name:
                out.append(f'<p><strong>{esc(name)}</strong></p>')
            if not notebook:
                out.append('<details class="py-whole"><summary>See the complete cell</summary>'
                           + paint(block) + '</details>')
            explanation = explain_lines(lines, block, notebook)
            out.append(explanation if notebook else '<dl>' + explanation + '</dl>')
        check = (f'<p><strong>After running the extension.</strong> {inline(spec["question"])}</p>'
                 + (nbcode(spec['probe']) if notebook else paint(spec['probe'], False))
                 + '<details><summary>Check this result</summary>'
                 + (nbcode(self.output, True) if notebook else printed(self.output))
                 + f'<p>{inline(spec["why"])}</p></details>')
        if notebook:
            return ('<details><summary>Read the extension line by line</summary>'
                    + ''.join(out) + check + '</details>')
        instruction = ('Use two new cells after the worked example. Run the first cell and judge balance before opening '
                       'the second. Line numbers restart with each cell.' if self.number == 9 else
                       'Run the complete cell at the end of the worked notebook. The shorter fragments below explain what each part does.')
        return ('<div class="py-guide py-extension"><details class="py-help" id="extension-python">'
                '<summary>Read the optional Python line by line</summary>'
                f'<p>{instruction}</p>' + ''.join(out) + '<div class="py-probe">' + check +
                '</div></details></div>')

