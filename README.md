# Aakash Sharma — Portfolio

Version 6 design, converted into a static, CMS-compatible website. No Node.js, database, API keys, paid hosting or third-party runtime dependencies are required. Python 3.10+ generates complete HTML pages, and GitHub Actions publishes only `dist/`.

## Before publishing (important)

This handoff is private and has not been deployed. Review **all** files before making a public GitHub commit: the embedded CV from Version 6 has been retained byte-for-byte as `documents/Aakash_Sharma_CV.pdf`. It is a Customer 360/CDP-focused CV and includes a personal phone number and a commercial sales figure. Replace it with a publication-approved general-purpose PDF if either is unsuitable for public disclosure. Confirm client permission for the named case studies and their qualitative impact claims. A public repository exposes source files and commit history, even if a file is not part of `dist/`. Do not upload any private repository files, company code, raw customer data, unapproved results, credentials, or superseded confidential CVs. A later deletion may not remove data from Git history or copies.

## 1. Preview locally (Bash)

Extract the source ZIP, enter the extracted `portfolio_site` folder, then run:

```bash
python3 scripts/build.py
python3 scripts/verify.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop the server. Rerun the build after changes and refresh your browser. The generated `dist/` directory is ignored by Git and must not be edited by hand.

## 2. Publish to GitHub Pages

Only after the publication review above:

1. Create a **new empty public** repository named `aakashj16.github.io` on GitHub (do not initialise with README, gitignore or license). If this repo already exists, stop and review its contents; do not overwrite it.
2. From the extracted folder, run the following commands. Check the staged file list before committing. Use your existing authenticated GitHub setup; never commit credentials.

```bash
git init -b main
git add .
git status
git diff --cached --stat
git commit -m "Initial portfolio website"
git remote add origin https://github.com/aakashj16/aakashj16.github.io.git
git push -u origin main
```

3. On GitHub open repository **Settings → Pages → Build and deployment → Source → GitHub Actions**. The first workflow may fail if it ran before you enabled Pages. In **Actions → Build and deploy portfolio → Run workflow**, choose `main` to start again.
4. Check the build and deployment jobs succeeded. Open https://aakashj16.github.io and test navigation, each case study, mobile layout and download. The build checks broken local links before deployment. Enable Enforce HTTPS in Pages settings when available.

The workflow runs after every push to `main`, including CMS edits. No personal access token is needed by the provided workflow. If you later use a custom domain, set it in GitHub Pages settings, configure DNS, change Site settings → Site URL in the CMS, and redeploy.

## 3. Set up Pages CMS (one-time)

1. Open https://app.pagescms.org and sign in with GitHub.
2. Install/authorise the Pages CMS GitHub App for **Only select repositories**; select only `aakashj16.github.io`. Do not grant access to private employer repositories.
3. Select the portfolio repository and its `main` branch. The root `.pages.yml` defines the content editor. Review its fields and open an existing case study.
4. Make a harmless copy edit, save it and check that it produces a GitHub commit. Check Actions and the live page before relying on routine CMS updates. Hosted CMS integration has not been tested against your account in this handoff.

### Everyday maintenance (no ChatGPT needed)

| CMS section | What you can change |
| --- | --- |
| Site settings | Name, wordmark, site URL, homepage SEO title/description, copyright, footer |
| Home & selected work | Headline, tagline, bio, action labels, experience/value markers, section introduction |
| About me | Title, paragraphs, education |
| Expertise | Title, expertise groups and descriptions |
| Contact & CV | Contact copy, button labels/descriptions, email, social URLs, PDF selection |
| Case studies | Title, organisation, category, intro, tags, role, approach, example, business impact, evidence status, deep-dive topics, key learning, display order |

- **Edit text:** choose a section, change a field, save; the GitHub Action rebuilds the site. A long field uses a plain-text editor; no HTML or Markdown is required. Text is escaped by the generator so HTML is not interpreted.
- **Add a project:** create a new entry under Case studies, complete the fields, choose a positive integer display order and save with a unique lowercase hyphenated filename (e.g. `ai-agent-lab.json`). Existing filenames determine permanent URLs; avoid renaming existing projects. Update the homepage's selected-work introduction if the project count changes. The generator builds a card, a page and sitemap entry automatically.
- **Reorder:** change display order (1, 2, 3, ...). Duplicate values sort by filename; unique values are clearer.
- **Replace your CV:** in Contact & CV, use the CV PDF file field to upload/select a publication-approved PDF directly in `documents/`. Save the selection. The build publishes only the selected PDF to the website. Remove obsolete public PDFs from the repository if desired, but understand that prior public Git history is not erased. Do not upload sensitive copies even temporarily.
- **Restore a previous version:** on GitHub, review commit history. Revert a bad content commit through Git/GitHub, then let the deployment run. Check that related CV and content references still exist. For example, in a local clone: `git pull --ff-only`, `git revert <commit-sha>`, `git push`.
- **Edit visual design:** change `assets/styles.css` or templates/build code. Ordinary CMS editing intentionally cannot change site structure, animations or styling. The social-sharing image (`assets/social.png`) is a static designed asset; regenerate it if branding changes substantially. Navigation labels, section numbering and case study structural labels are shared template text, not regular CMS fields.

## 4. Source structure

```text
portfolio_site/
├── .github/workflows/deploy.yml
├── .pages.yml
├── .gitignore
├── assets/                 # V6 styles, favicon, social preview
├── content/                # CMS-managed JSON data
│   ├── site.json
│   ├── home.json
│   ├── about.json
│   ├── expertise.json
│   ├── contact.json
│   └── projects/           # one JSON per case study
├── documents/              # selected CV PDF (review before public upload)
├── templates/              # original animated SVG and contact icons
├── scripts/
│   ├── build.py
│   └── verify.py
└── README.md
```

The generated homepage is `dist/index.html`. Case study URLs are `case-studies/customer-360/`, `case-studies/sailor-vibes/`, `case-studies/predictive-clv/`, `case-studies/recommendation-engine/` and `case-studies/customer-segmentation/`. Static HTML is crawlable and works without JavaScript, including native expandable deep dives. `dist/` also contains a 404 page, sitemap, robots file, and selected assets. The site has no cookies, tracking, external fonts or third-party scripts. The CV and contact information are publicly accessible after deployment. No external contact delivery, live domain or CMS authentication was exercised locally.

## Documentation

- [Pages CMS quick start](https://pagescms.org/docs/quick-start/)
- [Pages CMS content configuration](https://pagescms.org/docs/configuration/content/)
- [Pages CMS media configuration](https://pagescms.org/docs/configuration/media/)
- [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
