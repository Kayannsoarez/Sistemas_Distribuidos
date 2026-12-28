import time

import requests

URL = 'http://127.0.0.1:6103/termostatos'


def pedir(verbo, caminho='', dados=None):
    resposta = requests.request(verbo, URL + caminho, json=dados, timeout=5)
    print(f'{verbo:6} /termostatos{caminho:14} -> {resposta.status_code} {resposta.text.strip()}')


def main():
    pedir('GET', '/sala')
    pedir('PUT', '/sala/alvo', {'alvo': 20})
    time.sleep(3)
    pedir('GET', '/sala')
    pedir('PUT', '/sala/alvo', {'alvo': 50})

    pedir('POST', dados={'nome': 'quarto'})
    pedir('GET')
    pedir('DELETE', '/quarto')
    pedir('GET', '/quarto')


if __name__ == '__main__':
    try:
        main()
    except requests.ConnectionError:
        print('Falha na comunicação: o servidor não está rodando.')
