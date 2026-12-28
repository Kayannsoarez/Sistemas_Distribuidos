import socket

HOST = '127.0.0.1'
PORT = 6002


def main():
    try:
        skt = socket.create_connection((HOST, PORT))
    except OSError as erro:
        print('Erro ao conectar:', erro)
        return

    print('Conectado. Comandos: GUARDAR <nome> <valor> | LER <nome> | APAGAR <nome> | LISTAR | SAIR')
    with skt, skt.makefile('r', encoding='utf-8', newline='\n') as linhas:
        try:
            while True:
                comando = input('> ').strip()
                if comando.upper() == 'SAIR':
                    break
                if not comando:
                    continue
                skt.sendall((comando + '\n').encode('utf-8'))
                resposta = linhas.readline()
                if not resposta:
                    print('O servidor fechou a conexão.')
                    break
                print(resposta.strip())
        except (KeyboardInterrupt, EOFError):
            pass
        except OSError:
            print('Conexão perdida.')


if __name__ == '__main__':
    main()
