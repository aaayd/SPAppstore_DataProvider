#!/usr/bin/env python3
"""SPAppstore_DataProvider - are the files sound, and is the list of them up to date?

  python tools/check.py            checks every file in languages/ and writes languages/index.json anew
  python tools/check.py --check    changes nothing: ends with an error if a file is broken, or if the list is not the one
                                   that belongs to the files (what GitHub runs for each push and pull request)

Homebrew reads languages/index.json to know which languages there are, and then only the file of the one that is chosen.
The list names each file with its size and SHA-256, and Homebrew refuses a file that is not the one listed. So after every
change to a language: run this, and commit the list with it."""
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGUAGES = os.path.join(HERE, "languages")
INDEX = os.path.join(LANGUAGES, "index.json")
MARK = re.compile(r"[#%$]\d")
FORMS = {"pl": 3, "ru": 3}            # the rules for plurals that Homebrew knows by name (form() in its qml/Words.js)
ID = re.compile(r"[A-Za-z]{2,3}(-[A-Za-z]{2,8})?")
CODE = re.compile(r"[a-z]{2,3}-[A-Z]{2}")
LARGEST = 256 * 1024                  # Homebrew reads no larger file (core/store/language.c)
KEYS = ("id", "code", "title", "english", "offer", "bundled", "plural", "join", "words")


def faults(name, lang):
    """what Homebrew would refuse, or draw wrongly"""
    bad = []
    if not isinstance(lang, dict) or not isinstance(lang.get("words"), dict):
        return ["%s: it needs words" % name]
    for key in ("id", "code", "title", "english", "offer"):
        if not isinstance(lang.get(key), str) or not lang[key].strip():
            bad.append("it needs %s" % key)
    if bad:
        return ["%s: %s" % (name, b) for b in bad]
    bad += ["%r is not known here" % k for k in lang if k not in KEYS]
    if not ID.fullmatch(lang["id"]) or len(lang["id"]) > 11:
        bad.append('the id is letters, like "de" or "zh-Hans"')
    if not CODE.fullmatch(lang["code"]):
        bad.append('the code is a language and a country, like "de-DE"')
    if name != lang["code"] + ".json":
        bad.append("the file has to be called %s.json, after its code" % lang["code"])
    if len(lang["title"].encode()) > 39 or len(lang["english"].encode()) > 39:
        bad.append("title and english have room for 39 bytes")
    if lang.get("bundled") and lang["words"]:
        bad.append("a language that is in Homebrew itself has no words here")
    rule = lang.get("plural", "")
    forms = len(rule) + 1 if isinstance(rule, list) else FORMS.get(rule, 2)
    if isinstance(rule, list):
        for r in rule:
            try:
                re.compile(r)
            except (re.error, TypeError):
                bad.append("%r in plural is no regular expression" % (r,))
    elif rule and rule not in FORMS:
        bad.append('Homebrew has no rule "%s" for plurals' % rule)
    if not isinstance(lang.get("join", ""), str):
        bad.append("join is a text")
    for key, to in lang["words"].items():
        marks = sorted(MARK.findall(key))
        if len(marks) != len(set(marks)):
            bad.append("%r: a placeholder is there twice" % key)
        if isinstance(to, list):
            if len(to) != forms or "#1" not in marks:
                bad.append("%r: needs a number and %d forms" % (key, forms))
        for text in to if isinstance(to, list) else [to]:
            if not isinstance(text, str) or not text.strip():
                bad.append("%r: is empty" % key)
            elif sorted(set(MARK.findall(text))) != marks:
                bad.append("%r: has other placeholders than %r" % (text, key))
    return ["%s: %s" % (name, b) for b in bad]


def read():
    """(the list as it has to be, what is wrong)"""
    entries, bad, ids = [], [], {}
    for path in sorted(glob.glob(os.path.join(LANGUAGES, "*.json"))):
        name = os.path.basename(path)
        if name == "index.json":
            continue
        with open(path, "rb") as f:
            raw = f.read()
        if b"\r" in raw:
            bad.append("%s: its lines end as on Windows. Homebrew checks the very bytes, so they have to end with a line feed only" % name)
        try:
            lang = json.loads(raw.decode("utf-8"))
        except ValueError as e:
            bad.append("%s: cannot be read (%s)" % (name, e))
            continue
        wrong = faults(name, lang)
        if len(raw) > LARGEST:
            wrong.append("%s: is larger than %d kB" % (name, LARGEST // 1024))
        if not wrong and lang["id"].lower() in ids:
            wrong.append("%s: %s has the id %s already" % (name, ids[lang["id"].lower()], lang["id"]))
        bad += wrong
        if wrong:
            continue
        ids[lang["id"].lower()] = name
        entry = {"id": lang["id"], "code": lang["code"], "title": lang["title"], "english": lang["english"], "file": name,
                 "size": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "texts": len(lang["words"])}
        if lang.get("bundled"):
            entry["bundled"] = True
        entries.append(entry)
    entries.sort(key=lambda e: (not e.get("bundled"), e["english"]))
    return {"format": 1, "languages": entries}, bad


def text_of(index):
    return "{\n \"format\": %d,\n \"languages\": [\n%s\n ]\n}\n" % (index["format"], ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in index["languages"]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    index, bad = read()
    for b in bad:
        print("BROKEN  " + b)
    if bad:
        return 1
    text = text_of(index)
    try:
        with open(INDEX, encoding="utf-8", newline="") as f:
            same = f.read() == text
    except OSError:
        same = False
    if "--check" in sys.argv:
        if not same:
            print("languages/index.json is not the list of these files: run python tools/check.py, and commit it")
            return 1
    elif not same:
        with open(INDEX, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("%d languages, %d kB%s" % (len(index["languages"]), sum(e["size"] for e in index["languages"]) // 1024, "" if same else ": languages/index.json is written anew"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
