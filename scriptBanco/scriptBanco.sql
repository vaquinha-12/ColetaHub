
-- =====================================================
-- COLETA HUB
-- Script completo de criação do banco de dados
-- =====================================================

CREATE DATABASE IF NOT EXISTS coleta_hub
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE coleta_hub;


-- =====================================================
-- 1. TABELA DE USUÁRIOS
-- =====================================================

CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    bairro_referencia VARCHAR(100),
    escola_referencia VARCHAR(150),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- =====================================================
-- 2. TABELA DE ÁLBUNS
-- =====================================================

CREATE TABLE IF NOT EXISTS albuns (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    ano INT,
    descricao TEXT,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- =====================================================
-- 3. TABELA DE FIGURINHAS
-- =====================================================

CREATE TABLE IF NOT EXISTS figurinhas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    album_id INT NOT NULL,
    codigo VARCHAR(30) NOT NULL,
    descricao VARCHAR(255),

    CONSTRAINT fk_figurinhas_album
        FOREIGN KEY (album_id)
        REFERENCES albuns(id)
        ON DELETE CASCADE,

    UNIQUE KEY uk_album_codigo (album_id, codigo)
) ENGINE=InnoDB;


-- =====================================================
-- 4. TABELA DE FIGURINHAS DOS USUÁRIOS
-- TENHO / PRECISO
-- =====================================================

CREATE TABLE IF NOT EXISTS usuario_figurinhas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    figurinha_id INT NOT NULL,

    tipo ENUM('TENHO', 'PRECISO') NOT NULL,

    quantidade INT NOT NULL DEFAULT 1,

    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_usuario_figurinhas_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_usuario_figurinhas_figurinha
        FOREIGN KEY (figurinha_id)
        REFERENCES figurinhas(id)
        ON DELETE CASCADE,

    UNIQUE KEY uk_usuario_figurinha_tipo
        (usuario_id, figurinha_id, tipo)
) ENGINE=InnoDB;


-- =====================================================
-- 5. TABELA DE TROCAS
-- =====================================================

CREATE TABLE IF NOT EXISTS trocas (
    id INT AUTO_INCREMENT PRIMARY KEY,

    usuario_solicitante INT NOT NULL,
    usuario_destino INT NOT NULL,
    figurinha_id INT NOT NULL,

    status ENUM(
        'PENDENTE',
        'ACEITA',
        'RECUSADA',
        'CONCLUIDA'
    ) NOT NULL DEFAULT 'PENDENTE',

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
) ENGINE=InnoDB;


-- =====================================================
-- 6. TABELA DE MENSAGENS
-- =====================================================

CREATE TABLE IF NOT EXISTS mensagens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    troca_id INT NOT NULL,
    remetente_id INT NOT NULL,
    conteudo TEXT NOT NULL,

    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_mensagens_troca
        FOREIGN KEY (troca_id)
        REFERENCES trocas(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_mensagens_remetente
        FOREIGN KEY (remetente_id)
        REFERENCES usuarios(id)
) ENGINE=InnoDB;


-- =====================================================
-- 7. ÁLBUM DE TESTE
-- =====================================================

INSERT INTO albuns (nome, ano, descricao)
SELECT
    'Álbum de Teste Coleta Hub',
    2026,
    'Álbum utilizado para testar o sistema.'
WHERE NOT EXISTS (
    SELECT 1
    FROM albuns
    WHERE nome = 'Álbum de Teste Coleta Hub'
);


-- =====================================================
-- 8. FIGURINHAS DE TESTE
-- =====================================================

SET @album_id = (
    SELECT id
    FROM albuns
    WHERE nome = 'Álbum de Teste Coleta Hub'
    LIMIT 1
);

INSERT INTO figurinhas (album_id, codigo, descricao)
SELECT @album_id, numeros.codigo,
       CONCAT('Figurinha número ', numeros.codigo)
FROM (
    SELECT '001' AS codigo UNION ALL
    SELECT '002' UNION ALL
    SELECT '003' UNION ALL
    SELECT '004' UNION ALL
    SELECT '005' UNION ALL
    SELECT '006' UNION ALL
    SELECT '007' UNION ALL
    SELECT '008' UNION ALL
    SELECT '009' UNION ALL
    SELECT '010'
) AS numeros
WHERE NOT EXISTS (
    SELECT 1
    FROM figurinhas f
    WHERE f.album_id = @album_id
      AND f.codigo = numeros.codigo
);


-- =====================================================
-- 9. CONFERÊNCIA
-- =====================================================

SELECT * FROM usuarios;
SELECT * FROM albuns;
SELECT * FROM figurinhas;
SELECT * FROM usuario_figurinhas;
SELECT * FROM trocas;
SELECT * FROM mensagens;
