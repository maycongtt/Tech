from banco import consultar, executar, transacao

TRANSICOES = {
    "Recebido": ["Em diagnóstico"],
    "Em diagnóstico": ["Aguardando aprovação"],
    "Aguardando aprovação": ["Em reparo", "Aguardando peça", "Finalizado"],
    "Aguardando peça": ["Em reparo"],
    "Em reparo": ["Aguardando peça", "Finalizado"],
    "Finalizado": [],
}


def listar_ordens(db, busca=""):
    termo = f"%{busca.strip()}%"
    return consultar(db, """SELECT o.id, c.nome, o.equipamento, o.defeito,
        o.status, o.orcamento, o.aprovado
        FROM ordem_servico o JOIN cliente c ON c.id = o.cliente_id
        WHERE CAST(o.id AS CHAR) LIKE %s OR c.nome LIKE %s
        OR c.telefone LIKE %s ORDER BY o.id DESC""", (termo, termo, termo))


def listar_historico(db, numero):
    return consultar(db, """SELECT data, status FROM historico
        WHERE os_id = %s ORDER BY id""", (numero,))


def registrar_status(db, numero, status):
    executar(db, "INSERT INTO historico (os_id, status) VALUES (%s, %s)",
             (numero, status))


def abrir_os(db, cliente, equipamento, defeito):
    if not cliente or not equipamento.strip() or not defeito.strip():
        raise ValueError("Preencha cliente, equipamento e defeito.")
    if len(equipamento.strip()) > 120 or len(defeito.strip()) > 500:
        raise ValueError("Equipamento: até 120 caracteres; defeito: até 500.")
    with transacao(db):
        numero = executar(db, """INSERT INTO ordem_servico
            (cliente_id, equipamento, defeito) VALUES (%s, %s, %s)""",
            (cliente, equipamento.strip(), defeito.strip()))
        registrar_status(db, numero, "Recebido")
    return numero


def mudar_status(db, numero, atual_esperado, novo, valor=None):
    with transacao(db):
        linhas = consultar(db, """SELECT status, orcamento, aprovado
            FROM ordem_servico WHERE id = %s FOR UPDATE""", (numero,))
        if not linhas:
            raise ValueError("OS não encontrada.")
        atual, orcamento, aprovado = linhas[0]
        if atual != atual_esperado or novo not in TRANSICOES[atual]:
            raise ValueError("Mudança de status inválida.")
        if novo == "Aguardando aprovação":
            if valor is None or not 0 < valor <= 999999:
                raise ValueError("Informe um orçamento válido, maior que zero.")
            orcamento = valor
        if atual == "Aguardando aprovação":
            aprovado = novo != "Finalizado"
        executar(db, """UPDATE ordem_servico SET status=%s, orcamento=%s,
            aprovado=%s WHERE id=%s""", (novo, orcamento, aprovado, numero))
        registrar_status(db, numero, novo)