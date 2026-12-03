from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QMessageBox, QInputDialog,
)
from servicos.ordens import listar_ordens, listar_historico, mudar_status, TRANSICOES
from ui.componentes import botao, tabela, preencher


class PaginaOrdens(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        self.busca = QLineEdit()
        self.busca.setPlaceholderText("Buscar por número, nome ou telefone")
        self.busca.textChanged.connect(self.atualizar)
        layout.addWidget(self.busca)
        self.tabela = tabela(["OS", "Cliente", "Equipamento", "Defeito",
                              "Status", "Orçamento (R$)", "Aprovação"])
        layout.addWidget(self.tabela)
        barra = QHBoxLayout()
        barra.addWidget(botao("Alterar status", self.alterar_status))
        barra.addWidget(botao("Ver histórico", self.ver_historico))
        layout.addLayout(barra)

    def atualizar(self):
        try:
            linhas = listar_ordens(self.db, self.busca.text())
            aprovacao = {None: "", 1: "Aprovado", 0: "Recusado"}
            preencher(self.tabela, [(*linha[:6], aprovacao[linha[6]]) for linha in linhas])
        except Exception as erro:
            QMessageBox.warning(self, "Atenção", str(erro))

    def selecionada(self):
        linha = self.tabela.currentRow()
        if linha < 0 or not self.tabela.selectedItems():
            raise ValueError("Selecione uma OS na tabela.")
        return int(self.tabela.item(linha, 0).text()), self.tabela.item(linha, 4).text()

    def alterar_status(self):
        try:
            numero, atual = self.selecionada()
            opcoes = TRANSICOES[atual]
            if not opcoes:
                raise ValueError("Esta OS já foi finalizada.")
            titulo = "Próximo status"
            if atual == "Aguardando aprovação":
                titulo = "Aprovou: reparo/peça. Recusou: finalizado."
            novo, ok = QInputDialog.getItem(self, "Alterar status", titulo, opcoes, 0, False)
            if not ok:
                return
            valor = None
            if novo == "Aguardando aprovação":
                valor, ok = QInputDialog.getDouble(
                    self, "Orçamento", "Valor total (R$):", 0, 0, 999999, 2)
                if not ok:
                    return
                valor = Decimal(str(valor))
            mudar_status(self.db, numero, atual, novo, valor)
            self.atualizar()
        except Exception as erro:
            QMessageBox.warning(self, "Atenção", str(erro))
            self.atualizar()

    def ver_historico(self):
        try:
            numero, _ = self.selecionada()
            linhas = listar_historico(self.db, numero)
            texto = "\n".join(f"{data:%d/%m/%Y %H:%M} - {status}" for data, status in linhas)
            QMessageBox.information(self, f"Histórico da OS {numero}", texto)
        except Exception as erro:
            QMessageBox.warning(self, "Atenção", str(erro))