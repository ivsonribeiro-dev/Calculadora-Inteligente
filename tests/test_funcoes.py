"""Testes automatizados para as regras matemáticas e conversões (src/funcoes.py)."""

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from funcoes import bhaskara, primeiro_grau, calcular_fatorial, calcular_raiz, converter_moeda_api


class TestFuncoesMatematicas(unittest.TestCase):
    """Testa equações do 1° e 2° grau, e conversões de moedas sem sujar o banco de dados real."""


    @patch('funcoes.salvar_expressao')
    # 2x - 4 = 0 -> x = 2
    def test_primeiro_grau_simples(self, mock_salvar):
        resultado = primeiro_grau(2, -4)
        self.assertIn('2', resultado)
        mock_salvar.assert_called_once()


    @patch('funcoes.salvar_expressao')
    # x² - 5x + 6 = 0 -> x1 = 3, x2 = 2
    def test_bhaskara_duas_raizes(self, mock_salvar):
        resultado = bhaskara(1, -5, 6)
        self.assertIn('3', resultado)
        self.assertIn('2', resultado)
        mock_salvar.assert_called_once()


    @patch('funcoes.salvar_expressao')
    # x² + 2x + 5 = 0 -> delta = -16 (raízes complexas)
    def test_bhaskara_delta_negativo(self, mock_salvar):
        resultado = bhaskara(1, 2, 5)
        self.assertIsNotNone(resultado)
        mock_salvar.assert_called_once()

    def test_calcular_raiz_valida_e_negativa(self):
        self.assertEqual(calcular_raiz(16), 4.0)
        with self.assertRaises(ValueError):
            calcular_raiz(-9)


    def test_calcular_fatorial_valido_e_invalido(self):
        self.assertEqual(calcular_fatorial(5), 120)
        self.assertEqual(calcular_fatorial(0), 1)
        with self.assertRaises(ValueError):
            calcular_fatorial(-1)
        with self.assertRaises(ValueError):
            calcular_fatorial(2.5)


    @patch('funcoes.salvar_conversao')
    @patch('funcoes.httpx.get')
    def test_converter_moeda_brl_para_usd(self, mock_get, mock_salvar):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'USDBRL': {'bid': '5.00'}}

        res = converter_moeda_api(100, 'usd', '1')

        self.assertEqual(res['origem'], 'BRL')
        self.assertEqual(res['destino'], 'USD')
        self.assertEqual(res['valor_convertido'], 20.0)
        mock_salvar.assert_called_once_with('BRL', 'USD', 5.0, 100, 20.0, device_id='global')


    @patch('funcoes.salvar_conversao')
    @patch('funcoes.httpx.get')
    def test_converter_moeda_usd_para_brl(self, mock_get, mock_salvar):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'USDBRL': {'bid': '5.00'}}

        res = converter_moeda_api(10, 'USD', '2')

        self.assertEqual(res['origem'], 'USD')
        self.assertEqual(res['destino'], 'BRL')
        self.assertEqual(res['valor_convertido'], 50.0)
        mock_salvar.assert_called_once_with('USD', 'BRL', 5.0, 10, 50.0, device_id='global')


    def test_converter_moeda_invalida(self):
        with self.assertRaises(ValueError):
            converter_moeda_api(10, 'GBP', '1')


if __name__ == '__main__':
    unittest.main()
