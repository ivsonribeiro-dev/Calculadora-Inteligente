function obterDeviceId() {
    let id = localStorage.getItem('calculadora_device_id');
    if (!id) {
        id = (typeof crypto !== 'undefined' && crypto.randomUUID)
            ? crypto.randomUUID()
            : 'dev-' + Date.now() + '-' + Math.random().toString(36).substring(2, 10);
        localStorage.setItem('calculadora_device_id', id);
    }
    return id;
}

const DEVICE_ID = obterDeviceId();

const botoesAbas = document.querySelectorAll('.tab-btn');
const conteudosAbas = document.querySelectorAll('.tab-content');

botoesAbas.forEach((botao) => {
    botao.addEventListener('click', () => {
        botoesAbas.forEach((b) => b.classList.remove('active'));
        conteudosAbas.forEach((c) => c.classList.remove('active'));

        botao.classList.add('active');
        const abaAlvo = document.getElementById(botao.dataset.tab);
        abaAlvo.classList.add('active');

        if (botao.dataset.tab === 'historico') {
            carregarHistorico();
        }
    });
});

function exibirResultado(elementoId, mensagem, isErro = false) {
    const box = document.getElementById(elementoId);
    box.textContent = mensagem;
    box.className = isErro ? 'resultado-box erro' : 'resultado-box sucesso';
}

function formatarImaginario(texto) {
    return String(texto).replace(/j/g, 'i');
}

function montarExpressaoEquacao(tipo, a, b, c) {
    const sinalB = Number(b) >= 0 ? `+ ${b}` : `- ${Math.abs(b)}`;
    if (String(tipo).includes('1')) {
        return `${a}x ${sinalB} = 0`;
    }
    const sinalC = Number(c) >= 0 ? `+ ${c}` : `- ${Math.abs(c)}`;
    return `${a}x² ${sinalB}x ${sinalC} = 0`;
}

const MAPA_OPERACOES = {
    '+': {codigo: '+', rotulo: '+ (Soma)' },
    '-': {codigo: '-', rotulo: '- (Subtração)' },
    '*': {codigo: '*', rotulo: 'x (Multiplicação)' },
    'X': {codigo: '*', rotulo: 'x (Multiplicação)' },
    'x': {codigo: '*', rotulo: 'x (Multiplicação)' },
    '/': {codigo: '/', rotulo: '÷ (Divisão)' },
    '÷': {codigo: '/', rotulo: '÷ (Divisão)' },
    ':': {codigo: '/', rotulo: '÷ (Divisão)' },
    '%': {codigo: '%', rotulo: '% (Resto)' },
    'r': {codigo: 'raiz', rotulo: '√ (Raiz Quadrada do 1º)' },
    'raiz': {codigo: 'raiz', rotulo: '√ (Raiz Quadrada do 1º)' },
    '√': {codigo: 'raiz', rotulo: '√ (Raiz Quadrada do 1º)' },
    'fatorial': {codigo: 'fatorial', rotulo: 'fatorial (Fatorial do 1º)' },
    '!': {codigo: 'fatorial', rotulo: 'fatorial (Fatorial do 1º)' }
}

function normalizarOperacao(textoDigitado) {
    const limpo = textoDigitado.trim().toLowerCase();
    const chave = limpo.split(' ')[0];
    return MAPA_OPERACOES[chave] || null;
}

const inputNum1 = document.getElementById('num1');
const inputOperacao = document.getElementById('operacao');
const inputNum2 = document.getElementById('num2');
const btnCalcular = document.getElementById('btn-calcular');

function atualizarOperacaoVisual() {
    const opInfo = normalizarOperacao(inputOperacao.value);
    if (opInfo) {
        inputOperacao.value = opInfo.rotulo;
        const isUnaria = opInfo.codigo === 'raiz' || opInfo.codigo === 'fatorial';
        inputNum2.style.display = isUnaria ? 'none' : 'block';
        if (isUnaria) inputNum2.value = '';
    }
    return opInfo;
}

