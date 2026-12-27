"""Testes das rotas REST em src/api.py."""

import os
import sys
import unittest
from fastapi.testclient import TestClient
from unittest.mock import patch


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import api


class TestApiEndpoints(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app)


    def test_status_api(self):
        resp = self.client.get('/status')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['status'], 'online')


    @patch('api.salvar_operacao')
    def test_calcular_soma(self, mock_salvar):
        resp = self.client.get('/calcular', params={'num1': 10, 'operacao': '+', 'num2': 5})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['resultado'], 15.0)
        mock_salvar.assert_called_once_with(10.0, '+', 5.0, 15.0, device_id='global')


    def test_calcular_divisao_por_zero(self):
        resp = self.client.get('/calcular', params={'num1': 10, 'operacao': '/', 'num2': 0})
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.json()['detail'], 'Divisão por zero não é permitida')


    def test_fatorial_invalido(self):
        resp = self.client.get('/avancado/fatorial', params={'numero': -1})
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(
            resp.json()['detail'], 
            'O fatorial exige um número inteiro maior ou igual a zero.',
        )


    def test_fatorial_acima_do_limite(self):
        resp = self.client.get('/avancado/fatorial', params={'numero': 171})
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(
            resp.json()['detail'],
            'O fatorial deve ser um número inteiro até 170.',
        )


    def test_fatorial_decimal_retorna_422(self):
        resp = self.client.get('/avancado/fatorial', params={'numero': 4.7})
        self.assertEqual(resp.status_code, 422)


    @patch('api.converter_moeda_api')
    def test_converter_moeda_mock(self, mock_api):
        mock_api.return_value = {
            'origem': 'USD',
            'destino': 'BRL',
            'cotacao': 5.0,
            'valor_entrada': 100.0,
            'valor_convertido': 500.0,
        }
        resp = self.client.get(
            '/moedas/converter',
            params={'valor': 100, 'moeda': 'USD', 'direcao': '2'},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['valor_convertido'], 500.0)
        mock_api.assert_called_once_with(100.0, 'USD', '2', device_id='global')

    @patch('api.limpar_historico_aritmetico')
    def test_limpar_historico_individual(self, mock_limpar):
        resp = self.client.delete('/historico/aritmetico')
        self.assertEqual(resp.status_code, 200)
        mock_limpar.assert_called_once()

    @patch('api.limpar_todos_historicos')
    def test_limpar_todos_historicos_api(self, mock_limpar_todos):
        resp = self.client.delete('/historico/todos')
        self.assertEqual(resp.status_code, 200)
        mock_limpar_todos.assert_called_once()


    def test_limpar_historico_tipo_invalido(self):
        resp = self.client.delete('/historico/qualquer_coisa')
        self.assertEqual(resp.status_code, 400)


    @patch('api.enviar_telegram')
    @patch('api.salvar_feedback')
    def test_enviar_feedback_valido(self, mock_salvar, mock_telegram):
        resp = self.client.post(
            '/feedback',
            json={'tipo': 'avaliacao', 'estrelas': 3, 'mensagem': 'Excelente!'},
        )
        self.assertEqual(resp.status_code, 200)
        mock_salvar.assert_called_once()
        mock_telegram.assert_called_once()


    def test_enviar_feedback_bug_sem_mensagem(self):
        resp = self.client.post(
            '/feedback',
            json={'tipo': 'bug', 'mensagem': ''},
        )
        self.assertEqual(resp.status_code, 400)

