# UsedCar AI — Django marketplace + price predictor

This project contains a Django used-car marketplace and an integrated XGBoost price estimator.

## Requirements
- Windows 10/11
- Python 3.11 (recommended for this project)

## Setup (PowerShell)
Run these commands from the folder containing `manage.py`:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Main pages
- `/` — public marketplace, search and browse active car listings
- `/cars/new/` — publish a car (login required)
- `/my-listings/` — manage your own listings
- `/predictor/` — AI price estimator (login required)
- `/admin/` — Django administration

Create an account at `/register/` or log in at `/login/`.

## Notes
- The virtual environment is intentionally not included. Each developer must create their own environment on their own computer.
- The supplied serialized ML pipeline was trained with scikit-learn 1.9.1. The requirements file pins that version to reduce model-loading incompatibilities.
- Marketplace prices are stored/displayed in TND. The predictor uses the training dataset's original feature conventions and returns a model estimate in the dataset's currency (USD); do not compare it directly with TND listing prices without currency conversion and validation.
- Listing images are supplied as image URLs; the application does not bundle a car-photo library.
- This is a development setup. Before production, configure a secret key, `DEBUG=False`, HTTPS, allowed hosts, email, and secure media storage.

## Multiple car photos

Marketplace listings now support a photo gallery in addition to the original legacy `image` field:

- Upload up to 10 photos per listing (JPG, PNG or WEBP; 5 MB maximum per file).
- The first uploaded photo is selected as the initial cover photo.
- On the edit page, choose a different cover photo or mark photos for removal.
- Selected images are previewed before the listing is saved.
- The listing detail page displays clickable thumbnails.

After updating your project files, activate your virtual environment and run:

```powershell
python manage.py migrate
python manage.py runserver
```

Uploaded images are stored under `media/car_photos/gallery/`. Keep `MEDIA_URL` and `MEDIA_ROOT` configured in settings, and ensure your development URL configuration serves media files while `DEBUG=True`.

## Buyer/seller messaging

Logged-in buyers can contact a seller from an active car listing. Conversations are private to the listing's buyer and seller, appear in the Messages inbox, and support follow-up messages. Apply migrations with `python manage.py migrate`.

## Messaging notifications (added)

The marketplace now shows unread-message counts in the navigation bar and beside each conversation in the inbox. Opening a conversation marks incoming messages as read.

New messages also trigger an email notification to the other participant, provided that participant has an email address. For local development, Django uses the console email backend by default, so the email content appears in the terminal running `python manage.py runserver` rather than being delivered externally.

To send real email, configure these environment variables before starting Django:

- `EMAIL_BACKEND` (for example, `django.core.mail.backends.smtp.EmailBackend`)
- `EMAIL_HOST`
- `EMAIL_PORT` (usually `587` for TLS)
- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`
- `EMAIL_USE_TLS` (`True` or `False`)
- `EMAIL_USE_SSL` (`True` or `False`)
- `DEFAULT_FROM_EMAIL`

Keep email credentials in environment variables; do not commit passwords to source control. After configuring SMTP, test with two accounts that have valid email addresses.