function calcularOffline(operacao, n1, n2) {
    const a = Number(n1);
    const b = Number(n2);
    if (operacao === '+') return a + b;
    if (operacao === '-') return a - b;
    if (operacao === '*') return a * b;
    if (operacao === '/') {
        if (b === 0) throw new Error('Divisão por zero não permitida.');
        return a / b;
    }
    if (operacao === '%') {
        if (b === 0) throw new Error('Divisão por zero não permitida.');
        return a % b;
    }
    if (operacao === 'raiz') {
        if (a < 0) throw new Error('Não existe raiz real de número negativo.');
        return Math.sqrt(a);
    }
    if (operacao === 'fatorial') {
        if (a < 0 || !Number.isInteger(a)) throw new Error('Fatorial exige número inteiro não negativo.');
        let res = 1;
        for (let i = 2; i <= a; i++) res *= i;
        return res;
    }
    throw new Error('Operação inválida.');
}

function resolverEquacaoOffline(tipo, aStr, bStr, cStr) {
    const a = Number(aStr);
    const b = Number(bStr);
    const c = Number(cStr);
    if (a === 0) throw new Error("O coeficiente 'a' não pode ser igual a zero.");

    if (tipo === 'primeiro-grau') {
        const x = -b / a;
        return `x = ${Number(x.toFixed(4))}`;
    }

    const delta = (b * b) - (4 * a * c);
    if (delta > 0) {
        const x1 = (-b + Math.sqrt(delta)) / (2 * a);
        const x2 = (-b - Math.sqrt(delta)) / (2 * a);
        return `Δ = ${delta} | x¹ = ${Number(x1.toFixed(4))} | x² = ${Number(x2.toFixed(4))}`;
    } else if (delta === 0) {
        const x = -b / (2 * a);
        return `Δ = 0 | Raiz única: x = ${Number(x.toFixed(4))}`;
    } else {
        const real = Number((-b / (2 * a)).toFixed(4));
        const imag = Number((Math.sqrt(Math.abs(delta)) / (2 * a)).toFixed(4));
        return `Δ = ${delta} | x¹ = ${real}+${imag}i | x² = ${real}-${imag}i`;
    }
}

function salvarHistoricoOffline(tipo, categoria, descricao) {
    const chave = 'calc_historico_offline';
    const lista = JSON.parse(localStorage.getItem(chave) || '[]');
    const agora = new Date().toLocaleString('pt-BR');
    lista.unshift({tipo, categoria, descricao, data_hora: `${agora} (Offline)` });
    localStorage.setItem(chave, JSON.stringify(lista.slice(0, 60)));
}

function obterHistoricoOffline(tipo) {
    const lista = JSON.parse(localStorage.getItem('calc_historico_offline') || '[]');
    return lista.filter((item) => item.tipo === tipo);
}

inputOperacao.addEventListener('focus', () => inputOperacao.select());
inputOperacao.addEventListener('change', atualizarOperacaoVisual);
inputOperacao.addEventListener('blur', atualizarOperacaoVisual);

inputNum1.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        inputOperacao.focus();
    }
});

inputOperacao.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        const opInfo = atualizarOperacaoVisual();
        if (!opInfo) {
            exibirResultado('resultado-basica', 'Operação inválida. Use +, -, *, /, %, raiz ou !', true);
            return;
        }
        if (opInfo.codigo === 'raiz' || opInfo.codigo === 'fatorial') {
            btnCalcular.click();
        } else {
            inputNum2.focus();
        }
    }
});

inputNum2.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        btnCalcular.click();
    }
});

