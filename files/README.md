# Rail Gallery

Personal railway photography gallery hosted on GitHub Pages.

---

## Setup (one-time)

### 1. Create the GitHub repository

1. Go to [github.com/new](https://github.com/new)
2. Name it `rail-gallery` (or anything you like)
3. Set it to **Public**
4. Do **not** tick "Add a README" — leave it empty
5. Click **Create repository**

### 2. Put these files in a folder on your computer

You need:
```
rail-gallery/
  index.html
  gallery-data.json
  upload.py
  photos/          ← created automatically
```

### 3. Open upload.py and fill in your details

At the top of `upload.py`, set:
```python
GITHUB_USERNAME = "your-github-username"
REPO_NAME       = "rail-gallery"
```

### 4. Initialise Git and push for the first time

Open a terminal / command prompt in your `rail-gallery` folder and run:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/rail-gallery.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

### 5. Enable GitHub Pages

1. Go to your repo on GitHub
2. Click **Settings** → **Pages**
3. Under "Source" choose **Deploy from a branch**
4. Branch: `main`, folder: `/ (root)`
5. Click **Save**

After a minute your site will be live at:
`https://YOUR-USERNAME.github.io/rail-gallery/`

---

## Adding photos (daily use)

Just run:
```bash
python upload.py
```

Follow the prompts — it will:
- Ask for the photo file
- Resize it for the web
- Ask for title, class, location, date, notes
- Commit and push to GitHub automatically
- Your site updates within seconds

### Requirements

```bash
pip install pillow gitpython
```

---

## Notes

- Photos are stored in the `photos/` folder in the repo
- `gallery-data.json` holds all the metadata
- The website has filters by train class and year, plus a lightbox viewer
- Only you can add photos — visitors just browse
