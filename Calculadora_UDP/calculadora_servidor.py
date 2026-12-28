import socket
import json

HOST = ''
PORT = 6789


def calcular(pedido):
    try:
        n1 = float(pedido['n1'])
        n2 = float(pedido['n2'])
        op = pedido['op']

        print(f'| Operação: {n1} {op} {n2}')

        if op == '+':
            return n1 + n2
        elif op == '-':
            return n1 - n2
        elif op == '*':
            return n1 * n2
        elif op == '/':
            return n1 / n2
        return 'Erro: operador inválido'

    except KeyError:
        return 'Erro: campos ausentes na requisição'
    except (ValueError, TypeError):
        return 'Erro: entrada inválida de números'
    except ZeroDivisionError:
        return 'Erro: divisão por zero'


def main():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.bind((HOST, PORT))
    skt.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar
    print('--- Calculadora UDP (Servidor) ---')
    print('Esperando operações')

    try:
        while True:
            try:
                data, address = skt.recvfrom(1024)
            except socket.timeout:
                continue
            except ConnectionResetError:
                # aviso de que um cliente fechou antes de receber a resposta
                continue

            print(f'| Cliente: {address[0]} - Porta: {address[1]}')

            # Qualquer um pode mandar qualquer coisa para a porta: um pacote
            # inválido recebe um erro, mas não derruba o servidor.
            try:
                pedido = json.loads(data)
            except ValueError:
                pedido = None

            if isinstance(pedido, dict):
                response = {'id': pedido.get('id'), 'resultado': calcular(pedido)}
            else:
                response = {'id': None, 'resultado': 'Erro: requisição inválida'}

            skt.sendto(json.dumps(response).encode('utf-8'), address)

    except KeyboardInterrupt:
        print('\nServidor encerrado.')
    finally:
        skt.close()

if __name__ == '__main__':
    main()