btnCalcular.addEventListener('click', async () => {
    const num1 = inputNum1.value;
    const opInfo = atualizarOperacaoVisual();
    const num2 = inputNum2.value;

    if (num1 === '') {
        exibirResultado('resultado-basica', 'Informe o primeiro número.', true);
        return;
    }
    if (!opInfo) {
        exibirResultado('resultado-basica', 'Operação inválida. Escolha na lista ou digite +, -, *, /, %, raiz ou !', true);
        return
    }

    const operacao = opInfo.codigo;
    let url = '';
    if (operacao === 'raiz') {
        url = `/avancado/raiz?numero=${encodeURIComponent(num1)}`;
    } else if (operacao === 'fatorial') {
        const n = Number(num1);
        if (!Number.isInteger(n) || n < 0) {
            exibirResultado('resultado-basica', 'Fatorial exige um número inteiro não negativo.', true);
            return;
        }
        url = `/avancado/fatorial?numero=${encodeURIComponent(num1)}`;
    } else {
        if (num2 === '') {
            exibirResultado('resultado-basica', 'Informe o segundo número.', true);
            return;
        }
        url = `/calcular?num1=${encodeURIComponent(num1)}&operacao=${encodeURIComponent(operacao)}&num2=${encodeURIComponent(num2)}`;
    }

    try {
        const resposta = await fetch(url, {
            headers: {'X-Device-ID': DEVICE_ID}
        });
        const dados = await resposta.json();

        if (!resposta.ok) {
            let mensagemErro = 'Erro ao calcular.';
            if (typeof dados.detail === 'string') {
                mensagemErro = dados.detail;
            } else if (Array.isArray(dados.detail)) {
                mensagemErro = 'Valor inválido para está operação.';
            }
            exibirResultado('resultado-basica', mensagemErro, true);
            return;
        }

        if (operacao === 'raiz' || operacao === 'fatorial') {
            exibirResultado('resultado-basica', `${dados.expressao} = ${dados.resultado}`);
        } else {
            const contaFormatada = dados.conta.replace(/\*/g, 'x').replace(/\//g, '÷');
            exibirResultado('resultado-basica', `${contaFormatada} = ${dados.resultado_formatado}`);
        }

        inputNum1.value = dados.resultado;
        inputOperacao.value = '';
        inputNum2.value = '';
        inputNum2.style.display = 'block';
        inputOperacao.focus();
    } catch (erro) {
        try {
            const resOff = calcularOffline(operacao, num1, num2);
            const resFmt = Number.isInteger(resOff) ? resOff : Number(resOff.toFixed(4));
            const rotuloConta = operacao === 'raiz' ? `√${num1}` : operacao === 'fatorial' ? `${num1}!` : `${num1} ${operacao.replace('*', '×').replace('/', '÷')} ${num2}`;
            exibirResultado('resultado-basica', `${rotuloConta} = ${resFmt} (Modo Offline)`);
            salvarHistoricoOffline('aritmetico', 'Operação', `${rotuloConta} = ${resFmt}`);

            inputNum1.value = resFmt;
            inputOperacao.value = '';
            inputNum2.value = '';
            inputNum2.style.display = 'block';
            inputOperacao.focus();
        } catch (erroOff) {
            exibirResultado('resultado-basica', erroOff.message, true);
        }
    }
});

function limparCalculadoraBasica() {
    inputNum1.value = '';
    inputOperacao.value = '';
    inputNum2.value = '';
    inputNum2.style.display = 'block';

    const boxResultado = document.getElementById('resultado-basica');
    boxResultado.textContent = '';
    boxResultado.className = 'resultado-box';

    inputNum1.focus();
}

document.getElementById('btn-limpar-campos').addEventListener('click', limparCalculadoraBasica);

document.addEventListener('keydown', (e) => {
    const abaBasicaAtiva = document.getElementById('basica').classList.contains('active');
    const modalFechado = document.getElementById('modal-feedback').classList.contains('hidden');
    const modalSobreFechado = document.getElementById('modal-sobre').classList.contains('hidden');
    if (modalSobreFechado && modalFechado && abaBasicaAtiva && e.key?.toLowerCase() === 'c' && !e.ctrlKey && !e.metaKey && !e.altKey) {
        e.preventDefault();
        limparCalculadoraBasica();
    }
});

const selectTipoEquacao = document.getElementById('tipo-equacao');
const inputCoefA = document.getElementById('coef-a');
const inputCoefB = document.getElementById('coef-b');
const inputCoefC = document.getElementById('coef-c');
const btnEquacao = document.getElementById('btn-equacao');

function atualizarVisibilidadeCoefC() {
    const isPrimeiroGrau = selectTipoEquacao.value == 'primeiro-grau';
    inputCoefC.style.display = isPrimeiroGrau ? 'none' : 'block';
    if (isPrimeiroGrau) {
        inputCoefC.value = '';
    }
}

selectTipoEquacao.addEventListener('change', atualizarVisibilidadeCoefC);
atualizarVisibilidadeCoefC();

document.getElementById('btn-equacao').addEventListener('click', async () => {
    const tipo = document.getElementById('tipo-equacao').value;
    const a = document.getElementById('coef-a').value;
    const b = document.getElementById('coef-b').value;
    const c = document.getElementById('coef-c').value;

    if (a === '' || b === '' || (tipo === 'segundo-grau' && c === '')) {
        exibirResultado('resultado-equacoes', 'Preencha todos os coeficientes necessários.', true);
        return;
    }

    const url = tipo === 'primeiro-grau'
        ? `/equacoes/primeiro-grau?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`
        : `/equacoes/bhaskara?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}&c=${encodeURIComponent(c)}`;

    try {
        const resposta = await fetch(url, {
            headers: {'X-Device-ID': DEVICE_ID}
        });
        const dados = await resposta.json();

        if (!resposta.ok) {
            exibirResultado('resultado-equacoes', dados.detail || 'Erro ao resolver equação.', true);
            return;
        }
        exibirResultado('resultado-equacoes', formatarImaginario(dados.resolucao));
    } catch (erro) {
        try {
            const resEqOff = resolverEquacaoOffline(tipo, a, b, c);
            exibirResultado('resultado-equacoes', `${resEqOff} (Modo Offline)`);
            const nomeEq = tipo === 'primeiro-grau' ? '1º Grau' : '2º Grau';
            salvarHistoricoOffline('expressoes', nomeEq, `${montarExpressaoEquacao(tipo, a, b, c)} -> ${resEqOff}`);
        } catch (erroOff) {
            exibirResultado('resultado-equacoes', erroOff.message, true);
        }
    }
});

inputCoefA.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        inputCoefB.focus();
    }
});

