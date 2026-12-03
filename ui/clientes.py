from PySide6.QtWidgets import QFormLayout, QLineEdit, QVBoxLayout, QWidget, QMessageBox
from ui.componentes import botao, tabela, preencher
from servicos.clientes import listar_clientes, cadastrar_cliente


class PaginaClientes(QWidget):
    def __init__(self,db):
        super().__init__()
        self.formatacao = ["#ff000f", "#ffffff",18,5]
        self.db=db
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.nome = QLineEdit()
        self.telefone = QLineEdit()
        form.addRow("Nome:", self.nome)
        form.addRow("Telefone com DDD",self.telefone)
        form.addRow(botao("Salvar cliente", self.salvar,self.formatacao))
        layout.addLayout(form)
        self.tabela = tabela(["ID", "Nome" , "Telefone"])
        layout.addWidget(self.tabela)
        

    def atualizar(self):
        try:
            preencher(self.tabela, listar_clientes(self.db))
        except Exception as erro:
            QMessageBox.warning(self,"Atencao", str(erro))
    
    def salvar(self):
        try:
            cadastrar_cliente(self.db, self.nome.text(), self.telefone.text())
            self.nome.clear()
            self.telefone.clear()
            self.atualizar()
        except Exception as erro:
            QMessageBox.warning(self, "Atenção", str(erro))
            