import socket

PORT = 6003


def main():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Permite abrir vários receptores na mesma máquina
    skt.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    skt.bind(('', PORT))
    skt.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar
    print(f'Esperando avisos na porta {PORT}')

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