inputCoefB.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        if (selectTipoEquacao.value === 'segundo-grau') {
            inputCoefC.focus();
        } else {
            btnEquacao.click();
        }
    }
});

inputCoefC.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        btnEquacao.click();
    }
});

function limparEquacoes() {
    inputCoefA.value = '';
    inputCoefB.value = '';
    inputCoefC.value = '';

    const boxResultado = document.getElementById('resultado-equacoes');
    boxResultado.textContent = '';
    boxResultado.className = 'resultado-box';

    inputCoefA.focus();
}

document.getElementById('btn-limpar-equacoes').addEventListener('click', limparEquacoes);

document.addEventListener('keydown', (e) => {
    const abaEquacoesAtiva = document.getElementById('equacoes').classList.contains('active');
    const modalFechado = document.getElementById('modal-feedback').classList.contains('hidden');
    const modalSobreFechado = document.getElementById('modal-sobre').classList.contains('hidden');
    if (modalSobreFechado && modalFechado && abaEquacoesAtiva && e.key.toLowerCase() === 'c' && !e.ctrlKey && !e.metaKey && !e.altKey) {
        e.preventDefault();
        limparEquacoes();
    }
});


const MAPA_MOEDAS = {
    'usd': {codigo: 'USD', rotulo: 'USD (Dólar Americano)' },
    'dolar': {codigo: 'USD', rotulo: 'USD (Dólar Americano)' },
    'dólar': {codigo: 'USD', rotulo: 'USD (Dólar Americano)' },
    'eur': {codigo: 'EUR', rotulo: 'EUR (Euro)' },
    'euro': {codigo: 'EUR', rotulo: 'EUR (Euro)' },
    'btc': {codigo: 'BTC', rotulo: 'BTC (Bitcoin)' },
    'bitcoin': {codigo: 'BTC', rotulo: 'BTC (Bitcoin)' }
};

function normalizarMoeda(textoDigitado) {
    const limpo = textoDigitado.trim().toLowerCase();
    const chave = limpo.split(' ')[0];
    return MAPA_MOEDAS[chave] || null;
}

const inputValorMoeda = document.getElementById('valor-moeda');
const inputMoeda = document.getElementById('moeda');
const selectDirecao = document.getElementById('direcao');
const btnConverter = document.getElementById('btn-converter');

function atualizarMoedaVisual() {
    const moedaInfo = normalizarMoeda(inputMoeda.value);
    if (moedaInfo) {
        inputMoeda.value = moedaInfo.rotulo;
    }
    return moedaInfo;
}

inputMoeda.addEventListener('focus', () => inputMoeda.select());
inputMoeda.addEventListener('change', atualizarMoedaVisual);
inputMoeda.addEventListener('blur', atualizarMoedaVisual);

inputValorMoeda.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        inputMoeda.focus();
    }
});

inputMoeda.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        const moedaInfo = atualizarMoedaVisual();
        if (!moedaInfo) {
            exibirResultado('resultado-moedas', 'Moeda inválida. Escolha na lista ou digite USD, EUR ou BTC.', true);
            return;
        }
        selectDirecao.focus();
        try {
            selectDirecao.showPicker();
        } catch (_) {}
    }
});

