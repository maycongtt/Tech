from PySide6.QtWidgets import QFormLayout, QLineEdit, QWidget, QComboBox,QMessageBox
from ui.componentes import botao


class PaginaNovaOS(QWidget):
    def __init__(self,db):
        super().__init__()
        self.db=db
        form = QFormLayout(self)
        self.cliente = QComboBox()
        self.equipamento = QLineEdit()
        self.defeito = QLineEdit()
        form.addRow("Cliente:", self.cliente)
        form.addRow("Equipamento",self.equipamento)
        form.addRow("Defeito:", self.defeito)
        # form.addRow(botao("Abrir OS", self.salvar))

      
    # def salvar(self):
    #     try:
    #         (self.db, self.nome.text(), self.telefone.text())
    #         self.nome.clear()
    #         self.telefone.clear()
    #         self.atualizar()
    #     except Exception as erro:
    #         QMessageBox.warning(self, "Atenção", str(erro))
            