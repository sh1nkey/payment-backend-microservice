#!/bin/bash

alembic upgrade head
python -m src.main
#uvicorn src.main:app --host 0.0.0.0 --port 8000