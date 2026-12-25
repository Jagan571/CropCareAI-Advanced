# CropCare AI frontend

This Django project packages the 8 web and 6 mobile Stitch exports, with shared navigation and browser-local demo interactions. Mobile history and settings share the combined mobile screen. Crop Health & Farming Tips uses the responsive web design on mobile. Original design system is included.

## Run separately
On Windows PowerShell, open this folder in VS Code:

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

Open http://127.0.0.1:8000/ . Internet is required for Tailwind CDN and Google Fonts / Material Symbols. Images are bundled locally. Resize the browser to test mobile (below 768px); the page reloads when the layout changes.

## Merge into an existing project
Back up your project first. Copy the contents of cropcare/templates/cropcare/ and cropcare/static/cropcare/ into the corresponding app folders. Replace cropcare/views.py and cropcare/urls.py with the supplied versions (merge if you have existing backend code). Ensure 'cropcare' is in INSTALLED_APPS. In your project urls.py include path('', include('cropcare.urls')) and import include from django.urls. Do not add a second root route. Restart the server. The old home.html and CSS can remain unused.

## Scope
Frontend prototype only. Language choice, crop list, and typed demo messages are stored in localStorage, not a database. Language selection does not translate the entire UI. Chat replies and disease results are sample content, not live AI diagnosis. Weather and tips are sample content. Connect a real backend for AI, diagnosis, weather, authentication and persistent user data before production. Voice input and speech depend on browser support and permissions. Do not use the sample disease recommendations as a diagnosis or treatment prescription. Tailwind CDN and Google Fonts require internet; use a production CSS build before deployment.
