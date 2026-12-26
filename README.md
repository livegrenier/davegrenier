# Source website of davegrenier.ca

[![CI](https://github.com/livegrenier/davegrenier/actions/workflows/ci.yml/badge.svg)](https://github.com/livegrenier/davegrenier/actions/workflows/ci.yml)

The source of my resume, live at [www.davegrenier.ca](https://www.davegrenier.ca). It is a small Django site
with an admin that looks like the resume itself: click a part to change it, drag jobs to put them in order.

![The site](docs/site.png)

![The admin](docs/admin.png)

## What is inside

- **Django and PostgreSQL**, served by gunicorn behind nginx in one container
- **A custom admin** built on Django's own: a home screen that mirrors the page, ordering by drag or keyboard,
  file previews
- **Text cleanup**: text pasted from Word, with bullets typed by hand, is turned into real headings and nested lists
- **A light page**: one stylesheet, a few lines of JavaScript, no framework, nothing loaded from other sites. It prints
  as a proper resume and works on phones.
- **Pictures** resized to WebP the first time they are shown

## Run it

You need Docker.

```sh
cp .env.example .env   # then change the passwords
docker compose up --build
```

The site is at <http://localhost:8080> and the admin at <http://localhost:8080/admin/>. It starts empty: sign in with the
account from `.env` and fill it in.

## Test it

```sh
pip install -r requirements.txt ruff
export DEBUG_DAVE=1
python data/manage.py test resume
ruff check && ruff format --check
```

The same checks run on every push.

## Where things are

| Path | What it does |
| --- | --- |
| `data/resume/models.py` | The content: intro, skills, jobs, logos |
| `data/resume/richtext.py` | Turns pasted text into clean HTML |
| `data/resume/content.py` | Gathers what the page shows, with dates and lengths |
| `data/resume/admin.py`, `admin_base.py` | The admin screens and saving the order |
| `data/resume/templates/` | The page and the admin templates |
| `data/dgrenier/settings.py` | Settings, read from the environment |
| `Dockerfile`, `nginx.conf`, `supervisord.conf` | The container |

## Fonts

Saira Extra Condensed and Open Sans, both under the SIL Open Font License.
