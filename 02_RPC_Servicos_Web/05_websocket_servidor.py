import json

from websockets.exceptions import ConnectionClosed
from websockets.sync.server import serve

from termostato import Termostato

# WebSocket: começa como um pedido HTTP e vira uma conexão que fica aberta.
# Os dois lados enviam quando quiserem, então o servidor manda a temperatura
# a cada segundo sem o cliente perguntar.

PORT = 6105

termostato = Termostato()


def mudar_alvo(mensagem):
    try:
        termostato.mudar_alvo(json.loads(mensagem)['alvo'])
        return {}
    except (ValueError, KeyError, TypeError) as erro:
        return {'erro': str(erro)}


# Roda em uma thread para cada cliente
def atender(ws):
    print('Cliente conectado')
    try:
        while True:
            ws.send(json.dumps(termostato.ler()))
            # Espera até 1 s por um comando; se não vier, envia outra leitura
            try:
                resposta = mudar_alvo(ws.recv(timeout=1))
                if resposta:
                    ws.send(json.dumps(resposta))
            except TimeoutError:
                pass
    except ConnectionClosed:
        print('Cliente saiu')


if __name__ == '__main__':
    print(f'--- Servidor WebSocket na porta {PORT} ---')
    try:
        with serve(atender, '127.0.0.1', PORT) as server:
            server.serve_forever()
    except KeyboardInterrupt:
        print('Servidor encerrado.')
