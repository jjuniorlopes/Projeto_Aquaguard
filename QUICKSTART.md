# ⚡ AquaGuard - Início Rápido (5 minutos)

Comece a usar o AquaGuard em apenas 5 minutos!

---

## 📦 Passo 1: Baixar e Instalar (2 min)

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/aquaguard.git
cd aquaguard

# 2. Instale Poetry (gerenciador de dependências)
curl -sSL https://install.python-poetry.org | python3 -

# 3. Instale as dependências
poetry install
```

---

## ⚙️ Passo 2: Configurar (2 min)

```bash
# 1. Copie o arquivo de configuração
cp .streamlit/secrets.toml.example .streamlit/secrets.toml

# 2. Edite o arquivo (use seu editor preferido)
nano .streamlit/secrets.toml
# ou
code .streamlit/secrets.toml
```

**Mínimo necessário para funcionar:**

```toml
# Banco de dados
[mysql]
host = "rhmysqlsrv02.redehost.com.br"
user = "aquagard"
password = "SUA-SENHA-AQUI"  # ⚠️ SOLICITAR AO ADMIN
database = "aquagard"

# Tabelas
TABLE_SENSORES = "sensores_leituras"
TABLE_SANEAMENTO = "municipios_saneamento_basico"

# LLM (OPCIONAL - para Agente LLM)
GOOGLE_API_KEY = "sua-api-key"  # https://aistudio.google.com/
LLM_PROVIDER = "auto"
```

---

## 🚀 Passo 3: Executar (1 min)

```bash
poetry run streamlit run app.py
```

A aplicação abrirá automaticamente em: **http://localhost:8501** 🎉

---

## 📱 O que você pode fazer agora?

### ✅ Funciona SEM configurar LLM:
- ✅ Dashboard de visualização
- ✅ Machine Learning (previsões H₂S, PAS, risco)
- ✅ Ranking de Saneamento
- ✅ Análise de Correlação

### ⭐ Funciona COM LLM configurado:
- ⭐ Agente LLM Especialista (perguntas em linguagem natural)

---

## 🆘 Problemas?

### "Access denied" ao conectar no banco

**Solução:** Verifique a senha em `.streamlit/secrets.toml`

### "Command not found: poetry"

**Solução:**
```bash
export PATH="$HOME/.local/bin:$PATH"
# Ou reinstale: curl -sSL https://install.python-poetry.org | python3 -
```

### Quer configurar o LLM depois?

Sem problema! Edite `.streamlit/secrets.toml` quando quiser e:
```bash
# Reinicie a aplicação
Ctrl+C
poetry run streamlit run app.py
```

---

## 📚 Próximos Passos

- 📖 **Guia completo:** [INSTALL.md](INSTALL.md)
- 🤖 **Usar o Agente LLM:** [AGENTE_LLM_QUICKSTART.md](AGENTE_LLM_QUICKSTART.md)
- 📊 **Entender o projeto:** [README.md](README.md)

---

**🎉 Pronto! Você está usando o AquaGuard!**

Explore as 6 páginas disponíveis na sidebar:
- 📊 Dashboard
- 🤖 Machine Learning
- 💬 Agente LLM
- 🏆 Ranking Saneamento
- 🔬 Correlação Saneamento
- ℹ️ Sobre
