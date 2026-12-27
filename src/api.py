"""API REST da Calculadora Inteligente."""

import os
import sys
import httpx
from fastapi import FastAPI, HTTPException, Header, BackgroundTasks, Request
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from banco import inicializar_banco
from banco import (
    salvar_operacao,
    salvar_expressao,
    salvar_feedback,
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
    version='3.2.0',
)

def enviar_telegram(texto: str):
    """Envia notificação em tempo real para o Telegram (se configurado)."""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    if not token or not chat_id:
        return
    try:
        url = f'https://api.telegram.org/bot{token}/sendMessage'
        httpx.post(url, json={'chat_id': chat_id, 'text': texto}, timeout=8.0)
    except Exception:
        pass

@app.middleware('http')
async def capturar_erros_criticos(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception as exc:
        alerta = (
            f"🚨 ALERTA CRÍTICO - Calculadora Inteligente\n"
            f"Rota: {request.method} {request.url.path}\n"
            f"Erro: {type(exc).__name__}: {exc}"
        )
        enviar_telegram(alerta)
        return JSONResponse(
            status_code=500,
            content={'detail': 'Erro interno no servidor. O administrador já foi notificado.'},
        )

PASTA_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
app.mount('/static', StaticFiles(directory=PASTA_STATIC), name='static')

@app.get('/', tags=['Interface'])
def pagina_inicial():
    return FileResponse(os.path.join(PASTA_STATIC, 'index.html'))

@app.get('/sw.js', include_in_schema=False)
def service_worker():
    return FileResponse('src/static/sw.js', media_type='application/javascript')

@app.get('/privacidade', response_class=HTMLResponse, include_in_schema=False)
def politica_privacidade():
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <heade>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Política de Privacidade - Calculadora Inteligente</title>
        <style>
            body { font-family: sans-serif; background: #0f172a; color: #f8fafc; max-width: 720px; margin: 2rem auto; padding: 0 1.25rem; line-height: 1.6; }
            h1, h2 { color: #38bdf8; }
            p, li { color: #cbd5e1; }
        </style>
    </head>
    <body>
        <h1>Política de Privacidade — Calculadora Inteligente</h1>
        <p><strong>Última atualização:</strong> Dezembro de 2026</p>
        <p>A <strong>Calculadora Inteligente</strong> respeita a sua privacidade e foi projetada para funcionar sem exigir cadastro, nome, e-mail ou dados pessoais sensíveis.</p>
        <h2>1. Dados Armazenados</h2>
        <ul>
            <li><strong>Identificador Anônimo de Dispositivo:</strong> Gerado localmente no seu navegador/aplicativo exclusivamente para isolar o seu histórico de cálculos e conversões de outros usuários.</li>
            <li><strong>Feedbacks Voluntários:</strong> Caso você envie uma avaliação, dica ou reporte de erro pelo modal de Feedback, a nota e a mensagem são armazenadas para melhoria contínua do sistema.</li>
        </ul>
        <h2>2. Compartilhamento e Segurança</h2>
        <p>Nenhum dado é vendido, compartilhado com terceiros para fins publicitários ou rastreado fora do aplicativo. Você pode apagar todo o seu histórico a qualquer momento na aba <strong>Histórico</strong>.</p>
        <h2>3. Contato</h2>
        <p>Em caso de dúvidas, utilize o canal de Feedback dentro do próprio aplicativo ou entre em contato com o desenvolvedor: <strong>Ivson Ribeiro</strong>.</p>
    </body>
    </html>
    """

@app.get('/.well-known/assetlinks.json', include_in_schema=False)
def asset_links():
    return FileResponse('src/static/.well-known/assetlinks.json', media_type='application/json')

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
    if numero > 170:
        raise HTTPException(
            status_code=400,
            detail='O fatorial deve ser um número inteiro até 170.'
        )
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

class FeedbackPayload(BaseModel):
    tipo: str
    estrelas: int | None = None
    mensagem: str = ''

@app.post('/feedback', tags=['Feedback'])
def rota_enviar_feedback(
    payload: FeedbackPayload,
    background_tasks: BackgroundTasks,
    x_device_id: str = Header(default='global'),
):
    if payload.tipo not in ('avaliacao', 'dica', 'bug'):
        raise HTTPException(status_code=400, detail='Tipo de feedback inválido.')

    if payload.estrelas is not None and payload.estrelas not in (1, 2, 3):
        raise HTTPException(status_code=400, detail='A avaliação deve ser entre 1 e 3 estrelas.')

    if payload.tipo in ('dica', 'bug') and not payload.mensagem.strip():
        raise HTTPException(status_code=400, detail='Escreva uma mensagem antes de enviar.')

    background_tasks.add_task(
        salvar_feedback,
        payload.tipo,
        payload.estrelas,
        payload.mensagem.strip(),
        device_id=x_device_id,
    )

    titulos = {
        'avaliacao': '⭐ NOVA AVALIAÇÃO',
        'dica': '💡 NOVA DICA DE MELHORIA',
        'bug': '🐞 REPORTE DE BUG / INSATISFAÇÃO',
    }
    estrelas_txt = '★' * payload.estrelas if (payload.estrelas and payload.estrelas > 0) else 'Nenhuma (Dica/Bug)'
    msg_txt = payload.mensagem.strip() if payload.mensagem.strip() else '(Sem comentário)'

    notificacao = (
        f"{titulos[payload.tipo]} - Calculadora Inteligente\n"
        f"Estrelas: {estrelas_txt}\n"
        f"Mensagem: {msg_txt}\n"
        f"Dispositivo: {x_device_id[:8]}..."
    )
    background_tasks.add_task(enviar_telegram, notificacao)

    return {'mensagem': 'Recebido com sucesso! Obrigado pela contribuição.'}
