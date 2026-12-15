.PHONY: install test notebooks docs pipeline dashboard lint

install:
	python -m pip install -r requirements.txt

test:
	python -m pytest tests/ -q

notebooks:
	python tests/run_notebooks.py

docs:
	python tests/validate_docs.py

pipeline:
	python pipelines/run_pipeline.py --scale small

dashboard:
	streamlit run dashboards/app.py

lint:
	python -m compileall -q src pipelines automation dashboards projects
