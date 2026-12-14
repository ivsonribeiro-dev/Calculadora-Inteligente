"""Módulo principal (orquestrador) da Calculadora Inteligente."""

from banco import (
    atualizar_acumulador,
    buscar_historico_aritmetico,
    buscar_historico_expressoes,
    buscar_historico_conversoes,
    inicializar_banco,
    limpar_historico_aritmetico,
    limpar_historico_expressoes,
    limpar_historico_conversoes,
    limpar_todos_historicos,
    salvar_operacao,
)
from funcoes import (
    bhaskara, 
    primeiro_grau,
    calcular_raiz,
    calcular_fatorial,
    converter_moeda_api,
)
from time import sleep
from utils import (
    formatar_numero,
    ler_coeficiente,
    limpar_tela,
    linha,
    titulo,
)

total = inicializar_banco()
sinais_permitidos = ['+', '-', '*', '/', '%']

while True:
    try:
        limpar_tela()
        titulo('CALCULADORA INTELIGENTE')
        print('\033[1;34mMENU:\033[m')
        print('-' * 5)
        print('\033[1;33m1\033[m - \033[1;36mNova operação (Básica / Raiz / Fatorial)\033[m')
        print('\033[1;33m2\033[m - \033[1;36mExpressões Númericas\033[m')
        print('\033[1;33m3\033[m - \033[1;36mConversor de Moedas (Ao Vivo)\033[m')
        print('\033[1;33m4\033[m - \033[1;36mVer Histórico\033[m')
        print('\033[1;33m5\033[m - \033[1;36mLimpar Histórico\033[m')
        print('\033[1;33m6\033[m - \033[1;36mSair\033[m')
        print()
        acao = input('Escolha uma opção: ').strip()
        linha()

        if acao == '1':
            limpar_tela()
            titulo('Nova Operação')
            print('Use [\033[1;32m=\033[m] para ver o resultado final.')
            print('Digite [\033[1;33mM\033[m] na operação para voltar ao menu.')
            linha()
            def interpretar_entrada_numerica(texto: str) -> float:
                """Converte número comum ou expressão unária ('raiz 144', '√144', 'fatorial 5', '5!') em float."""
                texto = texto.strip().lower().replace(',', '.')

                if texto.startswith('raiz' ) or texto.startswith('√'):
                    valor_str = texto.replace('raiz ', '', 1) if texto.startswith('raiz ') else texto[1:]
                    valor = float(valor_str.strip())
                    res = calcular_raiz(valor)
                    salvar_operacao(f'√{formatar_numero(valor)}', '√', None, res)
                    return res

                if texto.startswith('fatorial '):
                    valor = float(texto.replace('fatorial ', '', 1).strip())
                    res = calcular_fatorial(valor)
                    salvar_operacao(f'{formatar_numero(valor)}!', '!', None, res)
                    return res

                if texto.endswith('!'):
                    valor = float(texto[:-1].strip())
                    res = calcular_fatorial(valor)
                    salvar_operacao(f'{formatar_numero(valor)}!', '!', None, res)
                    return res

                return float(texto)
            
            while True:
                entrada_n1 = input('Digite o primeiro número: ').strip().lower()
                if entrada_n1 == 'm':
                    break
                try:
                    resultado_parcial = interpretar_entrada_numerica(entrada_n1)
                    break
                except (ValueError, OverflowError):
                    linha()
                    print('\033[1;31mERRO: Por favor, digite apenas números válidos.\033[m')
                    linha()

            if entrada_n1 == 'm':    
                continue

            while True:
                op = input('Digite a operação (\033[1;32m+\033[m | \033[1;32m-\033[m |\033[1;32m *\033[m | \033[1;32m/\033[m | \033[1;32m%\033[m | \033[1;32mraiz\033[m | \033[1;32mfatorial\033[m | \033[1;32m=\033[m): ').strip().lower()
                    
                if op == 'm':
                    break
                if op == '=':
                    linha()
                    print(f'\033[1;32mResultado Final: {formatar_numero(resultado_parcial)}\033[m')
                    linha()
                        
                    total = resultado_parcial
                    atualizar_acumulador(total)
                    
                    while True:
                        opcao_fim = input('Deseja [C]ontinuar ou voltar ao [M]enu? ').strip().upper()
                        if opcao_fim in ('C', 'M'):
                            break
                        linha()
                        print('\033[1;31mERRO: Opção Inválida.\033[m')
                        linha()
   
                    if opcao_fim == 'C':
                        linha()
                        continue
                    else:
                        break

                if op in ('raiz', 'fatorial'):
                    try:
                        if op == 'raiz':
                            prox_resultado = calcular_raiz(resultado_parcial)
                            exibicao = f'√{formatar_numero(resultado_parcial)}'
                            simbolo = '√'
                        else:
                            prox_resultado = calcular_fatorial(resultado_parcial)
                            exibicao = f'{formatar_numero(resultado_parcial)}!'
                            simbolo = '!'
                        print(f'\033[1;32m{exibicao} = {formatar_numero(prox_resultado)}\033[m')
                        linha()
                        salvar_operacao(exibicao, simbolo, None, prox_resultado)
                        resultado_parcial = prox_resultado
                    except ValueError as erro:
                        print(f'\033[1;31mERRO: {erro}\033[m')
                        linha()
                        input('Pressione [ENTER] para voltar a operação...')
                    continue
                    
                if op not in sinais_permitidos or op == ' ':
                    linha()
                    print('\033[1;31mERRO: Operação Inválida!\033[m')
                    linha()
                    input('Pressione [ENTER] para tentar novamente...')
                    linha()
                    continue

                while True:
                    try:
                        entrada_n2 = input('Digite o segundo número: ')
                        n2 = interpretar_entrada_numerica(entrada_n2)
                        break
                    except (ValueError, OverflowError):
                        print('\033[1;31mERRO: Por favor, digite apenas números válidos.\033[m')
                        linha()
                        
                if op == '+':
                    prox_resultado = resultado_parcial + n2
                elif op == '-':
                    prox_resultado = resultado_parcial - n2
                elif op == '*':
                    prox_resultado = resultado_parcial * n2
                elif op == '/':
                    if n2 == 0:
                        print('\033[1;31mERRO: Divisão por zero!\033[m')
                        linha()
                        input('Pressione [ENTER] para voltar á operação...')
                        continue
                    prox_resultado = resultado_parcial / n2
                elif op == '%':
                    prox_resultado = resultado_parcial * (n2 / 100)
                    
                salvar_operacao(resultado_parcial, op, n2, prox_resultado)
                    
                resultado_parcial = prox_resultado

        elif acao == '2':
            while True:
                try:
                    limpar_tela()
                    titulo('Expressões Númericas')
                    print('\033[1;33m1\033[m - \033[1;36mEquações do Primeiro Grau\033[m')
                    print('\033[1;33m2\033[m - \033[1;36mEquações do Segundo Grau / Bhaskara\033[m')
                    print('\033[1;33m3\033[m - \033[1;36mVer Histórico\033[m')
                    print('\033[1;33m4\033[m - \033[1;36mLimpar Histórico\033[m')
                    print('\033[1;33m5\033[m - \033[1;36mVoltar ao Menu\033[m')
                    print()
                    escolha = input('Escolha o tipo de expressão: ').strip()

                    if escolha == '1':
                        while True:
                            try:
                                limpar_tela()
                                titulo('Equações do Primeiro Grau')
                                print('ax + b = 0')
                                linha()
                                print('Digite os Coeficientes: [a], [b]')
                                linha()
                                coef_a = ler_coeficiente('Valor de a: ', permitir_zero=False)
                                coef_b = ler_coeficiente('Valor de b: ')
                                linha()
                    
                                resultado = primeiro_grau(coef_a, coef_b)
                                print(resultado.replace('j', 'i'))
                                linha()
                                
                                while True:
                                    continuar = input('Deseja fazer outra conta? [S/N]: ').strip().upper()
                                    if continuar in ('S', 'N'):
                                        break
                                    linha()
                                    print('\033[1;31mERRO: Opção Inválida.\033[m')
                                    linha()
                                if continuar == 'S':
                                    linha()
                                    continue
                                else:
                                    break
                    
                            except ValueError:
                                print()
                                print('\033[1;31mERRO: Por favor, digite apenas números válidos.\033[m')
                                input('Pressione [ENTER] para tentar novamente...')
                            continue

                    elif escolha == '2':
                        while True:
                            try:
                                limpar_tela()
                                titulo('Equações do Segundo Grau / Bhaskara')
                                print('∆ = b² - 4.a.c')
                                print('x = (-b ± √∆) / 2.a')
                                linha()
                                print('Digite os Coeficientes: [a], [b], [c]')
                                linha()
                                coef_a = ler_coeficiente('Valor de a: ', permitir_zero=False)
                                coef_b = ler_coeficiente('Valor de b: ')
                                coef_c = ler_coeficiente('Valor de c: ')
                                linha()
                    
                                resultado = bhaskara(coef_a, coef_b, coef_c)
                                print(resultado.replace('j', 'i'))
                                linha()
                    
                                while True:
                                    continuar = input('Deseja fazer outra conta? [S/N]: ').strip().upper()
                                    if continuar in ('S', 'N'):
                                        break
                                    linha()
                                    print('\033[1;31mERRO: Opção Inválida.\033[m')
                                    linha()
                                if continuar == 'S':
                                    linha()
                                    continue
                                else:
                                    break
                    
                            except ValueError:
                                print()
                                print('\033[1;31mERRO: Por favor, digite apenas números válidos.\033[m')
                                input('Pressione [ENTER] para tentar novamente...')
                            continue

                    elif escolha == '3':
                        limpar_tela()
                        print(f"|{'-'*21}-{'-'*6}-{'-'*24}-{'-'*24}|")
                        print(f"\033[1;34m{'HISTÓRICO DE EXPRESSÕES'.center(80)}\033[m")
                    
                        linhas = buscar_historico_expressoes()

                        if not linhas:
                            print(f"|{'-'*21}-{'-'*6}-{'-'*24}-{'-'*24}|")
                            print()
                            print('Nenhum registro de equação encontrado.')
                            linha()
                        else:
                            print(f"|{'-'*21}-{'-'*6}-{'-'*24}-{'-'*24}|")
                            print(f"| {'DATA / HORA':^19} | {'TIPO':^4} | {'COEFICIENTES':^22} | {'RESULTADO':^22} |")
                            print(f"|{'-'*21}+{'-'*6}+{'-'*24}+{'-'*24}|")
                        
                            for reg in linhas:
                                tipo_txt = '1ºG' if reg[0].lower() == '1° grau' else '2ºG'
                                dt_h = reg[5] if reg[5] is not None else 'Sem Data'
                        
                                if reg[3] is None:
                                    coefs = f"a:{formatar_numero(reg[1])}, b:{formatar_numero(reg[2])}"
                                else:
                                    coefs = f"a:{formatar_numero(reg[1])}, b:{formatar_numero(reg[2])}, c:{formatar_numero(reg[3])}"
                                                        
                                rest_txt = reg[4].replace('\n', ' ')
                                print(f"| {dt_h:^19} | {tipo_txt:^4} | {coefs:<22} | {rest_txt:<22} |")
                            print(f"|{'-'*21}-{'-'*6}-{'-'*24}-{'-'*24}|")
                        input('Pressione [ENTER] para voltar ao menu...')
                        continue

                    elif escolha == '4':
                        limpar_tela()
                        titulo('LIMPAR HISTÓRICO DE EXPRESSÕES')
                    
                        while True:
                            certeza = input('Apagar todo o histórico de equações? (s/n): ').strip().lower()
                            if certeza in ('s', 'n'):
                                break
                            linha()
                            print('\033[1;31mERRO: Digite apenas S ou N.\033[m')
                            linha()
                    
                        linha()
                        if certeza == 's':
                            limpar_historico_expressoes()
                            print('\033[1;32mHistórico de Expressões Limpo com Sucesso!\033[m')
                            linha()
                        else:
                            print('\033[1;33mOperação Cancelada.\033[m')
                            linha()
                                            
                        input('Pressione [ENTER] para voltar ao menu...')
                        continue

                    elif escolha == '5':
                        break
                    else:
                        print()
                        print('\033[1;31mERRO! Opção inválida. Tente Novamente...\033[m')
                        linha()
                        sleep(2)
                               
                except (ValueError):
                    print()
                    print('\033[1;31mERRO: Digite apenas um número válido do menu...\033[m')
                    input('Pressione [ENTER] para tentar novamente...')

        elif acao == '3':
            while True:
                limpar_tela()
                titulo('CONVERSOR DE MOEDAS (AO VIVO)')
                print('\033[1;33m1\033[m - \033[1;36mDólar Americano (USD)\033[m')
                print('\033[1;33m2\033[m - \033[1;36mEuro (EUR)\033[m')
                print('\033[1;33m3\033[m - \033[1;36mBitcoin (BTC)\033[m')
                print('\033[1;33m4\033[m - \033[1;36mVer Histórico de Conversões\033[m')
                print('\033[1;33m5\033[m - \033[1;36mLimpar Histórico de Conversões\033[m')
                print('\033[1;33m6\033[m - \033[1;36mVoltar ao Menu\033[m')
                linha()
                opc_moeda = input('Escolha uma opção: ').strip()

                if opc_moeda == '6':
                    break

                if opc_moeda == '4':
                    limpar_tela()
                    titulo('HISTÓRICO DE CONVERSÕES')
                    regs = buscar_historico_conversoes()
                    if not regs:
                        print('Nenhuma conversão registrada.')
                    else:
                        for r in regs:
                            print(f'[{r[0]}] {r[1]} -> {r[2]} | Cotação: R$ {r[3]:.2f} | {r[4]:.2f} -> {r[5]:.4f}')
                    linha()
                    input('Pressione [ENTER] para voltar...')
                    continue

                if opc_moeda == '5':
                    limpar_tela()
                    titulo('LIMPAR HISTÓRICO DE CONVERSÕES')
                    conf = input('Apagar histórico de conversões definitivamente? (s/n): ').strip().lower()
                    if conf == 's':
                        limpar_historico_conversoes()
                        print('\033[1;32mHistórico de conversões limpo!\033[m')
                    linha()
                    input('Pressione [ENTER] para voltar...')
                    continue

                mapa_moedas = {'1': 'USD', '2': 'EUR', '3': 'BTC'}
                if opc_moeda not in mapa_moedas:
                    print('\033[1;31mERRO: Opção inválida!\033[m')
                    sleep(1.5)
                    continue

                moeda_sigla = mapa_moedas[opc_moeda]
                linha()
                print(f'1 - Real (BRL) -> {moeda_sigla}')
                print(f'2 - {moeda_sigla} -> Real (BRL)')
                print()
                direcao = input('Escolha a direção [1/2]: ').strip()

                try:
                    valor_conv = float(input('Digite o valor: ').strip().replace(',', '.'))
                    print('Consultando cotação ao vivo...')
                    dados_conv = converter_moeda_api(valor_conv, moeda_sigla, direcao)
                    linha()
                    print(f"\033[1;32mCotação ({moeda_sigla}): R$ {dados_conv['cotacao']:.2f}\033[m")
                    print(
                        f"\033[1;32mResultado: {dados_conv['valor_entrada']} {dados_conv['origem']} = "
                        f"{dados_conv['valor_convertido']} {dados_conv['destino']}\033[m"
                    )
                    linha()
                except (ValueError, ConnectionError) as erro:
                    print(f'\033[1;31mERRO: {erro}\033[m')
                    linha()

                input('Pressione [ENTER] para continuar...')


        elif acao == '4':
            limpar_tela()
            linhas = buscar_historico_aritmetico()
            print(f"|{'-'*19}---{'-'*20}|")
            print(f"\033[1;34m{'HISTÓRICO DE CÁLCULOS'.center(44)}\033[m")
            if not linhas:
                print(f"|{'-'*19}---{'-'*20}|")
                print()
                print('Nenhum registro de cálculos encontrado.')
                print('-' * 44)
            else:
                print(f"|{'-'*19}---{'-'*20}|")
                print(f"|{'DATA / HORA':^19} | {'OPERAÇÃO':^20}|")
                print(f"|{'-'*19}-+-{'-'*20}|")
                for reg in linhas:
                    n1_h = reg[0] if isinstance(reg[0], str) and ('√' in reg[0] or '!' in reg[0]) else formatar_numero(reg[0])
                    op_h = reg[1]
                    res_h = formatar_numero(reg[3])
                    dt_h = reg[4] if reg[4] is not None else 'Sem Data'
                    if reg[2] is None:
                        conta = f"{n1_h} = {res_h}"
                    else:
                        n2_h = formatar_numero(reg[2])
                        conta = f"{n1_h} {op_h} {n2_h} = {res_h}"
                    print(f"|{dt_h:^19} | {conta:<20}|")
                print(f"|{'-'*19}---{'-'*20}|")
            input('Pressione [ENTER] para voltar ao menu...')

        elif acao == '5':
            limpar_tela()
            titulo('LIMPAR HISTÓRICO')
            print('\033[1;33m1\033[m - \033[1;36mLimpar apenas Histórico de Cálculos\033[m')
            print('\033[1;33m2\033[m - \033[1;36mLimpar TODOS os históricos do sistema\033[m')
            print('\033[1;33m3\033[m - \033[1;36mVoltar ao Menu\033[m')
            linha()
            opc_limpar = input('Escolha uma opção: ').strip()

            if opc_limpar == '3':
                continue

            if opc_limpar not in ('1', '2'):
                print('\033[1;31mERRO: Opção Inválida.\033[m')
                sleep(1.5)
                continue

            alvo = 'o histórico de cálculos' if opc_limpar == '1' else 'TODOS os históricos do sistema'
            while True:
                print()
                certeza = input(f'Apagar {alvo} definitivamente? (s/n): ').strip().lower()
                if certeza in ('s', 'n'):
                    break
                linha()
                print('\033[1;31mERRO: Digite apenas S ou N.\033[m')
                linha()

            linha()
            if certeza == 's':
                if opc_limpar == '1':
                    limpar_historico_aritmetico()
                    total = 0.0
                    print('\033[1;32mHistórico de cálculos limpo!\033[m')
                else:
                    limpar_todos_historicos()
                    total = 0.0
                    print('\033[1;32mTodos os históricos foram limpos!\033[m')
                linha()
            else:
                print('\033[1;33mOperação Cancelada.\033[m')
                linha()
            input('Pressione [ENTER] para voltar ao menu...')

        elif acao == '6':
            print('\033[1;32mSaindo...\033[m')
            sleep(1)
            print('\033[1;32mFINALIZADO!!!\033[m')
            break
                
        else:
            print('\033[1;31mERRO! Opção inválida, Tente Novamente!\033[m')
            linha()
            sleep(2)

    except (KeyboardInterrupt):
        print('\033[1;31mOperação cancelada pelo usúario.\033[m')
        sleep(2)