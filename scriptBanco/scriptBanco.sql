
-- ============================================
-- COLETA HUB - BANCO DE DADOS POSTGRESQL
-- Compatível com Neon
-- ============================================

-- 1. TIPOS PERSONALIZADOS

DO $$
BEGIN
    CREATE TYPE tipo_figurinha AS ENUM ('TENHO', 'PRECISO');
EXCEPTION
    WHEN duplicate_object THEN NULL;
END $$;

DO $$
BEGIN
    CREATE TYPE status_troca AS ENUM (
        'PENDENTE',
        'ACEITA',
        'RECUSADA',
        'CONCLUIDA'
    );
EXCEPTION
    WHEN duplicate_object THEN NULL;
END $$;


-- 2. TABELA DE USUÁRIOS

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    bairro_referencia VARCHAR(100),
    escola_referencia VARCHAR(150),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- 3. TABELA DE ÁLBUNS

CREATE TABLE IF NOT EXISTS albuns (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    ano SMALLINT,
    descricao TEXT
);


-- 4. TABELA DE FIGURINHAS

CREATE TABLE IF NOT EXISTS figurinhas (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    album_id INTEGER NOT NULL,
    codigo VARCHAR(20) NOT NULL,
    descricao VARCHAR(255),

    CONSTRAINT uq_album_codigo
        UNIQUE (album_id, codigo),

    CONSTRAINT fk_figurinhas_album
        FOREIGN KEY (album_id)
        REFERENCES albuns(id)
);


-- 5. TABELA DE FIGURINHAS DOS USUÁRIOS

CREATE TABLE IF NOT EXISTS usuario_figurinhas (
    usuario_id INTEGER NOT NULL,
    figurinha_id INTEGER NOT NULL,
    tipo tipo_figurinha NOT NULL,
    quantidade INTEGER NOT NULL DEFAULT 1,

    PRIMARY KEY (usuario_id, figurinha_id, tipo),

    CONSTRAINT fk_uf_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id),

    CONSTRAINT fk_uf_figurinha
        FOREIGN KEY (figurinha_id)
        REFERENCES figurinhas(id)
);


-- 6. TABELA DE TROCAS

CREATE TABLE IF NOT EXISTS trocas (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    usuario_solicitante INTEGER NOT NULL,
    usuario_destino INTEGER NOT NULL,
    figurinha_id INTEGER NOT NULL,

    status status_troca NOT NULL DEFAULT 'PENDENTE',

    confirmacao_solicitante BOOLEAN NOT NULL DEFAULT FALSE,
    confirmacao_destino BOOLEAN NOT NULL DEFAULT FALSE,

    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_trocas_solicitante
        FOREIGN KEY (usuario_solicitante)
        REFERENCES usuarios(id),

    CONSTRAINT fk_trocas_destino
        FOREIGN KEY (usuario_destino)
        REFERENCES usuarios(id),

    CONSTRAINT fk_trocas_figurinha
        FOREIGN KEY (figurinha_id)
        REFERENCES figurinhas(id)
);

CREATE INDEX IF NOT EXISTS idx_trocas_solicitante
ON trocas (usuario_solicitante, status);

CREATE INDEX IF NOT EXISTS idx_trocas_destino
ON trocas (usuario_destino, status);


-- 7. TABELA DE MENSAGENS

CREATE TABLE IF NOT EXISTS mensagens (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    troca_id INTEGER NOT NULL,
    remetente_id INTEGER NOT NULL,
    conteudo TEXT NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_mensagens_troca
        FOREIGN KEY (troca_id)
        REFERENCES trocas(id),

    CONSTRAINT fk_mensagens_remetente
        FOREIGN KEY (remetente_id)
        REFERENCES usuarios(id)
);

CREATE INDEX IF NOT EXISTS idx_mensagens_troca
ON mensagens (troca_id, criado_em);


-- ============================================
-- 8. CONSULTAS PARA VERIFICAR AS TABELAS
-- ============================================

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;


-- ============================================
-- 9. ÁLBUM DE TESTE
-- ============================================

INSERT INTO albuns (nome, ano, descricao)
VALUES (
    'Album de Teste Coleta Hub',
    2026,
    'Album utilizado para testar o sistema Coleta Hub'
)
ON CONFLICT DO NOTHING;

SELECT * FROM albuns;


-- ============================================
-- 10. FIGURINHAS DE TESTE
-- ============================================

INSERT INTO figurinhas (album_id, codigo, descricao)
SELECT
    a.id,
    v.codigo,
    v.descricao
FROM albuns a
CROSS JOIN (
    VALUES
        ('001', 'Figurinha de teste 001'),
        ('002', 'Figurinha de teste 002'),
        ('003', 'Figurinha de teste 003'),
        ('004', 'Figurinha de teste 004'),
        ('005', 'Figurinha de teste 005'),
        ('006', 'Figurinha de teste 006'),
        ('007', 'Figurinha de teste 007'),
        ('008', 'Figurinha de teste 008'),
        ('009', 'Figurinha de teste 009'),
        ('010', 'Figurinha de teste 010')
) AS v(codigo, descricao)
WHERE a.nome = 'Album de Teste Coleta Hub'
ON CONFLICT (album_id, codigo) DO NOTHING;


-- ============================================
-- 11. CONFERÊNCIA FINAL
-- ============================================

SELECT * FROM albuns ORDER BY id;
SELECT * FROM figurinhas ORDER BY id;
SELECT * FROM usuarios;
SELECT * FROM usuario_figurinhas;
SELECT * FROM trocas;
SELECT * FROM mensagens;
