---
name: resume-tailor
description: Tailor a resume or CV to a particular job advert without claiming anything the person hasn't done, then check the result against the original for new numbers, changed dates and inflated wording. Use this whenever someone wants their resume or CV adapted, rewritten, strengthened or made ATS-friendly for a job, role or application, or pastes a job advert alongside their experience, even if they don't say "tailor".
---

# Tailor a resume to a job

The resume goes to an employer under the person's own name, and they have to stand behind every line at interview and in background checks. So the job is to choose, order and word what is already true so the reader finds the relevant parts first. It is not to make the person look like a different candidate.

## Before writing

You need their resume and the job advert. Ask for whichever is missing. Save the resume's full text, unchanged, as `original.txt`, whatever format it came in, so their own file is never edited. Save a pasted advert as `job.txt`.

## Writing it

- **Use their facts.** Everything in the tailored version comes from their resume or from something they told you in this conversation. If they tell you something new, add their words to `original.txt` so it can be checked.
- **Keep job titles, employers and dates exactly as they are.** A background check compares them.
- **Keep their level.** "Helped with" does not become "led". "The team cut load time" does not become "I cut load time". A course is not work experience. A related tool is not the tool asked for.
- **Use the advert's words only where they are true.** Screening software matches words, so say "PostgreSQL" rather than "SQL databases" if PostgreSQL is what they used. Don't add a term they can't back up, including in hedged forms like "exposure to" or "expanding into".
- **Order by relevance.** Summary first, then the experience and skills the advert cares about most. Cut what doesn't matter for this job.
- **Keep it plain:** one column, standard headings, no tables, text boxes, icons or photos, which screening software often misreads. One page unless they have long experience or ask for more.

Save the result as `resume-tailored.docx` if you can make one, otherwise `resume-tailored.md`.

## Check it

The script is in this skill's `scripts/` folder and needs only Python 3.8 or later. Run it from the folder that holds the user's files, giving the full path to the script (use `python3` or `py` if `python` isn't found). Give `--keep` once for every job title and employer, copied from the original. Check the file they will send: the `.docx` if you made one.

```
python scripts/check_resume.py original.txt resume-tailored.docx --job job.txt --keep "Software Developer" --keep "Brightcart"
```

Go through every line it lists. Either fix the resume, or confirm the original supports it in different words and leave it. Run it again after changes. It only sees new numbers, dates and words, so also reread each bullet beside the original yourself: a sentence built from old words can still claim more.

If you can't run scripts, do the same comparison by hand and say that you did.

## Hand over

Give them the file, then:
1. **Gaps.** Each requirement the advert asks for that the resume doesn't show, in plain words. If it is a stretch application, say so. They decide whether to apply.
2. **Questions.** A few specific ones about real experience that might close a gap ("Have you tuned a slow query?"), so they can add it.
3. **Anything you left on the check list**, and why.

Don't promise that it will pass a screening system, and don't give a match score: you can't know how an employer's software ranks it.
