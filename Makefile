.PHONY: install test format lint clean notebook streamlit help

help:
	@echo "Comandos disponíveis:"
	@echo "  make install    - Instala dependências com Poetry"
	@echo "  make test       - Executa testes com pytest"
	@echo "  make format     - Formata código com black e isort"
	@echo "  make lint       - Verifica qualidade do código"
	@echo "  make clean      - Remove arquivos temporários"
	@echo "  make notebook   - Inicia Jupyter Notebook"
	@echo "  make streamlit  - Inicia dashboard Streamlit"
	@echo "  make test-db    - Testa conexão com banco de dados"
	@echo "  make shell      - Ativa shell do Poetry"

install:
	poetry install

test:
	poetry run pytest -v --cov=src --cov-report=html

format:
	poetry run black src/ config/
	poetry run isort src/ config/

lint:
	poetry run flake8 src/ config/
	poetry run pylint src/ config/
	poetry run mypy src/ config/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -f .coverage

notebook:
	poetry run jupyter notebook notebooks/

streamlit:
	poetry run streamlit run streamlit_app/app.py

test-db:
	poetry run python src/database_connector.py

shell:
	poetry shell
