import os
from contextlib import closing, contextmanager



def conectar():
    import pymysql
    from dotenv import load_dotenv
    
    load_dotenv()
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database="techfix-os",
        charset="utf8mb4",
        autocommit=True
    )

def consultar(db, sql, dados=()):
    with closing(db.cursor()) as cursor:
        cursor.execute(sql, dados)
        return cursor.fetchall()

def executar(db, sql, dados=()):
    with closing(db.cursor()) as cursor:
        cursor.execute(sql, dados)
        return cursor.lastrowid

@contextmanager
def transacao():
    pass