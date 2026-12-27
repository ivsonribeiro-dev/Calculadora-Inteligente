'''Módulo responsável pela conexão, criação de tabelas, manipulaçao 
e operações no banco SQLite3.'''

import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv
from zoneinfo import ZoneInfo

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', '').strip()
USANDO_POSTGRES = bool(DATABASE_URL)

if USANDO_POSTGRES:
    import psycopg


# Define o caminho dinâmico do banco na pasta rais do projeto
PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
caminho_do_banco = os.path.join(PASTA_ATUAL, 'calculadorav2.db')


def conectar():
    '''Retorna conexão com PostgreSQL (Supabase) se DATABASE_URL existir ou SQLite3 local.'''
    if USANDO_POSTGRES:
        return psycopg.connect(DATABASE_URL)
    return sqlite3.connect(caminho_do_banco)


def _sql(query: str) -> str:
    """Converte placeholders '?' (SQLite) para '%s' (PostgreSQL) quando necessário."""
    return query.replace('?', '%s') if USANDO_POSTGRES else query


ID_AUTO = 'SERIAL PRIMARY KEY' if USANDO_POSTGRES else 'INTEGER PRIMARY KEY AUTOINCREMENT'


def inicializar_banco():
    '''Cria as tabelas necessárias caso ainda não existam e carrega o acumulador.'''
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS historico (
            device_id TEXT DEFAULT 'global',
            id {ID_AUTO},
            num1 TEXT,
            operacao TEXT,
            num2 TEXT,
            resultado DOUBLE PRECISION,
            data_hora TEXT
        )
    ''')

    cursor.execute (f'''
        CREATE TABLE IF NOT EXISTS historico_expressoes (
            device_id TEXT DEFAULT 'global',
            id {ID_AUTO},
            tipo TEXT,
            coef_a REAL,
            coef_b REAL,
            coef_c REAL,
            resultado TEXT,
            data_hora TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resultado_acumulado (
            id INTEGER PRIMARY KEY,
            acumulador REAL
        )
    ''')

    cursor.execute('SELECT acumulador FROM resultado_acumulado WHERE id = 1')
    resultado_banco = cursor.fetchone()
    if resultado_banco is None:
        cursor.execute('INSERT INTO resultado_acumulado (id, acumulador) VALUES (1, 0.0)')
        total_inicial = 0.0
    else:
        total_inicial = resultado_banco[0]

    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS historico_conversoes (
            device_id TEXT DEFAULT 'global',
            id {ID_AUTO},
            data_hora TEXT,
            origem TEXT,
            destino TEXT,
            cotacao REAL,
            valor_entrada REAL,
            valor_convertido REAL
        )
    ''')

    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS feedbacks (
            id {ID_AUTO},
            device_id TEXT DEFAULT 'global',
            tipo TEXT NOT NULL,
            estrelas INTEGER,
            mensagem TEXT,
            data_hora TEXT
        )
    ''')

    conn.commit()
    conn.close()
    return total_inicial

def agora_brasil() -> str:
    """Retorna data e hora atual no fuso horário de Brasília/Recife (UTC-3)."""
    return datetime.now(ZoneInfo('America/Sao_Paulo')).strftime('%d/%m/%Y %H:%M:%S')

# Operações Aritméticas


def salvar_operacao(num1, operacao, num2, resultado, device_id: str = 'global'):
    '''Registra uma operação básica no histórico com data e hora.'''
    agora = agora_brasil()
    conn = conectar()
    cursor = conn.cursor()

    resultado_real = float(resultado) if resultado is not None else None
    cursor.execute(_sql('''
        INSERT INTO historico (device_id, num1, operacao, num2, resultado, data_hora) 
        VALUES (?, ?, ?, ?, ?, ?)
    '''), (device_id, num1, operacao, num2, resultado_real, agora))
    conn.commit()
    conn.close()


def buscar_historico_aritmetico(device_id: str = 'global'):
    '''Retorna todos os registros do histórico de operações básicas.'''
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        _sql('SELECT num1, operacao, num2, resultado, data_hora FROM historico WHERE device_id = ?'),
        (device_id,),
    )
    linhas = cursor.fetchall()
    conn.close()
    return linhas


def limpar_historico_aritmetico(device_id: str = 'global'):
    """Apaga o histórico aritmético e zera o acumulador no banco."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(_sql('DELETE FROM historico WHERE device_id = ?'), (device_id,))
    cursor.execute('UPDATE resultado_acumulado SET acumulador = 0.0 WHERE id = 1')
    conn.commit()
    conn.close()


def atualizar_acumulador(novo_total):
    """Atualiza o valor do resultado acumulado no banco de dados."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(_sql('UPDATE resultado_acumulado SET acumulador = ? WHERE id = 1'), (novo_total,))
    conn.commit()
    conn.close()


# Operações de Expressões / Equações

def salvar_expressao(tipo, coef_a, coef_b, coef_c, resultado, device_id: str = 'global'):
    """Registra uma equação do 1° ou 2° grau no histórico separado."""
    agora = agora_brasil()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(_sql('''
        INSERT INTO historico_expressoes (device_id, tipo, coef_a, coef_b, coef_c, resultado, data_hora)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    '''), (device_id, tipo, coef_a, coef_b, coef_c, resultado, agora))
    conn.commit()
    conn.close()


def buscar_historico_expressoes(device_id: str = 'global'):
    """Retorna todos os registros do histórico de equações."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        _sql('SELECT tipo, coef_a, coef_b, coef_c, resultado, data_hora FROM historico_expressoes WHERE device_id = ?'),
        (device_id,),
    )
    linhas = cursor.fetchall()
    conn.close()
    return linhas


def limpar_historico_expressoes(device_id: str = 'global'):
    """Apaga todos os registros da tabela de equações."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(_sql('DELETE FROM historico_expressoes WHERE device_id = ?'), (device_id,))
    conn.commit()
    conn.close()


# Conversão de Moedas

def salvar_conversao(origem, destino, cotacao, valor_entrada, valor_convertido, device_id: str = 'global'):
    """Registra uma conversão de moeda e sua cotação no histórico."""
    agora = agora_brasil()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(_sql('''
        INSERT INTO historico_conversoes (device_id, data_hora, origem, destino, cotacao, valor_entrada, valor_convertido)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    '''), (device_id, agora, origem, destino, cotacao, valor_entrada, valor_convertido))
    conn.commit()
    conn.close()


def buscar_historico_conversoes(device_id: str = 'global'):
    """Retorna todas as conversões salvas da mais recente para a mais antiga."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        _sql('''
            SELECT data_hora, origem, destino, cotacao, valor_entrada, valor_convertido 
            FROM historico_conversoes 
            WHERE device_id = ?
            ORDER BY id DESC
        '''),
        (device_id,),
    )
    registros = cursor.fetchall()
    conn.close()
    return registros


def limpar_historico_conversoes(device_id: str = 'global'):
    """Apaga todos os registros da tabela historico_conversoes."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(_sql('DELETE FROM historico_conversoes WHERE device_id = ?'), (device_id,))
    conn.commit()
    conn.close()


# Limpar todos os históricos

def limpar_todos_historicos(device_id: str = 'global'):
    """Apaga todos os registros das três tabelas de histórico em uma única transação."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(_sql('DELETE FROM historico WHERE device_id = ?'), (device_id,))
    cursor.execute(_sql('DELETE FROM historico_expressoes WHERE device_id = ?'), (device_id,))
    cursor.execute(_sql('DELETE FROM historico_conversoes WHERE device_id = ?'), (device_id,))
    conn.commit()
    conn.close()


# Feedbacks e reportes

def salvar_feedback(tipo: str, estrelas: int | None, mensagem: str, device_id: str = 'global'):
    """Grava avaliações, dicas ou reportes de bug no banco."""
    agora = agora_brasil()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        _sql('''
            INSERT INTO feedbacks (device_id, tipo, estrelas, mensagem, data_hora)
            VALUES (?, ?, ?, ?, ?)
        '''),
        (device_id, tipo, estrelas, mensagem, agora),
    )
    conn.commit()
    conn.close()
