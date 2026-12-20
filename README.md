# The TALO website

This is the website of the Teaching Assistant Labor Organization, **talounion.org**.
When a change is saved to the `main` branch, the website updates by itself within a few minutes.

> **This repository is public.** Anyone can read everything in it, including old versions and comments.
> Never put passwords, people's private information, or drafts you don't want seen in here.

## Change a page

1. Open the `pages` folder, then the folder for the page. The folder names match the web addresses:
   `pages/faq/index.html` is talounion.org/faq/. The home page is `pages/index.html`.
2. Open `index.html` and click the pencil (**Edit this file**).
3. Change the words. Leave the parts inside `< >` alone unless you know what they do.
4. Click **Commit changes…**, write a few words about what you changed, and click **Commit changes**.
5. Open the **Actions** tab at the top. A green check means your change is live. A red X means something is
   wrong: the website stays as it was, and clicking the red X shows the reason.

**To undo a change:** open the file, click **History**, and open the version before the mistake to copy the old words back.

## Where things are

| To change | Edit |
| --- | --- |
| The words on a page | `pages/` |
| The logo and menu at the top of every page | `shared/header.html` |
| The bottom of every page | `shared/footer.html` |
| The membership form | `forms/membership.html` |
| The fair share fee form | `forms/fairshare.html` |
| Colors and fonts | `pages/assets/site.css` |
| Old addresses that should still work | `old-addresses.txt` |

Pictures are in `pages/assets/img/`. To add a new one, open the folder, click **Add file → Upload files**, and link
to it like this: `/assets/img/name-of-picture.jpg`.

## Be careful with the forms

The forms send people's answers to the union's records. The names of the questions have to match what the
records expect, so **check with Local 6516 before changing, adding or removing a question**.
**Test entries are real entries**, even on the temporary address or your own computer: don't press Submit to try it out.

## See it on your own computer (optional)

```
python3 build_site.py --serve
```

Then open http://localhost:8000. Nothing needs to be installed except Python.

Questions: talabororg@gmail.com
