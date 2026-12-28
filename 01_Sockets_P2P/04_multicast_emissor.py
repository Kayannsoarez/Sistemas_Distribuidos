import random
import socket
import time

from rede import meu_ip

# Multicast: o envio vai para um grupo (endereços 224.0.0.0 a 239.255.255.255),
# e só recebe quem entrou nele. No broadcast, todos recebem, queiram ou não.

PORT = 6004
GRUPOS = {'clima': '224.1.1.10', 'esportes': '224.1.1.11'}


def main():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(meu_ip()))
    # TTL 1: o pacote não passa do roteador, fica na rede local
    skt.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)

    try:
        while True:
            noticias = {'clima': f'{random.randint(22, 34)} °C em Fortaleza',
                        'esportes': f'placar {random.randint(0, 4)} x {random.randint(0, 4)}'}
            for grupo, noticia in noticias.items():
                skt.sendto(noticia.encode('utf-8'), (GRUPOS[grupo], PORT))
                print(f'Enviado ao grupo {grupo}: {noticia}')
            time.sleep(2)
    except KeyboardInterrupt:
        print('Emissor encerrado.')
    finally:
        skt.close()


if __name__ == '__main__':
    main()
