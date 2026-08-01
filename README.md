## 📓 Dearly

## Overview

Dearly is a private digital journaling app that gives people a calm, personal space to write about their lives, organize memories, and reflect on how they feel. It recreates the warmth of a paper journal through notebook-inspired pages, handwritten details, soft colors, and customizable themes while adding the convenience and privacy of a secure web application. Writers can capture everyday moments, save unfinished thoughts, revisit past entries, track moods, and use gentle writing prompts whenever they are unsure how to begin. Dearly is designed to encourage reflection—not to diagnose users or replace professional mental-health support. Every journal belongs only to its owner, with optional extra protection available for especially private pages.

## Features

- **Private accounts:** Register, log in, log out, and reset passwords using Django's secure authentication system.
- **Personal journal entries:** Create, read, edit, delete, and save entries as drafts. Every entry is restricted to its owner.
- **Organization:** Search journal text, filter by mood or category, add custom tags, and mark meaningful entries as favorites.
- **Mood tracking:** Choose from eight moods and review emotional patterns through the dashboard, history view, and monthly calendar.
- **Writing insights:** See recent entries, total entries, weekly activity, and the current writing streak.
- **Prompt assistant:** Generate category- and mood-aware prompts, with curated prompts available even when the OpenAI API is not configured.
- **Extra-private pages:** Lock selected entries behind the account password or a separately hashed journal PIN.
- **Personal touches:** Attach an optional image and choose from classic cream, soft sage, or dusty rose journal themes.
- **Responsive journal design:** Paper textures, notebook lines, handwritten details, and accessible layouts adapt across desktop and mobile screens.

## Demo Walkthrough/Picture

<p font-weight=bold; >Pictures</p>

<img src="static/images/picture_1.png" width=500>
<img src="static/images/picture_2.png" width=500>
<img src="static/images/picture_3.png" width=500>

<p>Demo</p>

<img src="static/images/demo.gif" width=500>

## How Dearly works

1. **Create a private journal.** A user registers, and Django securely hashes the password and starts an authenticated session.
2. **Capture a moment.** The writer starts a new page, adds a title and date, selects a mood and category, and can include tags, an image, or a writing prompt.
3. **Save it their way.** An entry can be published to the private journal, kept as a draft, favorited, or protected with an extra lock.
4. **Return and reflect.** Search and filters make old pages easy to find, while the dashboard, mood history, streak, and calendar reveal writing patterns over time.
5. **Get a gentle nudge.** The prompt assistant validates every request and response with Pydantic. It uses OpenAI when configured and automatically falls back to curated prompts when it is not.

## Tech stack

* Backend - Python and Django for application logic, routing, forms, authentication, sessions, and security
* Data - Django ORM and SQLite for user-owned journal records and local development storage.
* AI - OpenAI Responses API and Pydantic for structured prompt generation and request-and-response validation.
* Frontend - Django Templates, HTML, CSS, and JavaScript for server-rendered pages and lightweight interactions.
* Media - Pillow and Django media storage for optional journal image validation and uploads.
* Production - PostgreSQL, HTTPS, and durable media storage are recommended for deployment.

## Optional live AI prompts

Dearly always includes curated, mood-aware prompts, so no key is required. To enable live prompts, add `OPENAI_API_KEY` to `.env`. The service uses the OpenAI Responses API with Pydantic structured output and falls back safely if the API is unavailable.

## Security notes

- Django authentication handles password hashing, validation, sessions, CSRF protection, and password reset tokens.
- Every entry lookup is scoped to the authenticated owner.
- Journal PINs use Django's password hashing utilities and are never stored in plain text.
- Production security cookies, HTTPS redirect, and HSTS activate when `DEBUG=False`.
- Password-reset emails print to the development console by default. Configure a real email backend before production.


## How to Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver

##Extra  commands to run

python manage.py check
python manage.py test
python manage.py createsuperuser
python manage.py collectstatic
```
Open `http://127.0.0.1:8000/`, create an account, and begin writing.
