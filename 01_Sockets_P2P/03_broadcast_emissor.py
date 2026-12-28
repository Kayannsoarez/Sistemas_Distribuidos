import socket
import time

from rede import meu_ip

# Broadcast: um único envio chega a todas as máquinas da rede local.
# O emissor não sabe quem está ouvindo, nem se há alguém.

PORT = 6003


def main():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # O sistema só deixa enviar broadcast se o programa pedir
    skt.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    skt.bind((meu_ip(), 0))  # escolhe a placa de rede por onde sai

    numero = 0
    try:
        while True:
            numero += 1
            aviso = f'aviso {numero} às {time.strftime("%H:%M:%S")}'
            skt.sendto(aviso.encode('utf-8'), ('255.255.255.255', PORT))
            print('Enviado para todos:', aviso)
            time.sleep(2)
    except KeyboardInterrupt:
        print('Emissor encerrado.')
    finally:
        skt.close()


if __name__ == '__main__':
    main()
