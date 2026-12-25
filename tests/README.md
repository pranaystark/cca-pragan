# Checks for the study site

Run these before every update. They need Node and `jsdom` (`npm install jsdom` in this folder; don't commit `node_modules`).

```bash
for t in quiz pages upgrade; do node tests/$t.js; done
```

- `quiz.js`: every question set and timed exam, with taps, checking, skipping, flags, hints, scorecards, reloads in the middle, the keyboard, two open tabs and a browser that can't save.
- `pages.js`: every page, lesson, document, flashcard and question, for raw marks, broken tables and dead buttons.
- `upgrade.js`: progress saved by earlier versions opens unchanged.
- `audit.js`: prints question data that looks wrong, to read by hand.
- `layout.html`: a real-browser check of every view at four screen sizes. Copy it into `docs/` as `phone-check.html`, open it on the live site, then take it out again. Add `?broken` to see it fail on purpose. Don't leave it on the site, because it changes saved progress while it runs and only puts it back at the end.

After changing the site, raise the number in `docs/sw.js`, so open copies update themselves.
