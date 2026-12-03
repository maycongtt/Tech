CREATE TABLE IF NOT EXISTS Clientes (
    idCliente INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    telefone VARCHAR(11), email VARCHAR(150), observacao TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS Equipamentos (
    idEquipamentos INT AUTO_INCREMENT PRIMARY KEY,
    idCliente INT NOT NULL,
    tipo ENUM('celular','notebook','impressora') NOT NULL,
    marca VARCHAR(45), modelo VARCHAR(45), numero_serie VARCHAR(45),
    UNIQUE (idCliente, idEquipamentos),
    FOREIGN KEY (idCliente) REFERENCES Clientes(idCliente)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS Usuarios (
    idUsuario INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    login VARCHAR(30) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    ativo BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS OrdemServico (
    idOrdemServico INT AUTO_INCREMENT PRIMARY KEY,
    idCliente INT NOT NULL, idEquipamento INT NOT NULL,
    defeito_relatado VARCHAR(255) NOT NULL, acessorios VARCHAR(255),
    status ENUM('recebido','em_diagnostico','aguardando_aprovacao','aguardando_peca','em_reparo','finalizado','cancelado') NOT NULL DEFAULT 'recebido',
    data_entrada DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_finalizacao DATETIME, aberta_por INT NOT NULL,
    FOREIGN KEY (idCliente) REFERENCES Clientes(idCliente),
    FOREIGN KEY (idCliente,idEquipamento) REFERENCES Equipamentos(idCliente,idEquipamentos),
    FOREIGN KEY (aberta_por) REFERENCES Usuarios(idUsuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS OS_Pecas (
    idOS_Pecas INT AUTO_INCREMENT PRIMARY KEY,
    idOrdemServico INT NOT NULL, descricao VARCHAR(50) NOT NULL,
    quantidade SMALLINT NOT NULL CHECK (quantidade > 0),
    valor_unitario DECIMAL(10,2) NOT NULL CHECK (valor_unitario >= 0),
    FOREIGN KEY (idOrdemServico) REFERENCES OrdemServico(idOrdemServico)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS OS_Historico_Status (
    idOS_Historico_Status INT AUTO_INCREMENT PRIMARY KEY,
    idOrdemServico INT NOT NULL,
    status_anterior ENUM('recebido','em_diagnostico','aguardando_aprovacao','aguardando_peca','em_reparo','finalizado','cancelado'),
    status_novo ENUM('recebido','em_diagnostico','aguardando_aprovacao','aguardando_peca','em_reparo','finalizado','cancelado') NOT NULL,
    idUsuario INT NOT NULL, observacao VARCHAR(255),
    registrado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (idOrdemServico) REFERENCES OrdemServico(idOrdemServico),
    FOREIGN KEY (idUsuario) REFERENCES Usuarios(idUsuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS Orcamento (
    idOrcamento INT AUTO_INCREMENT PRIMARY KEY,
    idOS INT NOT NULL, descricao VARCHAR(255) NOT NULL,
    valor_mao_obra DECIMAL(10,2) NOT NULL CHECK (valor_mao_obra >= 0),
    valor_pecas DECIMAL(10,2) NOT NULL CHECK (valor_pecas >= 0),
    situacao ENUM('pendente','aprovado','recusado') NOT NULL DEFAULT 'pendente',
    canal_resposta ENUM('whatsapp','email'), respondido_em DATETIME,
    aberto_por INT NOT NULL,
    FOREIGN KEY (idOS) REFERENCES OrdemServico(idOrdemServico),
    FOREIGN KEY (aberto_por) REFERENCES Usuarios(idUsuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;