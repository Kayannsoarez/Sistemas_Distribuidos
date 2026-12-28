import json
import threading

from websockets.exceptions import ConnectionClosed
from websockets.sync.client import connect

URL = 'ws://127.0.0.1:6105'


# Mostra tudo que o servidor envia (roda em thread separada)
def receber(ws):
    for mensagem in ws:
        dados = json.loads(mensagem)
        if 'erro' in dados:
            print('Erro:', dados['erro'])
        else:
            print('{} °C (alvo {})'.format(dados['temperatura'], dados['alvo']))
    print('Conexão encerrada.')


def main():
    with connect(URL) as ws:
        print('Digite um novo alvo a qualquer momento (Enter vazio para sair)')
        threading.Thread(target=receber, args=(ws,), daemon=True).start()
        try:
            while True:
                texto = input('').strip()
                if not texto:
                    break
                alvo = int(texto) if texto.isdigit() else texto
                ws.send(json.dumps({'alvo': alvo}))
        except (KeyboardInterrupt, EOFError, ConnectionClosed):
            pass


if __name__ == '__main__':
    try:
        main()
    except OSError as erro:
        print('Falha na comunicação:', erro)
