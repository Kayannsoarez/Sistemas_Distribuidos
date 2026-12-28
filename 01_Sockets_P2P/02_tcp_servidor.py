import socket
import threading

# TCP: existe uma conexão, e os bytes chegam todos e na ordem.
# O servidor cria uma thread para cada cliente. Todos usam a mesma agenda,
# então o que um cliente guarda os outros conseguem ler.

HOST = ''
PORT = 6002

AJUDA = 'Comandos: GUARDAR <nome> <valor> | LER <nome> | APAGAR <nome> | LISTAR | SAIR'

agenda = {}
lock = threading.Lock()  # uma thread por vez mexe na agenda


def executar(linha):
    partes = linha.split(maxsplit=2)
    comando = partes[0].upper() if partes else ''

    with lock:
        if comando == 'GUARDAR' and len(partes) == 3:
            agenda[partes[1]] = partes[2]
            return 'ok'
        elif comando == 'LER' and len(partes) == 2:
            return agenda.get(partes[1], 'não encontrado')
        elif comando == 'APAGAR' and len(partes) == 2:
            return 'ok' if agenda.pop(partes[1], None) is not None else 'não encontrado'
        elif comando == 'LISTAR':
            return ', '.join(agenda) or 'agenda vazia'
    return AJUDA


# O TCP não separa as mensagens: cada uma termina em '\n', e o makefile
# junta os bytes até completar uma linha.
def atender(cliente, address):
    print('Conectou:', address)
    try:
        with cliente, cliente.makefile('r', encoding='utf-8', errors='replace', newline='\n') as linhas:
            for linha in linhas:
                linha = linha.strip()  # tira o '\n' do final
                print(f'{address[1]}: {linha}')
                cliente.sendall((executar(linha) + '\n').encode('utf-8'))
    except OSError:
        pass  # conexão perdida
    print('Saiu:', address)


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    server.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar
    print(f'--- Servidor TCP na porta {PORT} ---')

    try:
        while True:
            try:
                cliente, address = server.accept()
            except socket.timeout:
                continue
            cliente.settimeout(None)
            threading.Thread(target=atender, args=(cliente, address), daemon=True).start()
    except KeyboardInterrupt:
        print('Servidor encerrado.')
    finally:
        server.close()


if __name__ == '__main__':
    main()
