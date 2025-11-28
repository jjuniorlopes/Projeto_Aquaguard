.PHONY: install test format lint clean notebook streamlit streamlit-ml help run test-llm

help:
	@echo "Comandos disponíveis:"
	@echo "  make install       - Instala dependências com Poetry"
	@echo "  make run           - Inicia aplicação unificada (RECOMENDADO)"
	@echo "  make streamlit     - Alias para 'make run'"
	@echo "  make streamlit-ml  - Inicia dashboard ML/AI antigo (deprecated)"
	@echo "  make test          - Executa testes com pytest"
	@echo "  make test-db       - Testa conexão com banco de dados"
	@echo "  make test-llm      - Testa agente LLM"
	@echo "  make format        - Formata código com black e isort"
	@echo "  make lint          - Verifica qualidade do código"
	@echo "  make clean         - Remove arquivos temporários"
	@echo "  make notebook      - Inicia Jupyter Notebook"
	@echo "  make shell         - Ativa shell do Poetry"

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

run:
	@echo "🚀 Iniciando AquaGuard - Aplicação Unificada"
	@echo "📊 Dashboard + 🤖 Machine Learning + 💬 LLM Agent"
	@echo "IMPORTANTE: Certifique-se de que .streamlit/secrets.toml está configurado"
	@echo ""
	poetry run streamlit run app.py

streamlit: run

streamlit-ml:
	@echo "⚠️  AVISO: Este comando está deprecated!"
	@echo "Use 'make run' ou 'poetry run streamlit run app.py'"
	@echo ""
	@echo "Iniciando dashboard ML/AI antigo..."
	poetry run streamlit run streamlit_app/app_ml.py

test-db:
	@echo "🔍 Testando conexão com banco de dados MySQL..."
	poetry run python src/database_llm.py

test-llm:
	@echo "🤖 Testando Agente LLM..."
	poetry run python scripts/test_llm_agent.py

shell:
	poetry shell
