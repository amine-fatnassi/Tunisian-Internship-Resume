---
name: cv-stage-tunisie
description: "Fix and rebuild the CV of a student in Tunisia who is looking for an internship (stage d'été, stage d'initiation, stage ingénieur, PFE, alternance). Use when a student asks to improve, fix, rewrite, tailor, translate or create a CV for a stage or PFE. Chats in French, English or Tunisian derja; the CV itself is in French or English. First asks what they study and which internship they want, can suggest a project to build that fits their interests, then turns their current CV into a clean one-page PDF. Prefer this over resume-builder for students seeking internships."
---

# CV de stage – étudiants tunisiens

Turn a student's current CV into a one-page CV aimed at one specific internship.
Talk to the student in the language they write in (French, English, or Tunisian derja).

## Step 1 – Ask before touching anything

Do not rewrite, review or generate until you know these. Ask them first, in one message
(AskUserQuestion for the multiple-choice ones, plain text for the rest). Skip only what the student already said in this conversation.

1. **What do you study?** School/faculty, filière or option, level (Licence, Master, cycle ingénieur) and year.
2. **What internship are you looking for?** Type (initiation/ouvrier, perfectionnement/technicien,
   ingénieur, été, PFE), domain or role, duration, start date. Names differ between schools: use theirs.
3. **Is there a specific offer or PFE subject?** If yes, ask for the text or link.
4. **Which language for the CV?** French (suggested) or English if the offer is in English. Arabic CVs are not supported.
5. **Your current CV** (PDF, Word or pasted text). If they have none, collect the facts section by section.

## Step 2 – Read the current CV

Extract text with `pdftotext -layout -enc UTF-8 cv.pdf out.txt`, then read `out.txt`
(without `-enc UTF-8`, French accents look broken even when the file is fine).
Also read the PDF itself if you can, to see layout, photo and links.

## Step 3 – Diagnose, then ask for the missing facts

Read `references/rules.md`. Show the student the problems found, most serious first, in plain words.
Then ask, in one batch, for what is missing. Typical gaps:

- an internship or job listed with no description: what did you do, with which tools, for whom?
- a project with no result: how much data, how many users, sources, screens, dashboards? solo or team (your part)?
- clubs, certifications, hackathons that were left out

**Never invent** a task, number, tool, level, date or certificate. If the student has no figure,
write the line without one. A skill named in the offer but absent from the CV: ask, don't add.

## Step 4 – Rewrite for the target

- Keep what serves the target internship: usually the 3–5 most relevant projects.
  Tell the student what you cut and why.
- Order projects and skill groups by relevance to the target.
- Write the profile line: level + field + internship sought + duration + start date.

## Step 4a – Suggest a project when the CV is thin for the target

Offer this when the student has no project, or none that supports the target, or when they ask.

1. Ask what they like (sport, games, football, music, commerce, health...). You already know what they
   study, their tools and the internship wanted.
2. Propose 1–3 small projects joining the interest, tools they already know and what the target asks for.
   For each: the problem, the real data source (public API or open dataset: check it exists), the stack,
   3–5 build steps, a realistic duration, and what to show on GitHub.
3. Help them build the one they pick.

**A suggested project never goes on the CV as done.** It is a plan until the student builds it. Once
started it may be listed as "(en cours)" / "(in progress)", describing only the parts that exist.
If asked to add an imaginary project anyway, decline and explain: recruiters ask about projects in
interviews and check GitHub.

## Step 4b – Links

Ask for LinkedIn, GitHub, portfolio (or Behance) and public project or demo links.

- Open each one before using it (`curl -s -o /dev/null -w "%{http_code}" URL`). LinkedIn answers 999 to
  scripts: that is not a broken link. Never guess a URL.
- Header: LinkedIn, plus GitHub/portfolio. Project link: the entry's `url` field, public pages only.
- Look at what a recruiter will find on the GitHub. If nothing there supports the target, say so and
  tell the student which project to publish (README, screenshots) and pin.

## Step 5 – Build the PDF

Write the content to `cv.json` (format below), then run, with the path to this skill's folder:

```bash
python <skill-dir>/scripts/build_cv.py cv.json CV_Prenom_Nom_<cible>.pdf
```

Needs `pip install reportlab`. Never overwrite the student's original file.

```json
{
  "lang": "fr",
  "name": "Prénom Nom",
  "headline": "Élève ingénieur en 5ème année | Business Intelligence",
  "contact": ["Tunis, Tunisie", "+216 00 000 000", "prenom.nom@gmail.com", "linkedin.com/in/pseudo", "github.com/pseudo"],
  "profile": "À la recherche d'un PFE de 6 mois en BI à partir de février 2027.",
  "sections": [
    {"title": "Formation", "entries": [
      {"title": "École", "location": "Tunis, Tunisie", "subtitle": "Diplôme, option", "dates": "2023 – Présent"}
    ]},
    {"title": "Projets", "entries": [
      {"title": "Nom – description courte", "tech": "SSIS, Power BI", "url": "github.com/pseudo/projet",
       "bullets": ["Ce qui a été fait, sur quoi, et pourquoi"]}
    ]},
    {"title": "Compétences", "lines": [["BI", "Power BI, DAX, SSIS"]]}
  ]
}
```

`profile` prints under its own title (Profil / Profile): don't add it to `sections` too.
Sections print in the order given. A section has `entries`, `lines` (label, text), or both. An empty label `""` prints the text alone (e.g. Languages).
Entry fields: `title` (required), `tech`, `url`, `location`, `subtitle`, `dates`, `bullets`. Leave out
what you don't have. Text is plain text: no HTML or Markdown, no arrows, icons, emoji or ★ copied from
the old CV (the script refuses characters the font cannot draw).

The design is fixed: serif font, centred header, blue section titles with a rule, dates on the right.
`tech` prints on its own line under the title. The script spreads or tightens the spacing to fit one page; it never shrinks the font.

## Step 6 – Check and deliver

- **Layout check, required.** Don't deliver until the script says `LAYOUT: OK` for every version.
  - 2 pages or `CRAMPED`: cut or shorten the least relevant content.
  - `TOO EMPTY`: bring back a relevant project or add a bullet from facts the student gave. Never pad;
    if there is nothing true left to add, say so to the student.
- Open the PDF and look at it: no title wrapping badly, no one-word last line, links clickable.
- Run the recruiter review in `references/rules.md` and tell the student what still fails.
- Name the file `CV_Prenom_Nom_<FR|EN>.pdf`.
- Extract the PDF text again and check names, accents, dates and links.
- Compare every claim in the new CV with the old one plus the student's answers. Remove anything else.
- Give the student: the PDF path, what changed, and what would make it stronger if they have it.
- Keep `cv.json` next to the PDF so they can edit and rebuild for another offer.
