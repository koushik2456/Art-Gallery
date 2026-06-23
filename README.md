---
title: Art Gallery
emoji: 🎨
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# Art Gallery

Django e-commerce web app for browsing and purchasing art (Photography, Painting, Sculpture, Art).

## Features

- User registration, login, and profile management
- Product catalog by category
- Shopping cart and Razorpay checkout
- Django admin panel for managing art products

## Local development

```bash
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python seed_demo_data.py
python manage.py runserver 8001
```

Open http://127.0.0.1:8001/

## Hugging Face Spaces deployment

1. Create a new **Docker** Space on [Hugging Face](https://huggingface.co/spaces).
2. Connect this GitHub repo: `koushik2456/Art-Gallery`
3. Add these **Repository secrets** in Space Settings → Variables:

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes | Long random Django secret key |
| `DEBUG` | No | `False` for production (default on HF) |
| `RAZOR_KEY_ID` | For payments | Razorpay key |
| `RAZOR_KEY_SECRET` | For payments | Razorpay secret |

4. After deploy, create an admin user via the Space **Terminal** tab:

```bash
python manage.py createsuperuser
```

5. Admin panel: `https://<your-space>.hf.space/admin/`

## Environment variables

See `.env.example` for all supported variables.
