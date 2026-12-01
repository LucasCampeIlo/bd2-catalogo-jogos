-- =====================================================================
-- Catálogo de Jogos - Banco de Dados II
-- Banco relacional: PostgreSQL
-- 3 tabelas relacionadas: generos, plataformas e jogos (com 2 chaves estrangeiras)
-- No Docker este script roda sozinho na primeira vez que o container sobe.
-- =====================================================================

CREATE TABLE IF NOT EXISTS generos (
    id   SERIAL      PRIMARY KEY,
    nome VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS plataformas (
    id         SERIAL      PRIMARY KEY,
    nome       VARCHAR(40) NOT NULL UNIQUE,
    fabricante VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS jogos (
    id             SERIAL       PRIMARY KEY,
    nome           VARCHAR(100) NOT NULL,
    ano_lancamento INTEGER      NOT NULL CHECK (ano_lancamento BETWEEN 1950 AND 2100),
    preco          NUMERIC(8,2) NOT NULL CHECK (preco >= 0),
    genero_id      INTEGER      NOT NULL REFERENCES generos (id)     ON DELETE RESTRICT,
    plataforma_id  INTEGER      NOT NULL REFERENCES plataformas (id) ON DELETE RESTRICT
);

-- ---------------------------------------------------------------------
-- Dados de exemplo (só entram se as tabelas estiverem vazias)
-- ---------------------------------------------------------------------
INSERT INTO generos (nome)
SELECT nome FROM (VALUES ('RPG'), ('Aventura'), ('Ação'), ('Plataforma'), ('Roguelike'),
                         ('Simulação'), ('Puzzle'), ('Corrida'), ('Esporte'), ('Tiro')) AS g(nome)
WHERE NOT EXISTS (SELECT 1 FROM generos);

INSERT INTO plataformas (nome, fabricante)
SELECT nome, fabricante FROM (VALUES ('PC', 'Diversos'), ('PlayStation', 'Sony'),
                                     ('Xbox', 'Microsoft'), ('Nintendo Switch', 'Nintendo')) AS p(nome, fabricante)
WHERE NOT EXISTS (SELECT 1 FROM plataformas);

-- genero_id: 1 RPG, 2 Aventura, 3 Ação, 4 Plataforma, 5 Roguelike, 6 Simulação, 7 Puzzle, 8 Corrida, 9 Esporte, 10 Tiro
-- plataforma_id: 1 PC, 2 PlayStation, 3 Xbox, 4 Nintendo Switch
INSERT INTO jogos (nome, ano_lancamento, preco, genero_id, plataforma_id)
SELECT * FROM (VALUES
    ('The Witcher 3: Wild Hunt',  2015,  79.99, 1, 1),
    ('Elden Ring',                2022, 249.90, 1, 2),
    ('Baldur''s Gate 3',          2023, 199.99, 1, 1),
    ('Disco Elysium',             2019,  73.99, 1, 1),
    ('Cyberpunk 2077',            2020, 199.90, 1, 1),
    ('Undertale',                 2015,  19.99, 1, 1),
    ('Red Dead Redemption 2',     2018, 299.90, 2, 2),
    ('Terraria',                  2011,  19.99, 2, 1),
    ('Grand Theft Auto V',        2013,  99.90, 3, 2),
    ('God of War',                2018, 199.90, 3, 2),
    ('Sekiro: Shadows Die Twice', 2019, 274.00, 3, 3),
    ('Dark Souls III',            2016, 159.90, 3, 2),
    ('Hollow Knight',             2017,  46.99, 4, 4),
    ('Celeste',                   2018,  36.99, 4, 4),
    ('Cuphead',                   2017,  36.99, 4, 3),
    ('Hades',                     2020,  73.99, 5, 4),
    ('Stardew Valley',            2016,  24.99, 6, 1),
    ('Portal 2',                  2011,  32.99, 7, 1),
    ('Forza Horizon 5',           2021, 249.00, 8, 3),
    ('Rocket League',             2015,   0.00, 9, 1),
    ('Counter-Strike 2',          2023,   0.00, 10, 1)
) AS j(nome, ano_lancamento, preco, genero_id, plataforma_id)
WHERE NOT EXISTS (SELECT 1 FROM jogos);
