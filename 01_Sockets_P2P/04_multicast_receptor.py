import socket
import sys

from rede import meu_ip

PORT = 6004
GRUPOS = {'clima': '224.1.1.10', 'esportes': '224.1.1.11'}


def main():
    grupos = sys.argv[1:]
    if not grupos or any(grupo not in GRUPOS for grupo in grupos):
        print('Uso: python 04_multicast_receptor.py clima | esportes | clima esportes')
        return

    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # No Linux, um socket recebe também os grupos em que outros programas da
    # máquina entraram. A opção 49 (IP_MULTICAST_ALL) em 0 desliga isso.
    if sys.platform == 'linux':
        skt.setsockopt(socket.IPPROTO_IP, 49, 0)
    skt.bind(('', PORT))

    # Entrar no grupo é o que faz os pacotes dele chegarem aqui
    for grupo in grupos:
        skt.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                       socket.inet_aton(GRUPOS[grupo]) + socket.inet_aton(meu_ip()))
    skt.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar
    print('Ouvindo:', ', '.join(grupos))

    try:
        while True:
            try:
                data, address = skt.recvfrom(1024)
            except socket.timeout:
                continue
            print(f'{address[0]}: {data.decode("utf-8", errors="replace")}')
    except KeyboardInterrupt:
        print('Receptor encerrado.')
    finally:
        skt.close()


if __name__ == '__main__':
    main()
