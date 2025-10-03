.PHONY: setup run api dash test clean

setup:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt

run:
	python main.py

api:
	uvicorn src.api.app:app --reload --port 8000

dash:
	streamlit run src/dashboard/app.py

test:
	pytest -q

clean:
	rm -rf .venv data/processed/*.parquet *.db
