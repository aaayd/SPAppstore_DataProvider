# SPAppstore_DataProvider

Data that [Homebrew](https://github.com/aaayd/SPAppstore) (SPAppstore) downloads when it is needed, so that it does not have
to be in the app itself. For now that is one thing: the languages of its screen.

| Folder | What | Read by Homebrew |
|---|---|---|
| `languages/` | One file for each language, and `index.json`, the list of them | when the list of languages is opened, and when one is chosen |

`provider.json` names what there is. Something new gets a folder of its own with an `index.json`, and a line there.

## Languages

Homebrew comes with English. In *Settings > Language* it shows the languages of this repository; the one that is chosen is
downloaded once, kept on the unit, and used from then on without a connection. When a file here changes, the unit takes the
new one the next time the list is opened.

Each language is one file, named after its code:

```json
{
 "id": "pl",
 "code": "pl-PL",
 "title": "Polski",
 "english": "Polish",
 "offer": "Wykryliśmy Twój język, ale pakiet językowy nie jest zainstalowany. Czy chcesz go zainstalować?",
 "plural": "pl",
 "words": {
  "Installed": "Zainstalowane",
  "Update %1?": "Zaktualizować %1?",
  "#1 apps": ["#1 aplikacja", "#1 aplikacje", "#1 aplikacji"]
 }
}
```

* `id`: what Homebrew calls the language, and what a unit keeps as the choice. Never change one that is published.
* `code`: language and country, like `en-GB`. The file has this name.
* `title`: what the language calls itself. `english`: its name in English.
* `offer`: the question Homebrew asks when the unit speaks this language and its file is not on the unit yet. It is the
  one text that is in Homebrew itself for every language, as nothing else of the language is there at that moment: in English
  it is the `offer` of `en-GB.json`. A build of Homebrew takes it from here, so a change shows with the next version.
* `words`: the English text, exactly as it is in Homebrew, and its translation. A text that is missing is shown in English.
* `plural` and `join`, and what `#1`, `%1` and `$1` stand for: see
  [Translating Homebrew](https://github.com/aaayd/SPAppstore/blob/main/docs/translating.md).

`en-GB.json` is there so that every language has a file. It has no words: English is the text of the program.

### Changing or adding one

1. Change the file, or add `languages/<code>.json`.
2. `python tools/check.py`: it checks every file and writes `languages/index.json`, which lists each with its size and
   SHA-256. Homebrew refuses a file that is not the one listed, so commit the list together with the change.
3. Open a pull request. GitHub runs the same check.

Which texts a language still lacks is told by `python tools/translations.py` in the SPAppstore repository, with this one
checked out next to it.

Most translations are AI-generated drafts that no native speaker has reviewed yet. Corrections are welcome, especially for
short button labels and warnings.

### Another provider

A build of Homebrew reads the address in its `data-provider.txt`: a GitHub repository as `user/repo` (or `user/repo@branch`),
or a web address of a folder. So a fork can have its own.
