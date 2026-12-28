import socket
import json
import time

HOST = '127.0.0.1'
PORT = 6789
TIMEOUT = 1


# O UDP não garante entrega nem ordem. Cada pedido leva um id, e só vale a
# resposta com o mesmo id: a que chega atrasada, de uma conta anterior, é ignorada.
def calcular(skt, request):
    skt.sendto(json.dumps(request).encode('utf-8'), (HOST, PORT))
    limite = time.monotonic() + TIMEOUT

    while True:
        restante = limite - time.monotonic()
        if restante <= 0:
            raise socket.timeout
        skt.settimeout(restante)
        data, address = skt.recvfrom(1024)
        response = json.loads(data)
        if response['id'] == request['id']:
            return response['resultado'], address


def main():
    print('--- Calculadora UDP (Cliente) ---')

    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    pedido = 0

    try:
        while True:
            number1 = input('Digite o número 1: ')
            operacao = input('Digite a operação (+ - * /): ').strip()
            number2 = input('Digite o número 2: ')

            pedido += 1
            request = {'id': pedido, 'n1': number1, 'n2': number2, 'op': operacao}

            try:
                resultado, (server, port) = calcular(skt, request)
                print(f'Resultado: {resultado}')
                print(f'| Servidor: {server} - Porta: {port}')
            except socket.timeout:
                print('Tempo excedido — servidor não respondeu')
            except ConnectionResetError:
                print('Servidor fora do ar')

            continuar = input('Deseja realizar outra operação? (s/n): ').strip()
            if continuar not in ('s', 'S'):
                print('Encerrando cliente.')
                break
    except (KeyboardInterrupt, EOFError):
        print('\nEncerrando cliente.')
    finally:
        skt.close()

if __name__ == '__main__':
    main()
