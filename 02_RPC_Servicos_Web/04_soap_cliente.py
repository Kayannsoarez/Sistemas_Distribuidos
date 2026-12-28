import time

import requests
from lxml import etree
from zeep import Client
from zeep.exceptions import Fault
from zeep.plugins import HistoryPlugin

WSDL = 'http://127.0.0.1:6104/?wsdl'


def main():
    # O zeep lê o WSDL e cria as funções Ler e MudarAlvo sozinho
    historico = HistoryPlugin()  # guarda o último XML trocado
    termostato = Client(WSDL, plugins=[historico]).service

    def mostrar(titulo, leitura):
        print(f'{titulo:12} {leitura.temperatura} °C (alvo {leitura.alvo})')

    mostrar('Agora:', termostato.Ler())
    mostrar('Alvo em 20:', termostato.MudarAlvo(alvo=20))
    print('\nXML enviado:')
    print(etree.tostring(historico.last_sent['envelope'], pretty_print=True, encoding='unicode'))
    print('XML recebido:')
    print(etree.tostring(historico.last_received['envelope'], pretty_print=True, encoding='unicode'))
    time.sleep(3)
    mostrar('3 s depois:', termostato.Ler())

    try:
        termostato.MudarAlvo(alvo=50)
    except Fault as erro:
        print('Erro em MudarAlvo:', erro.message)


if __name__ == '__main__':
    try:
        main()
    except requests.ConnectionError:
        print('Falha na comunicação: o servidor não está rodando.')
