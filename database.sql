CREATE DATABASE IF NOT EXISTS gestao_veiculos
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE gestao_veiculos;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS logs_sistema;
DROP TABLE IF EXISTS movimentos_financeiros;
DROP TABLE IF EXISTS itens_venda;
DROP TABLE IF EXISTS vendas;
DROP TABLE IF EXISTS veiculos;
DROP TABLE IF EXISTS categorias;
DROP TABLE IF EXISTS marcas;
DROP TABLE IF EXISTS funcionarios;
DROP TABLE IF EXISTS clientes;
DROP TABLE IF EXISTS usuarios;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    usuario VARCHAR(60) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    perfil ENUM('ADMIN', 'GERENTE', 'VENDEDOR') NOT NULL DEFAULT 'VENDEDOR',
    ativo TINYINT(1) NOT NULL DEFAULT 1,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE clientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    cpf VARCHAR(20) NOT NULL UNIQUE,
    telefone VARCHAR(30),
    email VARCHAR(120),
    endereco VARCHAR(255),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE funcionarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    cargo VARCHAR(80) NOT NULL,
    cpf VARCHAR(20) NOT NULL UNIQUE,
    telefone VARCHAR(30),
    email VARCHAR(120),
    comissao_percentual DECIMAL(5,2) NOT NULL DEFAULT 0,
    ativo TINYINT(1) NOT NULL DEFAULT 1,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_comissao CHECK (comissao_percentual >= 0 AND comissao_percentual <= 100)
);

CREATE TABLE marcas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(80) NOT NULL UNIQUE,
    origem VARCHAR(80),
    ativo TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE categorias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(80) NOT NULL UNIQUE,
    descricao VARCHAR(255),
    ativo TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE veiculos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    marca_id INT NOT NULL,
    categoria_id INT NOT NULL,
    modelo VARCHAR(100) NOT NULL,
    ano INT NOT NULL,
    placa VARCHAR(20) NOT NULL UNIQUE,
    cor VARCHAR(40),
    codigo_fipe VARCHAR(20),
    preco_compra DECIMAL(12,2) NOT NULL DEFAULT 0,
    preco_venda DECIMAL(12,2) NOT NULL,
    estoque INT NOT NULL DEFAULT 1,
    status ENUM('DISPONIVEL', 'VENDIDO', 'INATIVO') NOT NULL DEFAULT 'DISPONIVEL',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_veiculos_marcas FOREIGN KEY (marca_id) REFERENCES marcas(id),
    CONSTRAINT fk_veiculos_categorias FOREIGN KEY (categoria_id) REFERENCES categorias(id),
    CONSTRAINT chk_veiculo_preco_compra CHECK (preco_compra >= 0),
    CONSTRAINT chk_veiculo_preco_venda CHECK (preco_venda > 0),
    CONSTRAINT chk_veiculo_estoque CHECK (estoque >= 0)
);

CREATE TABLE vendas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT NOT NULL,
    funcionario_id INT NOT NULL,
    usuario_id INT NULL,
    data_venda DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total DECIMAL(12,2) NOT NULL DEFAULT 0,
    desconto DECIMAL(12,2) NOT NULL DEFAULT 0,
    forma_pagamento ENUM('DINHEIRO', 'PIX', 'CARTAO', 'FINANCIAMENTO') NOT NULL,
    status ENUM('FINALIZADA', 'CANCELADA') NOT NULL DEFAULT 'FINALIZADA',
    observacao VARCHAR(255),
    CONSTRAINT fk_vendas_clientes FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    CONSTRAINT fk_vendas_funcionarios FOREIGN KEY (funcionario_id) REFERENCES funcionarios(id),
    CONSTRAINT fk_vendas_usuarios FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
    CONSTRAINT chk_venda_total CHECK (total >= 0),
    CONSTRAINT chk_venda_desconto CHECK (desconto >= 0)
);

CREATE TABLE itens_venda (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venda_id INT NOT NULL,
    veiculo_id INT NOT NULL,
    quantidade INT NOT NULL,
    preco_unitario DECIMAL(12,2) NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL,
    CONSTRAINT fk_itens_venda_vendas FOREIGN KEY (venda_id) REFERENCES vendas(id) ON DELETE CASCADE,
    CONSTRAINT fk_itens_venda_veiculos FOREIGN KEY (veiculo_id) REFERENCES veiculos(id),
    CONSTRAINT chk_item_quantidade CHECK (quantidade > 0),
    CONSTRAINT chk_item_preco CHECK (preco_unitario > 0),
    CONSTRAINT chk_item_subtotal CHECK (subtotal >= 0)
);

CREATE TABLE movimentos_financeiros (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venda_id INT NULL,
    tipo ENUM('ENTRADA', 'SAIDA') NOT NULL,
    descricao VARCHAR(180) NOT NULL,
    valor DECIMAL(12,2) NOT NULL,
    data_movimento DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    categoria VARCHAR(80) NOT NULL DEFAULT 'Venda',
    CONSTRAINT fk_movimentos_vendas FOREIGN KEY (venda_id) REFERENCES vendas(id) ON DELETE SET NULL,
    CONSTRAINT chk_movimento_valor CHECK (valor > 0)
);

CREATE TABLE logs_sistema (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NULL,
    acao VARCHAR(120) NOT NULL,
    detalhes TEXT,
    data_log DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_logs_usuarios FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

INSERT INTO usuarios (nome, usuario, senha_hash, perfil, ativo) VALUES
('Administrador', 'admin', 'pbkdf2_sha256$260000$972cbb3d6285e97805ffda8a$bf6ad55fa204242598b0a03cd5e0afcaae48661745df15d7f2cbe589481343b0', 'ADMIN', 1);
-- Senha inicial do usuário admin: admin123

INSERT INTO clientes (nome, cpf, telefone, email, endereco) VALUES
('Maria Silva', '11122233344', '(91) 90000-0001', 'maria@email.com', 'Belém - PA'),
('João Souza', '55566677788', '(91) 90000-0002', 'joao@email.com', 'Ananindeua - PA');

INSERT INTO funcionarios (nome, cargo, cpf, telefone, email, comissao_percentual, ativo) VALUES
('Carlos Lima', 'Vendedor', '99988877766', '(91) 90000-0003', 'carlos@email.com', 2.5, 1),
('Silvia Barros', 'Gerente', '22233344455', '(91) 90000-0004', 'silvia@email.com', 3.0, 1);

INSERT INTO marcas (nome, origem, ativo) VALUES
('Toyota', 'Japão', 1),
('Honda', 'Japão', 1),
('Fiat', 'Itália', 1),
('Volkswagen', 'Alemanha', 1);

INSERT INTO categorias (nome, descricao, ativo) VALUES
('Sedan', 'Veículo com porta-malas separado', 1),
('Hatch', 'Veículo compacto com porta traseira', 1),
('SUV', 'Veículo utilitário esportivo', 1),
('Picape', 'Veículo com caçamba', 1);

INSERT INTO veiculos (marca_id, categoria_id, modelo, ano, placa, cor, codigo_fipe, preco_compra, preco_venda, estoque, status) VALUES
(1, 1, 'Corolla', 2023, 'ABC1D23', 'Prata', '002178-4', 125000.00, 145000.00, 2, 'DISPONIVEL'),
(2, 1, 'Civic', 2022, 'EFG4H56', 'Preto', '014085-6', 118000.00, 138000.00, 1, 'DISPONIVEL'),
(3, 2, 'Argo', 2024, 'IJK7L89', 'Branco', NULL, 70000.00, 85000.00, 3, 'DISPONIVEL');
