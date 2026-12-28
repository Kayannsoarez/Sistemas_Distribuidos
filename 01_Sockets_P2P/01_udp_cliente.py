import socket

HOST = '127.0.0.1'
PORT = 6001
TENTATIVAS = 5


# O UDP não avisa que um pacote se perdeu. Quem percebe é o cliente: se a
# resposta não chega em 0,5 s, ele envia de novo. Cada pedido tem um número,
# para uma resposta atrasada não ser confundida com a do pedido atual.
def pedir(skt, numero, texto):
    pedido = f'{numero}:{texto}'
    for tentativa in range(1, TENTATIVAS + 1):
        skt.sendto(pedido.encode('utf-8'), (HOST, PORT))
        try:
            while True:
                data, address = skt.recvfrom(1024)
                numero_resposta, resposta = data.decode('utf-8').split(':', 1)
                if numero_resposta == str(numero):
                    return resposta, tentativa
        except (socket.timeout, ConnectionResetError):
            print(f'  tentativa {tentativa}: sem resposta')
    return None, TENTATIVAS


def main():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.settimeout(0.5)
    print('--- Cliente UDP --- (Enter vazio para sair)')

    numero = 0
    try:
        while True:
            texto = input('Texto: ').strip()
            if not texto:
                break
            numero += 1
            resposta, tentativa = pedir(skt, numero, texto)
            if resposta is None:
                print('Desisti: o servidor não respondeu.')
            else:
                print(f'Resposta: {resposta} (tentativa {tentativa})')
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        skt.close()


if __name__ == '__main__':
    main()
