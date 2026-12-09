"""Regression check for Lua table fields written into currency definitions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Source/AuthorTools/Studio'))

from currency_data import load_lua
from story_data import lua


def main():
    story = {'phone_chat': {'messages': [{'speaker': 'client', 'text': 'Hello'},
                                         {'choices': [{'text': 'Goodbye', 'messages': [{'end': True}]}]}]}}
    source = 'return ' + lua(story)
    assert '{["end"]=true}' in source
    assert '{end=true}' not in source
    assert load_lua(source) == story

    fields = {'end': True, 'repeat': False, 'a space': 1, 'normal_key': 2}
    assert lua(fields) == '{["end"]=true,["repeat"]=false,["a space"]=1,normal_key=2}'
    assert load_lua('return ' + lua(fields)) == fields
    print('Lua story table fields passed.')


if __name__ == '__main__':
    main()
