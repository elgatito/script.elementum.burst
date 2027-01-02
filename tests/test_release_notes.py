# -*- coding: utf-8 -*-

import os
import subprocess
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'release_notes.sh')


def notes(version):
    """Lines of the release description, None if changelog.txt has no such version."""
    result = subprocess.run([SCRIPT, version], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return result.stdout.decode('utf-8').splitlines() if result.returncode == 0 else None


class ReleaseNotesTest(unittest.TestCase):
    def test_only_the_section_of_the_version_with_joined_lines(self):
        expected = [
            '- BitSearch: fixed torrent links, the site redesign moved the magnet link, so results opened the comments page and failed to play (#507). Thanks to @MichaelAndoid.',
            '- Zamunda and Zelka are disabled: their domains were seized (#508). Thanks to @Neo2SHYAlien.',
        ]
        self.assertEqual(notes('0.0.104'), expected)
        self.assertEqual(notes('v0.0.104'), expected)

    def test_missing_version(self):
        self.assertIsNone(notes('0.0.1040'))


if __name__ == '__main__':
    unittest.main()
