# 💧 AquaGuard - Sistema Inteligente de Monitoramento de Qualidade da Água

[![Artigo Científico](https://img.shields.io/badge/Artigo-Científico-blue)](docs/Aplicacoes_de_Inteligencia_Artificial_Analise_Gas_H2S_Recursos_Hidricos_Impactos_na_Saude_Humana.pdf)
[![Python](https://img.shields.io/badge/Python-3.9+-green.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red.svg)](https://streamlit.io/)
[![MicroPython](https://img.shields.io/badge/MicroPython-IoT-orange.svg)](https://micropython.org/)

## 📖 Sobre o Projeto

O **AquaGuard** é um sistema integrado de monitoramento e análise de qualidade da água em corpos hídricos brasileiros, desenvolvido com **Machine Learning**, **Inteligência Artificial** e **IoT**. O projeto combina sensores físicos, análise preditiva e um agente LLM especialista para fornecer insights em tempo real sobre a saúde de rios, lagos e outros ambientes aquáticos.

> 📄 **Publicação Científica:**
> Este projeto é baseado no artigo científico: **"Aplicações de Inteligência Artificial para Análise do Gás H₂S em Recursos Hídricos e Impactos na Saúde Humana"**
> 📖 [Leia o artigo completo (PDF)](docs/Aplicacoes_de_Inteligencia_Artificial_Analise_Gas_H2S_Recursos_Hidricos_Impactos_na_Saude_Humana.pdf)

### 🎯 Objetivos Principais

1. **Monitoramento em Tempo Real**: Coletar dados de sensores IoT (temperatura, pH, H₂S, oxigênio dissolvido, etc.)
2. **Análise Preditiva**: Prever cenários críticos para vida aquática e saúde humana
3. **Inteligência Artificial**: Permitir consultas em linguagem natural sobre dados e normas técnicas
4. **Decisões Baseadas em Dados**: Auxiliar gestores públicos e ambientais na tomada de decisões
5. **Conformidade Normativa**: Verificar aderência às normas CONAMA 357/2005 e NR-15

### 🌊 Problema que Resolvemos

A poluição e degradação de corpos d'água afetam diretamente:
- 🐟 **Vida aquática**: Morte de peixes por hipóxia ou toxicidade
- 👨‍👩‍👧‍👦 **Saúde humana**: Doenças de veiculação hídrica
- 🏭 **Saneamento básico**: Falta de infraestrutura adequada em municípios

O AquaGuard oferece uma solução acessível, escalável e inteligente para monitorar e antecipar esses problemas.

---

## 🔬 Componentes do Sistema

### 1. 🖥️ Hardware IoT - Sensores MicroPython

Os dados são coletados por sensores IoT programados em **MicroPython** que medem:
- Temperatura da água (°C)
- pH (acidez/alcalinidade)
- H₂S - Sulfeto de hidrogênio (ppm)
- OD - Oxigênio dissolvido (mg/L)
- Velocidade do vento (m/s)
- Pressão arterial sistólica/diastólica (PAS/PAD) - indicadores de saúde humana

**🎮 Simulador de Hardware Online:**
Você pode visualizar e testar o código MicroPython dos sensores em tempo real:
👉 **[Wokwi - Simulador AquaGuard](https://wokwi.com/projects/444705425947549697)**

O simulador permite:
- Visualizar leituras dos sensores em tempo real
- Modificar parâmetros ambientais
- Testar o código antes de implantar no hardware físico

### 2. 🗄️ Banco de Dados MySQL

Armazena histórico de leituras dos sensores e dados de saneamento básico dos municípios brasileiros.

**Tabelas principais:**
- `sensores_leituras`: Dados dos sensores IoT
- `municipios_saneamento_basico`: Indicadores de saneamento (IBGE/SNIS)

### 3. 📊 Dashboard Interativo (Streamlit)

Aplicação web com 6 páginas integradas:

#### 📈 Dashboard
- KPIs em tempo real (temperatura, pH, H₂S, OD)
- Gráficos de séries temporais
- Análise por local de coleta
- Exportação de dados

#### 🤖 Machine Learning
- **Previsão de H₂S**: Antecipa níveis tóxicos para vida aquática
- **Previsão de PAS**: Impactos na saúde humana por exposição
- **Classificação de Risco**: Categoriza cenários (Baixo/Moderado/Alto)
- **Visualização R²**: Avaliação de desempenho dos modelos
- **Simuladores "E se?"**: Teste cenários futuros

#### 💬 Agente LLM Especialista
- **Text-to-SQL**: Faça perguntas em linguagem natural ("Quantos registros temos?")
- **RAG (Retrieval-Augmented Generation)**: Consulta normas técnicas (CONAMA, NR-15)
- **Google Gemini 2.5 + Ollama**: Fallback automático para resiliência
- **Cache Inteligente**: Reduz custos de API em 80-90%
- **Memória Conversacional**: Lembra das últimas 5 interações

#### 🏆 Ranking de Saneamento
- Top 10 melhores/piores municípios
- Indicadores: água tratada, esgoto, coleta de lixo
- Análise comparativa

#### 🔬 Correlação Saneamento
- Matriz de correlações entre indicadores
- Identificação de padrões
- Heatmaps interativos

#### ℹ️ Sobre
- Metodologia do projeto
- Referências técnicas
- Informações do sistema

---

## 🚀 Instalação Rápida

**Primeira vez usando o projeto?** Siga o guia completo: **[INSTALL.md](INSTALL.md)**

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/aquaguard.git
cd aquaguard

# 2. Instale Poetry (gerenciador de dependências)
curl -sSL https://install.python-poetry.org | python3 -
poetry install

# 3. Configure credenciais
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
nano .streamlit/secrets.toml  # Edite com as configurações abaixo

# 4. Execute a aplicação
poetry run streamlit run app.py
```

### ⚙️ Configuração (Opcional)

**O banco de dados já está pré-configurado no código!** 🎉

Você pode executar a aplicação imediatamente sem configurar nada. As credenciais do banco de dados já estão integradas no sistema.

**Configuração do LLM (Opcional - apenas para usar o Agente LLM):**

Se quiser usar o **Agente LLM Especialista**, edite `.streamlit/secrets.toml`:

```toml
# Google Gemini API (Recomendado - Grátis)
# Obtenha sua chave em: https://aistudio.google.com/
GOOGLE_API_KEY = "sua-google-api-key-aqui"
LLM_PROVIDER = "auto"
```

**⏱️ Tempo estimado:** 5 minutos (sem LLM) | 10 minutos (com LLM)

**🌐 Acesso:** http://localhost:8501

**📌 Nota:**
- ✅ Dashboard, ML e Ranking funcionam **sem configuração**
- ⭐ Agente LLM requer API key do Google Gemini (opcional)

---

## 🎮 Como Usar

### Executar a Aplicação

```bash
# Método 1: Via Makefile
make run

# Método 2: Diretamente com Poetry
poetry run streamlit run app.py

# Método 3: Ativar ambiente virtual
poetry shell
streamlit run app.py
```

### Testar Conexão com Banco de Dados

```bash
make test-db
# ou
poetry run python src/database_llm.py
```

### Testar Agente LLM

```bash
make test-llm
# ou
poetry run python scripts/test_llm_agent.py
```

### Ver Todos os Comandos

```bash
make help
```

---

## 📚 Documentação Completa

### Início Rápido
- 📖 **[GETTING_STARTED.md](GETTING_STARTED.md)** - Guia de navegação (comece aqui!)
- ⚡ **[QUICKSTART.md](QUICKSTART.md)** - Instalação em 5 minutos
- 📥 **[INSTALL.md](INSTALL.md)** - Instalação completa e detalhada

### Agente LLM (Inteligência Artificial)
- ⚡ **[AGENTE_LLM_QUICKSTART.md](AGENTE_LLM_QUICKSTART.md)** - Configuração rápida
- 📚 **[AGENTE_LLM_GUIA_USO.md](AGENTE_LLM_GUIA_USO.md)** - 10 exemplos práticos
- 🔄 **[LLM_FALLBACK_GUIDE.md](LLM_FALLBACK_GUIDE.md)** - Gemini + Ollama

### Referência Completa
- 📖 **[DOCS_INDEX.md](DOCS_INDEX.md)** - Índice de 27 documentos
- 🔧 **[PHASE6_IMPLEMENTATION_SUMMARY.md](PHASE6_IMPLEMENTATION_SUMMARY.md)** - Detalhes técnicos

---

## 🛠️ Tecnologias Utilizadas

### Hardware & IoT
- **MicroPython**: Programação dos sensores IoT
- **ESP32/ESP8266**: Microcontroladores (compatíveis)
- **Sensores**: pH, H₂S, temperatura, oxigênio dissolvido

### Backend & Dados
- **Python 3.9+**: Linguagem principal
- **Poetry**: Gerenciamento de dependências
- **MySQL**: Banco de dados relacional
- **SQLAlchemy**: ORM para queries
- **Pandas & NumPy**: Manipulação de dados

### Machine Learning
- **Scikit-learn**: Random Forest, Gradient Boosting, SVM
- **XGBoost & LightGBM**: Modelos de ensemble avançados
- Modelos de **Regressão**: H₂S, PAS
- Modelos de **Classificação**: Risco ambiental

### Visualização
- **Streamlit**: Dashboards interativos
- **Plotly**: Gráficos dinâmicos
- **Matplotlib & Seaborn**: Visualizações estáticas

### Inteligência Artificial
- **LangChain 0.3**: Framework para LLM
- **Google Gemini 2.5 Flash**: Modelo de linguagem primário
- **Ollama (Llama 3.2)**: LLM local (fallback)
- **FAISS 1.8**: Vector database para RAG
- **Sentence-Transformers**: Embeddings locais
- **PyMuPDF**: Processamento de PDFs

### Desenvolvimento
- **Jupyter**: Notebooks de análise
- **Pytest**: Testes automatizados
- **Black, Flake8, Pylint**: Qualidade de código
- **Git**: Controle de versão

---

## 📁 Estrutura do Projeto

```
aquaguard/
│
├── app.py                      # 🚀 Aplicação principal (ponto de entrada)
├── pages/                      # 📄 Páginas do dashboard Streamlit
│   ├── dashboard_page.py       # Dashboard principal
│   ├── ml_analysis_page.py     # Machine Learning
│   ├── llm_agent_page.py       # Agente LLM
│   ├── sanitation_ranking_page.py
│   ├── correlation_analysis_page.py
│   └── about_page.py
│
├── src/                        # 📦 Código fonte
│   ├── database_llm.py         # Conexão MySQL
│   ├── ml_models.py            # Modelos de ML
│   ├── llm_agent.py            # Agente LLM
│   ├── llm_fallback.py         # Sistema de fallback
│   ├── embedding_cache.py      # Cache de embeddings
│   ├── sanitation_extractor.py # Dados de saneamento
│   └── utils.py                # Funções utilitárias
│
├── scripts/                    # 🧪 Scripts de teste e treinamento
│   ├── test_llm_agent.py       # Testes do LLM
│   └── train_ml_models.py      # Treinar modelos
│
├── data/                       # 📊 Dados do projeto
│   ├── raw/                    # Dados brutos
│   └── processed/              # Dados processados
│
├── database/                   # 🗄️ Migrações e schemas
├── reports/                    # 📑 Relatórios gerados
├── notebooks/                  # 📓 Jupyter notebooks
│
├── .streamlit/                 # ⚙️ Configurações Streamlit
│   ├── config.toml
│   └── secrets.toml.example    # Template de credenciais
│
├── pyproject.toml              # 📦 Dependências Poetry
├── Makefile                    # 🔧 Comandos úteis
└── README.md                   # 📖 Este arquivo
```

---

## 🌍 Impacto e Aplicações

### Gestão Pública
- Monitoramento de rios e lagos municipais
- Fiscalização de indústrias poluidoras
- Planejamento de saneamento básico

### Meio Ambiente
- Preservação de ecossistemas aquáticos
- Detecção precoce de poluição
- Acompanhamento de recuperação ambiental

### Saúde Pública
- Prevenção de doenças hídricas
- Alertas de contaminação
- Correlação saúde x qualidade da água

### Pesquisa Científica
- Análise de séries temporais ambientais
- Validação de modelos preditivos
- Estudos de impacto ambiental

---

## 🎯 Diferenciais do Projeto

✅ **Open Source**: Código totalmente aberto e documentado
✅ **Escalável**: Suporta múltiplos sensores e locais
✅ **Inteligente**: Agente LLM para consultas em linguagem natural
✅ **Preditivo**: Antecipa problemas antes que ocorram
✅ **Acessível**: Interface web simples e intuitiva
✅ **Resiliente**: Fallback automático (Gemini → Ollama)
✅ **Econômico**: Cache reduz custos de API em 80-90%
✅ **Documentado**: 27+ documentos de referência
✅ **Testável**: Simulador online do hardware

---

## 📊 Exemplos de Uso

### Exemplo 1: Consulta em Linguagem Natural
```
Usuário: "Qual o nível médio de H2S nos últimos 7 dias?"
Agente LLM: "O nível médio de H₂S nos últimos 7 dias foi 3.2 ppm,
             dentro dos limites aceitáveis segundo a CONAMA 357/2005."
```

### Exemplo 2: Previsão de Risco
```
Usuário: Define cenário com temperatura = 30°C, pH = 5.5, OD = 3 mg/L
Sistema ML: "⚠️ RISCO ALTO - Previsão de H₂S: 18.5 ppm
             Vida aquática em risco. Recomenda-se intervenção."
```

### Exemplo 3: Ranking de Municípios
```
Usuário: Acessa página "Ranking de Saneamento"
Sistema: Exibe top 10 municípios com melhor/pior infraestrutura
         de saneamento básico com gráficos interativos
```

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFuncionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

**Antes de contribuir:**
- Leia [INSTALL.md](INSTALL.md) para configurar o ambiente
- Siga os padrões de código (Black, Flake8, Pylint)
- Adicione testes para novas funcionalidades
- Atualize a documentação conforme necessário

---

## 📄 Licença

Este projeto está sob licença a ser definida. Consulte o arquivo LICENSE para mais detalhes.

---

## 📞 Suporte

- **Documentação**: [DOCS_INDEX.md](DOCS_INDEX.md) - 27 documentos disponíveis
- **Instalação**: [INSTALL.md](INSTALL.md)
- **FAQ**: [GETTING_STARTED.md](GETTING_STARTED.md)
- **Issues**: Abra uma issue no GitHub com detalhes completos

---

## 🎓 Autores e Reconhecimentos

**Engineering Manager** - Data Science & Software Engineering

**Agradecimentos especiais:**
- IBGE - Dados de saneamento básico
- Google Gemini - API de IA generativa
- Ollama - LLM local open source
- Comunidade Python & Streamlit

---

## 📚 Publicação Científica

Este projeto é fundamentado em pesquisa científica rigorosa sobre a aplicação de Inteligência Artificial na análise de qualidade da água.

### 📄 Artigo

**Título:** "Aplicações de Inteligência Artificial para Análise do Gás H₂S em Recursos Hídricos e Impactos na Saúde Humana"

**Resumo:** O artigo apresenta uma abordagem inovadora utilizando Machine Learning e Inteligência Artificial para monitorar e prever níveis de Sulfeto de Hidrogênio (H₂S) em corpos hídricos, correlacionando com impactos na saúde humana e vida aquática. O estudo integra dados de sensores IoT, modelos preditivos e um agente LLM especialista para fornecer análises em tempo real e apoiar a tomada de decisões em gestão ambiental.

**Acesso:** 📖 [Leia o artigo completo (PDF)](docs/Aplicacoes_de_Inteligencia_Artificial_Analise_Gas_H2S_Recursos_Hidricos_Impactos_na_Saude_Humana.pdf)

**Principais Contribuições:**
- 🔬 Modelo preditivo de H₂S com alta acurácia
- 🏥 Correlação entre qualidade da água e saúde humana
- 🤖 Agente LLM para consultas em linguagem natural
- 🌊 Sistema integrado IoT + ML + IA
- 📊 Visualizações interativas e dashboards

**Palavras-chave:** Inteligência Artificial, Machine Learning, Qualidade da Água, H₂S, Saúde Pública, IoT, MicroPython, LLM

### 📖 Como Citar

```bibtex
@article{aquaguard2025,
  title={Aplicações de Inteligência Artificial para Análise do Gás H₂S em Recursos Hídricos e Impactos na Saúde Humana},
  author={[Autor(es)]},
  journal={[Nome da Revista/Conferência]},
  year={2025},
  note={Sistema AquaGuard - \url{https://github.com/seu-usuario/aquaguard}}
}
```

---

## 🔗 Links Úteis

- 📄 **[Artigo Científico (PDF)](docs/Aplicacoes_de_Inteligencia_Artificial_Analise_Gas_H2S_Recursos_Hidricos_Impactos_na_Saude_Humana.pdf)** - Publicação científica
- 🎮 **[Simulador MicroPython (Wokwi)](https://wokwi.com/projects/444705425947549697)** - Teste os sensores online
- 📖 **[Documentação Completa](DOCS_INDEX.md)** - Índice de 27 documentos
- ⚡ **[Início Rápido](QUICKSTART.md)** - Comece em 5 minutos
- 📥 **[Guia de Instalação](INSTALL.md)** - Instalação completa

---

**💧 AquaGuard - Monitorando a saúde dos nossos corpos d'água com tecnologia e inteligência! 🌊**

---

*Última atualização: Novembro 2025*
