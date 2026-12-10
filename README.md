# Projeto Calculadora Inteligente Python

Este é um ecossistema completo de calculadora desenvolvido em python, focado no estudo de arquitetura modular, persistência de dados, tratamento de exceções e consumo de APIs REST de mercado.

O projeto foi iniciado originalmente no ambiente mobile (Pydroid3) e migrado para ambiente desktop (Linux Mint XFCE), servindo como portifólio prático de engenharia de software e boas práticas de desenvolvimento.

## Engenharia de Software e Desenvolvimento Incremental (Roadmap)

Para simular o ciclo de vida de um produto de software no mercado de trabalho, o projeto foi estruturado de forma incremental, registrando a evolução da maturidade do código através de marcos históricos:

### [CONCLUÍDO] Marco Zero: Versão 1 (`Versao_1/`)
* **Status:** Entregue e consolidada no GitHub.
* **Descrição:** Validação Inicial de Lógica matemática e fluxo de controle. Execução das operações aritméticas básicas rodando de forma linear diretamente no terminal, tratando a persistência de dados iniciais localmente, com um banco de dados simples, SQLite3 em fase inicial.

### [CONCLUÍDO] Versão 2 (`Versao_2/`): Álgebra, Equações e Persistência Isolada
* **Melhorias Aplicadas:**
  * **Banco de Dados:** Integração estruturada com `SQLite3` (Armazenamento persistente de acumuladores globais e tabelas de logs históricos, com datas e horários atualizados e bem estruturados).
  * **Tratamento de Exceções:** Tratamento defensivo de entradas e Implementação robusta de blocos `try/except` para blindagem contra quebras de tipo (`ValueError`, `TypeError`) e interrupções manuais do sistema (`KeyboardInterrupt`).
  * **Caminhos Dinâmicos:** Uso do escopo global do módulo `os` (`__file__`) para garantir portabilidade multiplataforma automática do banco de dados.
  * **Códigos:** Refatoração e manutenção dos códigos para melhor visibilidade e compreendimento, seguindo as normas de código limpo (`Clean Code`).

### [CONCLUÍDO] Script Auxiliar Integrado: Equações e Bhaskara
* **Descrição:** Acoplamento de um resolvedor avançado de equações de primeiro e segundo grau. Sendo capaz de tratar raízes complexas no conjunto dos números imaginários (`cmath`) e renderizar dízimas e dízimas periódicas no formato estético de frações reais através de caracteres sobrescritos e subscritos personalizados (`fractions`).

### [CONCLUÍDO] Refatoração Arquitetural e Modularização (`src/`)
* **Descrição:** Desmonte do arquivo monolítico de mais de 600 linhas da Versão 2 para adoção do **Princípio da Responsabilidade única (SOLID)**. O código foi fatiado em módulos limpos de baixa dependência:
  * `main.py`: Orquestração de entrada, rotas e menus (menos de 400 linhas).
  * `banco.py`: Encapsulamento completo de conexões, queries SQL e transações em banco.
  * `funcoes.py`: Isolamento puro das regras de cálculo aritmético e Bhaskara.
  * `utils.py`: Abstração de ferramentas visuais, limpeza nativa de tela (`subprocess.run`) e tratamento de strings.

### [CONCLUÍDO] Versão 3 (`Versao_3/`): Conversor de Moedas em Tempo Real e Matemática Avançada
* **Descrição:** Evolução da versão completa no terminal integrando consumo de API externa e novas operações matemáticas:
  * **Conversor de Moedas Bidirecional (AwesomeAPI):** Cotação em tempo real para **Dólar (USD)**, **Euro (EUR)** e **Bitcoin (BTC)** nos sentidos `BRL -> Moeda` e `Moeda -> BRL`.
  * **Histórico de Conversões:** Persistência em SQLite3 registrando data/hora, par de moedas, cotação do momento e valores convertidos.
  * **Motor Aritmético Expandido:** Suporte nativo para **Raiz Quadrada (`r`)** e **Fatorial (`!`)**, funcionando tanto em cálculos diretos quanto combinados dentro de expressões encadeadas (`n1` e `n2`).

### [EM DESENVOLVIMENTO] Versão 3.1 (`src/api.py`): API Web (FastAPI + Supabase + Render)
* **Status:** Implementação iniciada; arquitetura modular (`src/`) concluída e preparada para expor os endpoints.
* **Descrição:** Evolução do sistema para uma API RESTful utilizando **FastAPI** e **Uvicorn**, com requisições assíncronas via **HTTPX** (**AwesomeAPI**), documentação interativa (`/docs`), persistência híbrida (**SQLite3** local + **Supabase/PostgreSQL** na nuvem) e deploy contínuo no **Render**.

## Tecnologias e Recursos Globais do Projeto
* **Python 3** (Linguagem Principal de Desenvolvimento)
* **SQLite3** (Mecanismo de Banco de Dados Relacional Embarcado)
* **Módulos Nativos:** `os`, `sys`, `subprocess`, `time`, `math`, `cmath`, `datetime`, `fractions`
* **Gerenciamento de Pacotes:** `pip` e isolamento de dependências via `requirements.txt`
* **Web & APIs:** `FastAPI`, `Uvicorn`, `HTTPX` e suíte de testes automatizados com `unittest` / `unittest.mock`.
* **Banco de Dados em Nuvem:** **Supabase** (`PostgreSQL`) operando em arquitetura híbrida junto ao `SQLite3`.
* **Infraestrutura & Deploy (Planejado):** Hospedagem em nuvem via **Render** com entrega contínua integrada ao GitHub.

## Como Executar a Versão atual (Versao_3)
Certifique-se de estar com o terminal aberto na raiz do projeto e execute:

1. Clone o repositório, ative o ambiente virtual e instale as dependências:
```bash
pip install -r requirements.txt
```

2. *(Opcional)* Para conectar ao **Supabase (PostgreSQL)** em vez do SQLite local, crie um arquivo `.env` na raiz com a sua string de conexão:
```env
DATABASE_URL="postgresql://usuario:senha@host:5432/postgres"
```

### Modo 1: Versão Completa no Terminal (`Versao_3`)
```bash
python3 "Versao_3/calculadora_v3.py"
```

### Modo 2: API Web e Documentação Interativa (`Versao_3.1`)
```bash
uvicorn src.api:app --reload
```
Depois, acesse o navegador: **`http://127.0.0`**

## Testes Automatizados (`tests/`)
O projeto conta com uma suíte de testes unitários construída com a biblioteca nativa `unittest` e `unittest.mock`, garantindo a integridade matemática e o isolamento do banco de dados:
* **`tests/test_utils.py`:** Valida formatações númericas, parênteses de sinais e conversão para frações Unicode.
* **`tests/test_funcoes.py`:** Testa equações do 1° e 2° grau (incluindo raízes complexas) isolando o banco via *mock*.
* **`tests/test_banco.py`:** Verifica criação de tabelas, gravação, consulta e limpeza de históricos em banco temporário isolado.

### Como executar os testes:
```bash
python3 -m unittest discover -s tests -t . -v
```