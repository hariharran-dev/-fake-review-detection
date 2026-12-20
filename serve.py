import os

from waitress import serve

from app import app
from src.predict import load_model

if __name__ == "__main__":
    load_model()
    serve(app, host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5050")),
          threads=4, max_request_body_size=12_500_000)
