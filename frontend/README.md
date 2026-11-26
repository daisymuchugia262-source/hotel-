# Hotel Billing System — Frontend

Static HTML + Tailwind (CDN) + ES modules.

## Run

The backend serves the frontend as static files:

    cd backend
    python run.py

Then open: http://localhost:5000/

## Structure

    index.html              → shell
    components/             → navbar, sidebar, footer HTML partials
    pages/<section>/*.html  → individual pages
    js/config/api-config.js → API base URL + fetch helper
    js/router.js            → hash-based page router
    js/pages/*.js           → page controllers
