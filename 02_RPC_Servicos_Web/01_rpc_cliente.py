import json
import socket
import time

HOST = '127.0.0.1'
PORT = 6101


# O servidor recebeu o pedido, mas a função deu erro lá
class ErroRemoto(Exception):
    pass


# Stub: parece um objeto comum, mas cada função chamada vira uma mensagem.
class Stub:

    def __init__(self, host, port):
        self.skt = socket.create_connection((host, port), timeout=5)
        self.linhas = self.skt.makefile('r', encoding='utf-8', newline='\n')

    # O Python chama o __getattr__ quando o objeto não tem o que foi pedido.
    # Assim stub.ler() e stub.mudar_alvo(20) funcionam sem estarem escritas aqui.
    def __getattr__(self, funcao):
        def chamar(*parametros):
            pedido = {'funcao': funcao, 'parametros': parametros}
            self.skt.sendall((json.dumps(pedido) + '\n').encode('utf-8'))
            linha = self.linhas.readline()
            if not linha:
                raise ConnectionError('o servidor fechou a conexão')
            resposta = json.loads(linha)
            if 'erro' in resposta:
                raise ErroRemoto(resposta['erro'])
            return resposta['resultado']
        return chamar


def main():
    termostato = Stub(HOST, PORT)

    print('Agora:         ', termostato.ler())
    print('Alvo em 20:    ', termostato.mudar_alvo(20))
    time.sleep(3)
    print('3 s depois:    ', termostato.ler())

    for funcao, parametros in (('mudar_alvo', [50]), ('desligar', [])):
        try:
            getattr(termostato, funcao)(*parametros)
        except ErroRemoto as erro:
            print(f'Erro em {funcao}: {erro}')


if __name__ == '__main__':
    try:
        main()
    except OSError as erro:
        print('Falha na comunicação:', erro)
