from typing import Self

from PySide6.QtWidgets import QPushButton, QTableWidget,QHeaderView, QAbstractItemView, QTableWidgetItem

def botao(texto, acao, formatacao=[]):
    widget = QPushButton(texto)
    widget.clicked.connect(acao)
    

    # if cor == None:
    #     cor = "#cccccc"
    print(formatacao[0])


    widget.setStyleSheet(f"""
        background-color: {formatacao[0]};
        color: {formatacao[1]};
        font-size: {formatacao[2]}px;
        border-radius: {formatacao[3]}px;
    """)
        
    
    return widget

def tabela(colunas):
    widget = QTableWidget(0,len(colunas))
    widget.setHorizontalHeaderLabels(colunas)
    widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    widget.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    widget.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    widget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    return widget

def preencher(widget, linhas):
    widget.clearSelection()
    widget.setCurrentCell(-1,-1)
    widget.setRowCount(len(linhas))
    
    for i, linha in enumerate(linhas):
        for j, valor in enumerate(linha):
            widget.setItem(i,j, QTableWidgetItem("" if valor is None else str(valor)))