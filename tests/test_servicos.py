"""Testes locais das regras, com SQLite adaptado. Não substituem testes MySQL."""
import sqlite3
import unittest
from decimal import Decimal

from servicos.clientes import cadastrar_cliente, listar_clientes
from servicos.ordens import abrir_os, listar_ordens, listar_historico, mudar_status


class Cursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, sql, dados):
        sql = sql.replace("%s", "?").replace(" FOR UPDATE", "")
        self.cursor.execute(sql, tuple(str(v) if isinstance(v, Decimal) else v for v in dados))

    def fetchall(self):
        return self.cursor.fetchall()

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

    def close(self):
        self.cursor.close()


class BancoTeste:
    def __init__(self):
        self.conn = sqlite3.connect(":memory:", isolation_level=None)
        self.conn.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE cliente (id INTEGER PRIMARY KEY, nome TEXT, telefone TEXT);
            CREATE TABLE ordem_servico (id INTEGER PRIMARY KEY, cliente_id INT REFERENCES cliente(id),
                equipamento TEXT, defeito TEXT, status TEXT DEFAULT 'Recebido',
                orcamento NUMERIC, aprovado BOOLEAN);
            CREATE TABLE historico (id INTEGER PRIMARY KEY, os_id INT REFERENCES ordem_servico(id),
                status TEXT, data TEXT DEFAULT CURRENT_TIMESTAMP);
        """)

    def cursor(self):
        return Cursor(self.conn.cursor())

    def begin(self):
        self.conn.execute("BEGIN")

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()


class TestServicos(unittest.TestCase):
    def setUp(self):
        self.db = BancoTeste()
        self.addCleanup(self.db.conn.close)
        self.cliente = cadastrar_cliente(self.db, "Maria Silva", "(86) 99999-0000")
        self.os = abrir_os(self.db, self.cliente, "Notebook", "Não liga")

    def avancar_orcamento(self):
        mudar_status(self.db, self.os, "Recebido", "Em diagnóstico")
        mudar_status(self.db, self.os, "Em diagnóstico", "Aguardando aprovação", Decimal("150.00"))

    def test_clientes_e_busca(self):
        self.assertEqual(listar_clientes(self.db), [(self.cliente, "Maria Silva", "86999990000")])
        for termo in ("Maria", "8699999", str(self.os)):
            self.assertEqual(listar_ordens(self.db, termo)[0][0], self.os)
        self.assertEqual(listar_ordens(self.db, "inexistente"), [])

    def test_aprovacao_e_historico(self):
        self.avancar_orcamento()
        mudar_status(self.db, self.os, "Aguardando aprovação", "Aguardando peça")
        mudar_status(self.db, self.os, "Aguardando peça", "Em reparo")
        mudar_status(self.db, self.os, "Em reparo", "Finalizado")
        self.assertEqual(listar_ordens(self.db)[0][4:], ("Finalizado", 150, 1))
        self.assertEqual(len(listar_historico(self.db, self.os)), 6)

    def test_recusa(self):
        self.avancar_orcamento()
        mudar_status(self.db, self.os, "Aguardando aprovação", "Finalizado")
        self.assertEqual(listar_ordens(self.db)[0][4:], ("Finalizado", 150, 0))

    def test_validacoes(self):
        with self.assertRaises(ValueError):
            cadastrar_cliente(self.db, "A", "123")
        with self.assertRaises(ValueError):
            abrir_os(self.db, None, "Notebook", "Defeito")
        with self.assertRaises(ValueError):
            mudar_status(self.db, self.os, "Recebido", "Finalizado")
        mudar_status(self.db, self.os, "Recebido", "Em diagnóstico")
        with self.assertRaises(ValueError):
            mudar_status(self.db, self.os, "Em diagnóstico", "Aguardando aprovação", 0)
        with self.assertRaises(ValueError):
            mudar_status(self.db, self.os, "Recebido", "Em diagnóstico")
        self.assertEqual(listar_ordens(self.db)[0][4], "Em diagnóstico")
        self.assertEqual(len(listar_historico(self.db, self.os)), 2)

    def test_rollback(self):
        self.db.conn.execute("""CREATE TRIGGER falha BEFORE INSERT ON historico
            BEGIN SELECT RAISE(ABORT, 'falha simulada'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            abrir_os(self.db, self.cliente, "Outro", "Defeito")
        with self.assertRaises(sqlite3.IntegrityError):
            mudar_status(self.db, self.os, "Recebido", "Em diagnóstico")
        self.assertEqual(len(listar_ordens(self.db)), 1)
        self.assertEqual(listar_ordens(self.db)[0][4], "Recebido")
        self.assertEqual(len(listar_historico(self.db, self.os)), 1)


if __name__ == "__main__":
    unittest.main()