selectDirecao.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        if (!selectDirecao.value) {
            exibirResultado('resultado-moedas', 'Use a seta para baixo (↓) e escolha a direção da conversão.', true);
            return;
        }
        btnConverter.click();
    }
});

btnConverter.addEventListener('click', async () => {
    const valor = inputValorMoeda.value;
    const moedaInfo = atualizarMoedaVisual();
    const direcao = selectDirecao.value;

    if (valor === '' || Number(valor) <= 0) {
        exibirResultado('resultado-moedas', 'Informe um valor maior que zero.', true);
        return;
    }
    if (!moedaInfo) {
        exibirResultado('resultado-moedas', 'Selecione ou digite uma moeda válida (USD, EUR ou BTC).', true);
        return;
    }
    if (!direcao) {
        exibirResultado('resultado-moedas', 'Selecione a direção da conversão.', true);
        return;
    }

    const url = `/moedas/converter?valor=${encodeURIComponent(valor)}&moeda=${encodeURIComponent(moedaInfo.codigo)}&direcao=${encodeURIComponent(direcao)}`;

    try {
        exibirResultado('resultado-moedas', 'Consultando cotação ao vivo...');
        const resposta = await fetch(url, {
            headers: {'X-Device-ID': DEVICE_ID}
        });
        const dados = await resposta.json();

        if (!resposta.ok) {
            exibirResultado('resultado-moedas', dados.detail || 'Erro na conversão.', true);
            return;
        }

        const cotacaoFmt = Number(dados.cotacao).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        const entradaFmt = Number(dados.valor_entrada).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 4 });
        const convertidoFmt = Number(dados.valor_convertido).toLocaleString('pt-BR', {
            minimumFractionDigits: 2,
            maximumFractionDigits: dados.destino === 'BRL' ? 2 : 4 
        });

        exibirResultado('resultado-moedas', `Cotação (${moedaInfo.codigo}): R$ ${cotacaoFmt} | Resultado: ${entradaFmt} ${dados.origem} = ${convertidoFmt} ${dados.destino}`);
    } catch (erro) {
        exibirResultado('resultado-moedas', 'Sem conexão com a internet para consultar cotações ao vivo.', true);
    }
});

function limparMoedas() {
    inputValorMoeda.value = '';
    inputMoeda.value = '';
    selectDirecao.value = '';

    const boxResultado = document.getElementById('resultado-moedas');
    boxResultado.textContent = '';
    boxResultado.className = 'resultado-box';

    inputValorMoeda.focus();
}

document.getElementById('btn-limpar-moedas').addEventListener('click', limparMoedas);

document.addEventListener('keydown', (e) => {
    const abaMoedasAtiva = document.getElementById('moedas').classList.contains('active');
    const modalFechado = document.getElementById('modal-feedback').classList.contains('hidden');
    const modalSobreFechado = document.getElementById('modal-sobre').classList.contains('hidden');
    const digitandoMoeda = document.activeElement === inputMoeda;

    if (modalSobreFechado && modalFechado && abaMoedasAtiva && !digitandoMoeda && e.key.toLowerCase() === 'c' && !e.ctrlKey && !e.metaKey && !e.altKey) {
        e.preventDefault();
        limparMoedas();
    }
});

