import json
import random
import socket
import time

# Algoritmo de Cristian: este servidor tem a hora certa, e os clientes
# perguntam a ele. O atraso da rede é simulado nos dois sentidos, porque
# na mesma máquina a resposta seria quase instantânea.

PORT = 6201
ATRASO_MAX = 0.3


def main():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.bind(('', PORT))
    skt.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar
    print(f'--- Servidor de hora na porta {PORT} ---')

    try:
        while True:
            try:
                data, address = skt.recvfrom(1024)
                numero = json.loads(data)['numero']
            except (socket.timeout, ConnectionResetError):
                continue
            except (ValueError, KeyError, TypeError):
                continue  # pacote inválido

            time.sleep(random.uniform(0, ATRASO_MAX))  # atraso da ida
            resposta = {'numero': numero, 'hora': time.time()}
            time.sleep(random.uniform(0, ATRASO_MAX))  # atraso da volta
            skt.sendto(json.dumps(resposta).encode('utf-8'), address)
            print(f'Hora enviada para {address[0]}:{address[1]}')
    except KeyboardInterrupt:
        print('Servidor encerrado.')
    finally:
        skt.close()


if __name__ == '__main__':
    main()
