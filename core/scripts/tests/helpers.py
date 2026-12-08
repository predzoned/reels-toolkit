"""Helpers for the tests in this folder."""
import os


def write_look(folder, settings, note='How it feels.', **files):
    """A look folder: look.md from a dict of settings, and any part files by name (end_card= becomes end-card.tsx)."""
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, 'look.md'), 'w', encoding='utf-8') as f:
        f.write('---\n' + ''.join(f'{k}: {v}\n' for k, v in settings.items()) + '---\n' + note + '\n')
    for name, text in files.items():
        with open(os.path.join(folder, name.replace('_', '-').replace('-ts', '.ts').replace('-tsx', '.tsx')), 'w', encoding='utf-8') as f:
            f.write(text)
    return folder
