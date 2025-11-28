-- ==============================================================================
-- MIGRATION: Criar tabela ranking_saneamento
-- ==============================================================================
-- Descrição: Tabela para armazenar dados do Ranking de Saneamento Básico no Brasil
-- Dados: 100 cidades × 5 anos (2021-2025) × 24 indicadores
-- ==============================================================================

-- Drop table if exists (development only)
-- DROP TABLE IF EXISTS ranking_saneamento;

CREATE TABLE IF NOT EXISTS ranking_saneamento (
    -- ====================
    -- Chave Primária
    -- ====================
    id INT AUTO_INCREMENT PRIMARY KEY,

    -- ====================
    -- Identificação
    -- ====================
    municipio VARCHAR(100) NOT NULL COMMENT 'Nome do município',
    uf CHAR(2) NOT NULL COMMENT 'Unidade Federativa (estado)',
    ano INT NOT NULL COMMENT 'Ano de referência dos dados',

    -- ====================
    -- Rankings
    -- ====================
    ranking_geral INT COMMENT 'Posição no ranking geral',
    ranking_anterior INT COMMENT 'Posição no ranking do ano anterior',
    variacao_ranking INT COMMENT 'Variação na posição (negativo = subiu, positivo = caiu)',

    -- ====================
    -- Prestadores
    -- ====================
    prestador_agua VARCHAR(100) COMMENT 'Empresa/órgão que fornece água',
    prestador_esgoto VARCHAR(100) COMMENT 'Empresa/órgão que trata esgoto',

    -- ====================
    -- População
    -- ====================
    populacao_total INT COMMENT 'População total (IBGE)',

    -- ====================
    -- Indicadores de Água (10 indicadores)
    -- ====================
    ITA DECIMAL(5,2) COMMENT 'Índice de Tratamento de Água (%)',
    IUA DECIMAL(5,2) COMMENT 'Índice de Uso de Água (%)',
    ICA DECIMAL(5,2) COMMENT 'Índice de Cobertura de Água (%)',
    IQA DECIMAL(5,2) COMMENT 'Índice de Qualidade da Água (%)',
    IAT DECIMAL(5,2) COMMENT 'Índice de Atendimento Total - Água (%)',
    IHI DECIMAL(5,2) COMMENT 'Índice de Hidrometração (%)',
    ITH DECIMAL(5,2) COMMENT 'Índice de Tratamento Hidrometrado (%)',
    IPA DECIMAL(5,2) COMMENT 'Índice de Perdas de Água (%)',
    IPD DECIMAL(5,2) COMMENT 'Índice de Perdas de Distribuição (%)',
    IPL DECIMAL(8,2) COMMENT 'Índice de Perdas Lineares (L/lig./dia)',

    -- ====================
    -- Indicadores de Esgoto (10 indicadores)
    -- ====================
    ITE DECIMAL(5,2) COMMENT 'Índice de Tratamento de Esgoto (%)',
    IUE DECIMAL(5,2) COMMENT 'Índice de Uso de Esgoto (%)',
    ICE DECIMAL(5,2) COMMENT 'Índice de Coleta de Esgoto (%)',
    ITR DECIMAL(5,2) COMMENT 'Índice de Tratamento com Reuso (%)',
    IET DECIMAL(5,2) COMMENT 'Índice de Eficiência do Tratamento (%)',
    ICO DECIMAL(5,2) COMMENT 'Índice de Cobertura de Esgoto (%)',
    IAE DECIMAL(5,2) COMMENT 'Índice de Atendimento de Esgoto (%)',
    ILI DECIMAL(5,2) COMMENT 'Índice de Ligações Irregulares (%)',
    IPE DECIMAL(5,2) COMMENT 'Índice de Perdas de Esgoto (%)',
    IEF DECIMAL(5,2) COMMENT 'Índice de Efluentes (%)',

    -- ====================
    -- Indicadores Gerais (4 indicadores)
    -- ====================
    IITH DECIMAL(10,2) COMMENT 'Índice de Investimento Total por Habitante (R$)',
    IIPH DECIMAL(10,2) COMMENT 'Índice de Investimento per Capita (R$)',
    IPF DECIMAL(5,2) COMMENT 'Índice de Perdas de Faturamento (%)',
    ISA DECIMAL(5,2) COMMENT 'Índice de Satisfação do Atendimento (%)',

    -- ====================
    -- Notas e Totais
    -- ====================
    nota_total DECIMAL(5,2) COMMENT 'Nota final do ranking (0-10)',

    -- ====================
    -- Metadados
    -- ====================
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Data de criação do registro',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Data da última atualização',

    -- ====================
    -- Índices para Performance
    -- ====================
    INDEX idx_municipio (municipio),
    INDEX idx_uf (uf),
    INDEX idx_ano (ano),
    INDEX idx_municipio_ano (municipio, ano),
    INDEX idx_uf_ano (uf, ano),
    INDEX idx_ranking_geral (ranking_geral),
    INDEX idx_nota_total (nota_total),

    -- Indicadores principais (para queries de correlação)
    INDEX idx_ita (ITA),
    INDEX idx_ite (ITE),
    INDEX idx_iue (IUE),
    INDEX idx_itr (ITR),

    -- ====================
    -- Constraints
    -- ====================
    UNIQUE KEY unique_municipio_ano (municipio, uf, ano),
    CHECK (ano BETWEEN 2021 AND 2030),
    CHECK (ranking_geral > 0 AND ranking_geral <= 100),
    CHECK (nota_total >= 0 AND nota_total <= 10)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Ranking de Saneamento Básico no Brasil (2021-2025)';

-- ==============================================================================
-- Criar view para facilitar queries comuns
-- ==============================================================================

CREATE OR REPLACE VIEW vw_ranking_latest AS
SELECT
    r.*
FROM ranking_saneamento r
INNER JOIN (
    SELECT municipio, uf, MAX(ano) as max_ano
    FROM ranking_saneamento
    GROUP BY municipio, uf
) latest ON r.municipio = latest.municipio
    AND r.uf = latest.uf
    AND r.ano = latest.max_ano
ORDER BY r.ranking_geral;

-- ==============================================================================
-- Criar view para top 10 cidades
-- ==============================================================================

CREATE OR REPLACE VIEW vw_ranking_top10 AS
SELECT *
FROM vw_ranking_latest
WHERE ranking_geral <= 10
ORDER BY ranking_geral;

-- ==============================================================================
-- Criar view para estatísticas por estado
-- ==============================================================================

CREATE OR REPLACE VIEW vw_stats_por_estado AS
SELECT
    uf,
    ano,
    COUNT(*) as total_cidades,
    AVG(ITA) as ita_medio,
    AVG(ITE) as ite_medio,
    AVG(IUE) as iue_medio,
    AVG(ITR) as itr_medio,
    AVG(nota_total) as nota_media,
    MIN(ranking_geral) as melhor_ranking,
    MAX(ranking_geral) as pior_ranking
FROM ranking_saneamento
GROUP BY uf, ano
ORDER BY uf, ano;

-- ==============================================================================
-- Inserir dados de exemplo (Top 10 do ranking 2025)
-- ==============================================================================

INSERT INTO ranking_saneamento
(municipio, uf, ano, ranking_geral, ITA, IUA, ITE, IUE, ITR, nota_total)
VALUES
('Campinas', 'SP', 2025, 1, 99.69, 99.84, 95.89, 96.42, 83.94, 10.00),
('Limeira', 'SP', 2025, 2, 98.51, 100.00, 96.05, 99.01, 98.48, 9.98),
('Niterói', 'RJ', 2025, 3, 100.00, 100.00, 95.60, 95.60, 100.00, 9.79),
('São José do Rio Preto', 'SP', 2025, 4, 93.93, 100.00, 93.93, 100.00, 95.62, 9.79),
('Franca', 'SP', 2025, 5, 98.18, 99.93, 97.65, 99.40, 96.71, 9.70),
('Aparecida de Goiânia', 'GO', 2025, 6, 96.98, 97.08, 86.76, 86.84, 93.97, 9.61),
('Goiânia', 'GO', 2025, 7, 99.62, 100.00, 99.62, 100.00, 75.10, 9.60),
('Santos', 'SP', 2025, 8, 98.87, 98.94, 97.88, 97.95, 81.88, 9.51),
('Uberaba', 'MG', 2025, 9, 100.00, 100.00, 99.16, 99.50, 84.20, 9.51),
('Foz do Iguaçu', 'PR', 2025, 10, 99.31, 100.00, 90.66, 91.36, 84.60, 9.48)
ON DUPLICATE KEY UPDATE
    ITA = VALUES(ITA),
    IUA = VALUES(IUA),
    ITE = VALUES(ITE),
    IUE = VALUES(IUE),
    ITR = VALUES(ITR),
    nota_total = VALUES(nota_total);

-- ==============================================================================
-- Verificação
-- ==============================================================================

-- Ver top 10
SELECT
    ranking_geral,
    municipio,
    uf,
    ITA,
    ITE,
    nota_total
FROM ranking_saneamento
WHERE ano = 2025
ORDER BY ranking_geral
LIMIT 10;

-- Estatísticas gerais
SELECT
    COUNT(*) as total_registros,
    COUNT(DISTINCT municipio) as total_cidades,
    COUNT(DISTINCT ano) as total_anos,
    MIN(ano) as ano_inicio,
    MAX(ano) as ano_fim
FROM ranking_saneamento;

-- ==============================================================================
-- FIM DA MIGRATION
-- ==============================================================================
