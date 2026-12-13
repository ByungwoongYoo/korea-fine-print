# Korea Fine Print

Plain-English guides and calculators for living and working in Korea, written from the official text of Korean law.

**Site:** https://byungwoongyoo.github.io/korea-fine-print/

- `content.py` holds every page. Each legal statement cites its article as `[[cite:LAW:ART]]`, which becomes a link to that article on law.go.kr.
- `build.py` renders the site into `docs/`, which GitHub Pages serves.
- Statute text is read from the [legalize-kr](https://github.com/legalize-kr/legalize-kr) mirror of law.go.kr. Each page shows the date it was last checked.

Spotted something that no longer matches the official text? Please open an issue.

General information, not legal advice.

```
python3 build.py
```
