import random
import socket

# UDP: cada mensagem é um pacote solto, sem conexão e sem garantia de entrega.
# Na mesma máquina quase nada se perde, então este servidor ignora de propósito
# parte dos pacotes, para mostrar como o cliente lida com a perda.

HOST = ''
PORT = 6001
PERDA = 0.4  # chance de "perder" cada pacote


def main():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.bind((HOST, PORT))
    skt.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar
    print(f'--- Servidor UDP na porta {PORT} ---')

    try:
        while True:
            try:
                data, address = skt.recvfrom(1024)
            except socket.timeout:
                continue
            except ConnectionResetError:
                continue  # um cliente fechou antes de receber a resposta

            if random.random() < PERDA:
                print(f'{address[1]}: pacote perdido')
                continue

            texto = data.decode('utf-8', errors='replace')
            print(f'{address[1]}: {texto}')
            skt.sendto(texto.upper().encode('utf-8'), address)
    except KeyboardInterrupt:
        print('Servidor encerrado.')
    finally:
        skt.close()


if __name__ == '__main__':
    main()