async function carregarHistorico() {
    const tipo = document.getElementById('tipo-historico').value;
    const cabecalho = document.getElementById('historico-cabecalho');
    const corpo = document.getElementById('historico-corpo');

    document.getElementById('tabela-historico').classList.toggle('centralizar-op', tipo === 'aritmetico');

    corpo.innerHTML = '<tr><td colspan="6">Carregando registros...</td></tr>';

    const colunasPorTipo = {
        aritmetico: ['Nº 1', 'Operação', 'Nº 2', 'Resultado', 'Data / Hora'],
        expressoes: ['Tipo', 'Expressão', 'Resultado', 'Data / Hora'],
        conversoes: ['Data / Hora', 'Origem', 'Destino', 'Cotação (R$)', 'Entrada → Convertido']
    };

    cabecalho.innerHTML = `<tr>${colunasPorTipo[tipo].map(col => `<th>${col}</th>`).join('')}</tr>`;

    function renderizarOffline() {
        if (tipo === 'conversoes') {
            cabecalho.innerHTML = '<tr><th>Conversões de Moedas (Modo Offline)</th></tr>';
            corpo.innerHTML = '<tr><td>As conversões de moedas em tempo real exigem conexão com a internet.</td></tr>';
            return;
        }
        cabecalho.innerHTML = '<tr><th>Tipo</th><th>Registro (Modo Offline)</th><th>Data / Hora</th></tr>';
        const off = obterHistoricoOffline(tipo);
        if (off.length === 0) {
            corpo.innerHTML = '<tr><td colspan="3">Sem conexão com a internet e nenhum registro offline salvo neste aparelho.</td></tr>';
            return;
        }
        corpo.innerHTML = off.map((item) => `
            <tr>
                <td>${item.categoria}</td>
                <td>${item.descricao}</td>
                <td>${item.data_hora}</td>
            </tr>
        `).join('');
    }

    if (!navigator.onLine) {
        renderizarOffline();
        return;
    }

    try {
        const resposta = await fetch(`/historico/${tipo}`, {
            headers: {'X-Device-ID': DEVICE_ID}
        });
        const dados = await resposta.json();

        if (!dados.registros || dados.registros.length === 0) {
            corpo.innerHTML = `<tr><td colspan="${colunasPorTipo[tipo].length}">Nenhum registro encontrado.</td></tr>`;
            return;
        }

        corpo.innerHTML = dados.registros.map((reg) => {
            if (tipo === 'aritmetico') {
                return `<tr><td>${reg[0]}</td><td>${reg[1].replace('*', 'x').replace('/', '÷')}</td><td>${reg[2] ?? '-'}</td><td>${reg[3]}</td><td>${reg[4]}</td></tr>`;
            }
            if (tipo === 'expressoes') {
                const expressao = montarExpressaoEquacao(reg[0], reg[1], reg[2], reg[3]);
                const resultadoLimpo = formatarImaginario(reg[4]);
                return `<tr>
                    <td>${reg[0]}</td>
                    <td>${expressao}</td>
                    <td>${resultadoLimpo}</td>
                    <td>${reg[5]}</td>
                </tr>`;
            }
            return `<tr><td>${reg[0]}</td><td>${reg[1]}</td><td>${reg[2]}</td><td>R$ ${Number(reg[3]).toFixed(2)}</td><td>${Number(reg[4]).toFixed(2)} → ${Number(reg[5]).toFixed(4)}</td></tr>`;
        }).join('');
    } catch (erro) {
        renderizarOffline();
    }
}

document.getElementById('btn-atualizar-historico').addEventListener('click', carregarHistorico);
document.getElementById('tipo-historico').addEventListener('change', carregarHistorico);

document.getElementById('btn-limpar-historico').addEventListener('click', async () => {
    const limparTodos = document.getElementById('check-limpar-todos').checked;
    const selectTipo = document.getElementById('tipo-historico');
    const tipoAlvo = limparTodos ? 'todos' : selectTipo.value;

    const nomeAmigavel = limparTodos
        ? 'TODOS os históricos do sistema'
        : `o histórico de "${selectTipo.options[selectTipo.selectedIndex].text}"`;
    
    if (!confirm(`Tem certeza que deseja apagar ${nomeAmigavel}? Essa ação não pode ser desfeita.`)) {
        return
    }

    localStorage.removeItem('calc_historico_offline');

    try {
        const resposta = await fetch(`/historico/${tipoAlvo}`, {
            method: 'DELETE',
            headers: {'X-Device-ID': DEVICE_ID} 
        });
        const dados = await resposta.json();

        if (!resposta.ok) {
            alert(dados.detail || 'Erro ao limpar histórico.');
            return
        }
        
        document.getElementById('check-limpar-todos').checked = false;
        await carregarHistorico();
    } catch (erro) {
        carregarHistorico();
    }
});

const modalFeedback = document.getElementById('modal-feedback');
const selectTipoFeedback = document.getElementById('tipo-feedback');
const blocoEstrelas = document.getElementById('bloco-estrelas');
const botoesEstrelas = document.querySelectorAll('.estrela-btn');
const txtMensagemFeedback = document.getElementById('mensagem-feedback');
let notaSelecionada = 0;

