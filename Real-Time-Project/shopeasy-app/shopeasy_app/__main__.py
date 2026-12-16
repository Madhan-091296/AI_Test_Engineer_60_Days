"""Start ShopEasy:  python -m shopeasy_app   then open http://127.0.0.1:8000"""
import argparse

import uvicorn

from shopeasy_app import db, settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the ShopEasy practice shop.")
    parser.add_argument("--port", type=int, default=settings.PORT)
    parser.add_argument("--reset", action="store_true", help="load fresh seed data before starting")
    args = parser.parse_args()
    if args.reset:
        db.reset()
    print(f"ShopEasy running on http://{settings.HOST}:{args.port}  (API docs: /docs; bugs mode: {settings.BUGS})")
    uvicorn.run("shopeasy_app.main:app", host=settings.HOST, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
