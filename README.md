# Tunisian Internship Resume (`cv-stage-tunisie`)

A Claude Code skill that fixes and rebuilds the CV of a student in Tunisia looking for an internship or PFE.

It first asks what you study and which internship you want, reads your current CV, asks for the missing
facts (it never invents any), then builds a one-page, single-column PDF in French or English.

## Install

```bash
git clone https://github.com/amine-fatnassi/Tunisian-Internship-Resume.git ~/.claude/skills/cv-stage-tunisie
pip install reportlab
```

Reading your current PDF also uses `pdftotext` (included with Git for Windows; `poppler-utils` on Linux).

Then in Claude Code, type `/cv-stage-tunisie`.

## Credits

Inspired by [dabydat/resume-builder-skill](https://github.com/dabydat/resume-builder-skill) (MIT).
