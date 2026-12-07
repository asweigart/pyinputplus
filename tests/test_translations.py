from __future__ import absolute_import, division, print_function

import os
import subprocess
import sys
import textwrap
import unittest


class TranslationTests(unittest.TestCase):
    def check_prompts(self, replace_builtin=False):
        source_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src')
        code = "import sys; sys.path.insert(0, %r)\n" % source_dir
        code += textwrap.dedent('''\
            import gettext
            import io
            gettext.find = lambda *args, **kwargs: None
            import pyinputplus as pyip
        ''')
        if replace_builtin:
            code += textwrap.dedent('''\
                try:
                    import builtins
                except ImportError:
                    import __builtin__ as builtins
                builtins._ = lambda message: 'unrelated translation'
            ''')
        code += textwrap.dedent('''\
            sys.stdin = io.StringIO(u'cat\\n2\\ny\\ntrue\\n')
            sys.stdout = io.StringIO()
            assert pyip.inputChoice(['dog', 'cat']) == 'cat'
            assert pyip.inputMenu(['dog', 'cat'], numbered=True) == 'cat'
            assert pyip.inputYesNo() == 'yes'
            assert pyip.inputBool() is True
            output = sys.stdout.getvalue()
            assert 'Please select one of: dog, cat\\n' in output
            assert 'Please select one of the following:\\n1. dog\\n2. cat\\n' in output
        ''')
        process = subprocess.Popen(
            [sys.executable, '-c', code], stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        stdout, stderr = process.communicate()
        self.assertEqual(process.returncode, 0, stderr.decode('utf-8', 'replace'))

    def test_prompts_without_translation_catalog(self):
        self.check_prompts()

    def test_prompts_do_not_depend_on_builtin_underscore(self):
        self.check_prompts(replace_builtin=True)


if __name__ == '__main__':
    unittest.main()
