from banco import consultar, executar


def listar_clientes(db):
    return consultar(db, "select idCliente, nome, telefone from clientes order by nome")

def cadastrar_cliente(db, nome, telefone):
    telefone = "".join(c for c in telefone if c in "0123456789")
    
    if len(nome.strip()) < 3 or len(telefone) not in (10, 11):
        raise ValueError("Informe nome e telefone com DDD.")
    
    if len(nome.strip()) > 120:
        raise ValueError("O nome deve ter até 120 caracteres.")
    
    return executar(db, "INSERT INTO clientes (nome, telefone) VALUES (%s, %s)",
                    (nome.strip(), telefone))