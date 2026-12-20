# 🧮 Calculadora Inteligente

Aplicação **Fullstack** desenvolvida em **Python**, evoluída desde um script de terminal até uma plataforma web completa com **API REST (FastAPI)**, **interface web responsiva**, **persistência híbrida na nuvem (Supabase/PostgreSQL + SQLite)** e **deploy contínuo no Render**.

---

## 🌐 Aplicação Online (Produção)

* **Interface Web:** `https://calculadora-inteligente-qxav.onrender.com`
* **Documentação Interativa da API (Swagger UI):** `https://calculadora-inteligente-qxav.onrender.com/docs`
*(Nota: Como o projeto está hospedado no plano gratuito do Render, o primeiro acesso após 15 minutos de inatividade pode levar cerca de 30 a 50 segundos para reativar o servidor)*.

---

## 🚀 Evolução do Projeto

* **Versão 1 (CLI Básico):** Operações aritméticas fundamentais (`+`, `-`, `*`, `/`, `%`) com validação de entradas e loop contínuo no terminal.
* **Versão 2 (Persistência & Equações):** Adição de histórico local em **SQLite3**, acumulador de resultados e resolução de equações do **1º grau** e **2º grau (Bhaskara)**.
* **Versão 3 (Câmbio & Matemática Avançada):** Cálculo de raiz quadrada, fatorial, conversão de moedas em tempo real (**USD**, **EUR**, **BTC**) e interface colorida no terminal.
* **Versão 3.1 (Fullstack Web & Nuvem — Atual):**
	* **Back-end REST:** API construída com **FastAPI** e **Uvicorn**.
	* **Front-end Web:** Interface moderna e responsiva em **HTML5**, **CSS3** e **JavaScript (ES6+)** servida diretamente pelo FastAPI, com navegação por abas e tabelas dinâmicas.
	* **Banco de Dados Híbrido:** Alternância automática entre **SQLite3** (ambiente local/testes) e **PostgreSQL no Supabase** (produção na nuvem), com registro de data e hora padronizado no fuso horário de Brasília (`America/Sao_Paulo`).
	* **Alta Disponibilidade de Câmbio:** Sistema de contingência (**fallback**) que consulta a **AwesomeAPI** como fonte principal e alterna automaticamente para **ExchangeRate-API** (`USD`/`EUR`) e **Coinbase API** (`BTC`) em caso de indisponibilidade.
* **🚀 Novidades da Versão 3.1.0 (Fullstack & Experiência do Usuário):**
	* **Privacidade e Isolamento por Dispositivo:** Identificação automática por navegador (`localStorage` + cabeçalho `X-Device-ID`), garantindo históricos individuais e independentes entre PC e celular sem exigir cadastro ou login.
	* **Produtividade e Atalhos de Teclado:** Navegação contínua pela tecla `Enter` entre campos, acumulador automático de resultados, botão/atalho `C` (Clear) para limpeza rápida e processamento assíncrono (`BackgroundTasks`) para respostas instantâneas.
	* **Gestão Completa de Histórico:** Opção de limpeza individual por categoria ou limpeza geral de todos os registros do dispositivo.
	* **Contingência de Câmbio em Tempo Real:** Consulta de cotações (`USD`, `EUR` e `BTC`) via AwesomeAPI com fallback automático para ExchangeRate-API e Coinbase.
	* **Monitoramento e Feedback em Tempo Real:** Modal interativo para avaliações (1 a 3 estrelas), sugestões e reporte de bugs integrado ao Supabase e com notificações instantâneas via **Bot do Telegram** (incluindo alertas automáticos de erros críticos no servidor).
	* **Controle de Versão (SemVer):** Modal **Sobre** integrado à interface web com versionamento semântico (`v3.1.0`) e ciclo mensal de evolução contínua.
* **📱 Novidades da Versão 3.2.0 (PWA Multiplataforma & App Android):**
	* **Progressive Web App (PWA):** Suporte completo a instalação direta pelo navegador (**Chrome/Android, Desktop** e guia interativo para **Safari/iOS**) com botão dinâmico `📲 Instalar App` na interface.
	* **Abertura Instantânea:** *Service Worker* configurado com estratégia *Stale-While-Revalidate*, garantindo carregamento imediato da interface visual e atualização automática em segundo plano a cada novo deploy.
	* **Empacotamento Nativo Android(TWA):** APlicação empacotada e assinada digitalmente (`/.well-known/assetlinks.json`) para rodar em tela cheia no Android sem barra de navegador.
	* **Download Direto (APK):** Instalador Android (`Calc Inteligente.apk`) disponível na aba Releases deste repositório.
	* **Modo Offline Inteligente:** Cálculos básicos, avançados e equações continuam funcionando automaticamente sem internet com histórico local persistido via `localStorage` (mantendo apenas o câmbio ao vivo e o feedback online).

  ---

## 🛠️ Tecnologias Utilizadas

* **Back-end:** Python 3.12, FastAPI, Uvicorn, HTTPX, Python-Dotenv
* **Front-end:** HTML5, CSS3 (Dark Mode Responsivo), JavaScript Vanilla (`Fetch API`)
* **Banco de Dados:** PostgreSQL (**Supabase** via `psycopg` v3) e SQLite3
* **Qualidade & Testes:** Testes unitários e de integração automatizados com `unittest` e `TestClient` (com isolamento de banco via `unittest.mock`)
* **Infraestrutura:** Git, GitHub e **Render** (Deploy Contínuo)

---

## 📂 Estrutura do Repositório

```text
Calculadora-Inteligente/
├── Versao_1/                  # Histórico da V1 (CLI básico)
├── Versao_2/                  # Histórico da V2 (SQLite + Equações)
├── Versao_3/                  # Versão monolítica completa de terminal
├── src/                       # Arquitetura modular da Versão 3.1
│   ├── api.py                 # Rotas REST da API e entrega da interface web
│   ├── banco.py               # Camada híbrida de persistência (SQLite / Supabase)
│   ├── funcoes.py             # Regras matemáticas, equações e câmbio com fallback
│   ├── utils.py               # Formatação numérica e validações auxiliares
│   ├── main.py                # Ponto de entrada modular CLI
│   └── static/                # Front-end Web (index.html, style.css, script.js e logo)
├── tests/                     # Suíte de testes automatizados (banco, funções e API)
├── requirements.txt           # Dependências do projeto
└── README.md                  # Documentação principal
```

---

## ⚙️ Como Executar Localmente

1. **Clone o repositório e ative o ambiente virtual:**
```bash
git clone https://github.com/ivsonribeiro-dev/Calculadora-Inteligente.git
cd Calculadora-Inteligente
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. **(Opcional) Configure o banco na nuvem (Supabase):**
Sem configuração extra, o sistema utiliza automaticamente o **SQLite3** local. Para conectar ao **PostgreSQL**, crie um arquivo `.env` na raiz do projeto com a sua string de conexão:
```env
DATABASE_URL="postgresql://usuario:senha@host:5432/postgres"
```

3. **Execute no modo desejado:**
* **Aplicação Web & API (Versão 3.1):**
```bash
uvicorn src.api:app --reload
```

Acesse no navegador `http://127.0.0.1:8000` (interface web) ou `http://127.0.0.8000/docs` (Swagger UI), para testar os endpoints.
* **Versão Completa no Terminal (Versão 3):**
```bash
python3 "Versao_3/calculadora_v3.py"
```

4. **Rode a suíte de testes automatizados:**
```bash
python3 -m unittest discover -s tests -t . -v
```