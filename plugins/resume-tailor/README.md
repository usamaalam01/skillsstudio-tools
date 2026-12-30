# Resume Tailor (free)

Adapt your resume to a job advert without claiming anything you haven't done.

## What you get
- A tailored resume, normally one page, built only from your own experience
- A check that lists new numbers, changed dates or job titles, stronger wording and words borrowed from the advert
- A plain list of what the job asks for that your resume doesn't show, and questions that might close the gap

The check finds new words and numbers. It cannot tell whether a sentence is true, so read the result before you send it.

## Install
**Claude Code**
```
/plugin marketplace add usamaalam01/skillsstudio-tools
/plugin install resume-tailor@skillsstudio-tools
```
**Claude app:** download [resume-tailor-1.0.0.skill](https://github.com/usamaalam01/skillsstudio-tools/raw/main/resume-tailor-1.0.0.skill) and upload it in your skill settings. Skills need code execution to be enabled.

## Use it
Attach your resume, paste the job advert and ask: "Tailor my resume for this job."

## Good to know
The check is a Python script (3.8 or later) that runs where Claude runs and sends nothing anywhere. It reads .txt, .md and .docx. No tool can promise that a resume passes an employer's screening software, and this one doesn't.
