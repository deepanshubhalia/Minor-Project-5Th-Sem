# Minor-Project-5Th-Sem

Deepfake demo project with a Flask UI.

## Run locally

```bash
python demo_app_new.py
```

Open `http://localhost:8000`.

## Demo behavior

- `image1.jpg` -> REAL (92%)
- `image2.jpg` -> FAKE (88%)
- `image3.jpg` -> NO FACE
- Any other image -> REAL (default)

## Vercel deployment

This repository includes `vercel.json` and `api/index.py` for deployment on Vercel.
