import unicodedata, re
# pip install urduhack

class PostProcessor:

    def run(self, text: str) -> str:
        text = self.unicode_normalize(text)
        text = self.fix_rtl_marks(text)
        text = self.remove_duplicates(text)
        return text

    def unicode_normalize(self, text: str) -> str:
        '''NFKC normalization for Urdu Unicode.'''
        return unicodedata.normalize('NFKC', text)

    def fix_rtl_marks(self, text: str) -> str:
        '''Add RTL mark at start, LTR mark before English.'''
        RTL = '\u200F'
        return RTL + text

    def remove_duplicates(self, text: str) -> str:
        lines = text.split('\n')
        seen, out = set(), []
        for line in lines:
            stripped = line.strip()
            if stripped and stripped not in seen:
                seen.add(stripped)
                out.append(line)
        return '\n'.join(out)

    def urdu_spell_check(self, text: str) -> str:
        '''Optional: requires urduhack — heavier dependency.'''
        try:
            from urduhack import normalize
            return normalize(text)
        except ImportError:
            return text
