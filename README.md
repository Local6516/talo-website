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
4. Click **Commit changes…**, write a few words about what you changed, choose
   **Create a new branch for this commit and start a pull request**, and click **Propose changes**.
5. Click **Create pull request**. Wait a moment for the green check that says the site still builds,
   then click **Merge pull request** and **Confirm merge**.
6. Open the **Actions** tab at the top. A green check next to "Publish the website" means your change is
   live, usually within a few minutes. A red X means something is wrong: the website stays as it was, and
   clicking the red X shows the reason.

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

## The forms are locked

The membership and fair share forms send people's answers to the union's records, so only Local 6516 can
approve changes to them. That covers `forms/`, the Join TALO and fair share pages, and the files that build
and publish the site (the full list is in `.github/CODEOWNERS`). If your pull request touches one of those,
the **Merge** button stays locked and Local 6516 is asked to review it. Every other page can be changed and
merged by any collaborator.

The header and footer appear on the form pages too, so they can hold text, links and pictures, but not
scripts or frames: the site refuses to publish if they do.

**Test entries are real entries**, even on your own computer: don't press Submit to try a form out.

## See it on your own computer (optional)

```
python3 build_site.py --serve
```

Then open http://localhost:8000. Nothing needs to be installed except Python.

Questions: talabororg@gmail.com
