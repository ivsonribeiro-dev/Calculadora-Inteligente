"""API REST da Calculadora Inteligente."""

import os
import sys
from fastapi import FastAPI, HTTPException, Header, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from banco import inicializar_banco
from banco import (
    salvar_operacao,
    salvar_expressao,
    buscar_historico_aritmetico, 
    buscar_historico_expressoes, 
    buscar_historico_conversoes,
    limpar_historico_aritmetico,
    limpar_historico_expressoes,
    limpar_historico_conversoes,
    limpar_todos_historicos,
)
from funcoes import calcular_raiz, calcular_fatorial, primeiro_grau, bhaskara, converter_moeda_api
from utils import formatar_numero

inicializar_banco()

app = FastAPI(
    title='Calculadora Inteligente API',
    version='3.1.0',
)

PASTA_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
app.mount('/static', StaticFiles(directory=PASTA_STATIC), name='static')

@app.get('/', tags=['Interface'])
def pagina_inicial():
    return FileResponse(os.path.join(PASTA_STATIC, 'index.html'))

@app.get('/status', tags=['Status'])
def status_api():
    return {'status': 'online', 'versao': '3.1.0', 'docs': '/docs'}

@app.get('/calcular', tags=['Operações Básicas'])
def calcular_operacao(
    num1: float, 
    operacao: str, 
    num2: float,
    background_tasks: BackgroundTasks,
    x_device_id: str = Header(default='global'),
):
    if operacao == '+':
        resultado = num1 + num2
    elif operacao == '-':
        resultado = num1 - num2
    elif operacao == '*':
        resultado = num1 * num2
    elif operacao == '/':
        if num2 == 0:
            raise HTTPException(status_code=400, detail="Divisão por zero não é permitida")
        resultado = num1 / num2
    elif operacao == '%':
        if num2 == 0:
            raise HTTPException(status_code=400, detail="Módulo por zero não é permitido")
        resultado = num1 % num2
    else:
        raise HTTPException(status_code=400, detail="Use: +, -, *, / ou %")

    background_tasks.add_task(salvar_operacao, num1, operacao, num2, resultado, device_id=x_device_id)
    return {
        'conta': f'{formatar_numero(num1)} {operacao} {formatar_numero(num2)}',
        'resultado': resultado,
        'resultado_formatado': formatar_numero(resultado),
    }

@app.get('/avancado/raiz', tags=['Operações Avançadas'])
def rota_raiz(
    numero: float,
    background_tasks: BackgroundTasks,
    rotulo: str | None = None,
    x_device_id: str = Header(default='global'),
):
    try:
        resultado = calcular_raiz(numero)
    except ValueError as erro:
        raise HTTPException(status_code=400, detail=str(erro))
    
    exibicao = rotulo.strip() if (rotulo and rotulo.strip()) else f'√{formatar_numero(numero)}'
    background_tasks.add_task(salvar_operacao, exibicao, '√', None, resultado, device_id=x_device_id)
    return {
        'expressao': exibicao,
        'resultado': resultado,
    }

@app.get('/avancado/fatorial', tags=['Operações Avançadas'])
def rota_fatorial(
    numero: int,
    background_tasks: BackgroundTasks,
    x_device_id: str = Header(default='global'),

):
    try:
        resultado = calcular_fatorial(numero)
    except ValueError as erro:
        raise HTTPException(status_code=400, detail=str(erro))

    exibicao = f'{numero}!'
    background_tasks.add_task(salvar_operacao, exibicao, '!', None, resultado, device_id=x_device_id)
    return {
        'expressao': exibicao,
        'resultado': resultado,
    }

@app.get('/equacoes/primeiro-grau', tags=['Equações'])
def rota_primeiro_grau(
    a: float, 
    b: float,
    background_tasks: BackgroundTasks,
    x_device_id: str = Header(default='global'),
):
    if a == 0:
        raise HTTPException(status_code=400, detail="O coeficiente 'a' não pode ser igual a zero")
    
    resolucao = primeiro_grau(a, b, device_id=x_device_id, salvar_banco=False).strip()
    background_tasks.add_task(salvar_expressao, '1º grau', a, b, None, resolucao, device_id=x_device_id)
    return {
        'tipo': '1º Grau',
        'resolucao': resolucao
    }

@app.get('/equacoes/bhaskara', tags=['Equações'])
def rota_bhaskara(
    a: float, 
    b: float, 
    c: float,
    background_tasks: BackgroundTasks,
    x_device_id: str = Header(default='global'),
):
    if a == 0:
        raise HTTPException(status_code=400, detail="O coeficiente 'a' não pode ser igual a zero")

    resolucao = bhaskara(a, b, c, device_id=x_device_id, salvar_banco=False).strip()
    background_tasks.add_task(salvar_expressao, '2º grau', a, b, c, resolucao, device_id=x_device_id)
    return {
        'tipo': '2º Grau',
        'resolucao': resolucao
    }

@app.get('/moedas/converter', tags=['Câmbio (AwesomeAPI)'])
def rota_converter_moeda(
    valor: float, 
    moeda: str = 'USD', 
    direcao: str = '1',
    x_device_id: str = Header(default='global'),
):
    try:
        return converter_moeda_api(valor, moeda, direcao, device_id=x_device_id)
    except ValueError as erro:
        raise HTTPException(status_code=400, detail=str(erro))
    except ConnectionError as erro:
        raise HTTPException(status_code=502, detail=str(erro))

@app.get('/historico/aritmetico', tags=['Histórico'])
def rota_historico_aritmetico(x_device_id: str = Header(default='global')):
    linhas = buscar_historico_aritmetico(device_id=x_device_id)
    return {
        'total': len(linhas),
        'registros': linhas
    }

@app.get('/historico/expressoes', tags=['Histórico'])
def rota_historico_expressoes(x_device_id: str = Header(default='global')):
    linhas = buscar_historico_expressoes(device_id=x_device_id)
    return {
        'total': len(linhas),
        'registros': linhas
    }

@app.get('/historico/conversoes', tags=['Histórico'])
def rota_historico_conversoes(x_device_id: str = Header(default='global')):
    linhas = buscar_historico_conversoes(device_id=x_device_id)
    return {
        'total': len(linhas),
        'registros': linhas
    }

@app.delete('/historico/{tipo}', tags=['Histórico'])
def rota_limpar_historico(tipo: str, x_device_id: str = Header(default='global')):
    if tipo == 'aritmetico':
        limpar_historico_aritmetico(device_id=x_device_id)
        return {'mensagem': 'Histórico aritmético limpo com sucesso.'}
    elif tipo == 'expressoes':
        limpar_historico_expressoes(device_id=x_device_id)
        return {'mensagem': 'Histórico de equações limpo com sucesso.'}
    elif tipo == 'conversoes':
        limpar_historico_conversoes(device_id=x_device_id)
        return {'mensagem': 'Histórico de conversões limpo com sucesso.'}
    elif tipo == 'todos':
        limpar_todos_historicos(device_id=x_device_id)
        return{'mensagem': 'Todos os históricos foram limpos com sucesso.'}
    else:
        raise HTTPException(
            status_code=400,
            detail='Tipo inválido. Use aritmetico, expressoes, conversoes ou todos.'
        )
