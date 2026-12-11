# -*- coding: utf-8 -*-
"""Generiert die lokalisierten Website-Seiten aus dem Template.

Aufruf:  python i18n/gen_pages.py   (aus dem Repo-Root)
Ausgabe: index.html (DE) + <lang>.html fuer alle Sprachen in LANGS.

Texte kommen aus i18n/langs/<code>.py -> T = {key: text}.
Platzhalter im Template: {{key}}. HTML ist in den Texten erlaubt.
"""
import os, re, sys, json, importlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# code -> (Dateiname, nativer Name fuer den Sprachwaehler)
LANGS = {
    "de": ("index.html", "Deutsch"),
    "en": ("en.html",    "English"),
    "fr": ("fr.html",    "Français"),
    "nl": ("nl.html",    "Nederlands"),
    "pl": ("pl.html",    "Polski"),
    "es": ("es.html",    "Español"),
    "it": ("it.html",    "Italiano"),
    "ru": ("ru.html",    "Русский"),
    "uk": ("uk.html",    "Українська"),
    "ro": ("ro.html",    "Română"),
    "bg": ("bg.html",    "Български"),
    "hu": ("hu.html",    "Magyar"),
    "cs": ("cs.html",    "Čeština"),
    "lt": ("lt.html",    "Lietuvių"),
    "lv": ("lv.html",    "Latviešu"),
    "et": ("et.html",    "Eesti"),
}

TEMPLATE = open(os.path.join(ROOT, "i18n", "template.html"), encoding="utf-8").read()

def lang_select(cur):
    """Sprachwaehler als <select>: alle Sprachen, aktuelle vorgewaehlt."""
    opts = "".join(
        '<option value="%s" data-lang="%s"%s>%s</option>' % (fn, c, ' selected' if c == cur else '', name)
        for c, (fn, name) in LANGS.items())
    return ('<select class="lang-select" '
            'onchange="localStorage.setItem(' + chr(39) + 'td-lang' + chr(39) + ',this.options[this.selectedIndex].dataset.lang);'
            'location.href=this.value" aria-label="Language">%s</select>' % opts)


def head_script(code):
    """DE leitet ggf. weiter; alle anderen Sprachen merken nur die Wahl."""
    if code == "de":
        mapping = json.dumps({c: f for c, (f, _) in LANGS.items() if c != "de"})
        return """<script>
    // Sprachlogik: explizite Wahl > Browser-Sprache > DE
    (function () {
      var map = %s;
      var pick = localStorage.getItem('td-lang');
      if (pick && pick !== 'de' && map[pick]) { location.replace(map[pick]); return; }
      localStorage.setItem('td-lang', 'de');
      if (!pick) {
        var bl = (navigator.language || '').toLowerCase().slice(0, 2);
        if (map[bl]) location.replace(map[bl]);
        else if (bl !== 'de') location.replace('en.html');
      }
    })();
  </script>""" % mapping
    return """<script>
    // Wer diese Seite aufruft, will diese Sprache: merken, nie weiterleiten
    localStorage.setItem('td-lang', '%s');
  </script>""" % code

def build(code):
    mod = importlib.import_module("langs.%s" % code)
    t = mod.T
    html = TEMPLATE
    # fehlende Keys frueh melden
    keys = set(re.findall(r"\{\{(\w+)\}\}", html))
    missing = keys - set(t) - {"lang_code", "lang_select", "head_script"}
    if missing:
        raise SystemExit("FEHLER %s: fehlende Keys: %s" % (code, sorted(missing)))
    html = html.replace("{{lang_code}}", code)
    html = html.replace("{{lang_select}}", lang_select(code))
    html = html.replace("{{head_script}}", head_script(code))
    for k, v in t.items():
        html = html.replace("{{%s}}" % k, v)
    out = os.path.join(ROOT, LANGS[code][0])
    open(out, "w", encoding="utf-8").write(html)
    print("%s -> %s (%d keys)" % (code, LANGS[code][0], len(t)))

if __name__ == "__main__":
    for c in (sys.argv[1:] or list(LANGS)):
        build(c)
    print("fertig")