function atualizarEstrelasVisuais(nota) {
    notaSelecionada = nota;
    botoesEstrelas.forEach((btn) => {
        const val = Number(btn.dataset.valor);
        btn.classList.toggle('ativa', val <= nota);
    });
}

botoesEstrelas.forEach((btn) => {
    btn.addEventListener('click', () => atualizarEstrelasVisuais(Number(btn.dataset.valor)));
});

selectTipoFeedback.addEventListener('change', () => {
    const mostrarEstrelas = selectTipoFeedback.value === 'avaliacao';
    blocoEstrelas.style.display = mostrarEstrelas ? 'flex' : 'none';
    if (!mostrarEstrelas) {
        atualizarEstrelasVisuais(0);
    }
});

document.getElementById('btn-abrir-feedback').addEventListener('click', () => {
    modalFeedback.classList.remove('hidden');
});

document.getElementById('btn-fechar-feedback').addEventListener('click', () => {
    modalFeedback.classList.add('hidden');
});

modalFeedback.addEventListener('click', (e) => {
    if (e.target === modalFeedback) {
        modalFeedback.classList.add('hidden');
    }
});

document.getElementById('btn-enviar-feedback').addEventListener('click', async () => {
    const tipo = selectTipoFeedback.value;
    const mensagem = txtMensagemFeedback.value.trim();

    if (tipo === 'avaliacao' && notaSelecionada === 0) {
        exibirResultado('resultado-feedback', 'Selecione de 1 a 3 estrelas para avaliar.', true);
        return;
    }

    if ((tipo === 'dica' || tipo === 'bug') && !mensagem) {
        exibirResultado('resultado-feedback', 'Escreva sua dica ou descreva o bug antes de enviar.', true);
        return;
    }

    try {
        const resposta = await fetch('/feedback', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Device-ID': DEVICE_ID
            },
            body: JSON.stringify({
                tipo: tipo,
                estrelas: notaSelecionada > 0 ? notaSelecionada : null,
                mensagem: mensagem
            })
        });

        const dados = await resposta.json();
        if (!resposta.ok) {
            exibirResultado('resultado-feedback', dados.detail || 'Erro ao enviar.', true);
            return;
        }

        exibirResultado('resultado-feedback', dados.mensagem);
        txtMensagemFeedback.value = '';
        atualizarEstrelasVisuais(0);

        setTimeout(() => {
            modalFeedback.classList.add('hidden');
            const boxRes = document.getElementById('resultado-feedback');
            boxRes.textContent = '';
            boxRes.className = 'resultado-box';
        }, 1500);
    } catch (erro) {
        exibirResultado('resultado-feedback', 'Falha de conexão com o servidor.', true);
    }
});

const modalSobre = document.getElementById('modal-sobre');

document.getElementById('btn-abrir-sobre').addEventListener('click', () => {
    modalSobre.classList.remove('hidden');
});

document.getElementById('btn-fechar-sobre').addEventListener('click', () => {
    modalSobre.classList.add('hidden');
});

modalSobre.addEventListener('click', (e) => {
    if (e.target === modalSobre) {
        modalSobre.classList.add('hidden');
    }
});

if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js').catch(() => {});
    });
}

let eventoInstalacao = null;
const btnInstalarApp = document.getElementById('btn-instalar-app');

const isIos = /iphone|ipad|ipod/i.test(window.navigator.userAgent);
const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;

if (isIos && !isStandalone) {
    btnInstalarApp.classList.remove('hidden');
}

window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    eventoInstalacao = e;
    btnInstalarApp.classList.remove('hidden');
});

btnInstalarApp.addEventListener('click', async () => {
    if (isIos && !eventoInstalacao) {
        alert('📲 Para instalar no iPhone/iPad:\n\n1. Toque no botão Compartilhar (quadrado com seta para cima) na barra do Safari.\n2. Role para baixo e toque em "Adicionar à Tela de Início".');
        return;
    }
    if (!eventoInstalacao) return;
    eventoInstalacao.prompt();
    const {outcome} = await eventoInstalacao.userChoice;
    if (outcome === 'accepted') {
        btnInstalarApp.classList.add('hidden');
    }
    eventoInstalacao = null;
});

window.addEventListener('appinstalled', () => {
    btnInstalarApp.classList.add('hidden');
    eventoInstalacao = null;
});