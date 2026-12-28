import socket
import threading

port = 1819
char_format = 'utf-8'
MAX_CLIENTES = 4

# apelido -> socket de cada cliente conectado
clientes = {}
lock = threading.Lock()


# O TCP entrega um fluxo de bytes, sem separar as mensagens: duas enviadas em
# seguida podem chegar grudadas. Por isso cada mensagem termina em '\n'.
def enviar(client, texto):
    try:
        client.sendall((texto + '\n').encode(char_format))
    except OSError:
        pass  # cliente caiu; a thread dele cuida da remoção


# Envia uma mensagem para todos os clientes conectados
def broadcast(texto):
    with lock:
        destinos = list(clientes.values())
    for client in destinos:
        enviar(client, texto)


# Troca o apelido de um cliente, verificando se o novo já está em uso
def novo_nick(client, nickname, novonick):
    with lock:
        duplicado = novonick in clientes
        if not duplicado:
            clientes[novonick] = clientes.pop(nickname)
    if duplicado:
        enviar(client, 'ERRO: Apelido "{}" já está em uso.'.format(novonick))
        return nickname
    broadcast('{} mudou o apelido para {}'.format(nickname, novonick))
    return novonick


# Pede o apelido até receber um que esteja livre. Devolve None se não entrar.
def entrar(client, linhas):
    enviar(client, 'NICK')
    for linha in linhas:
        nickname = linha.strip()
        # Testa e reserva a vaga no mesmo lock, para dois clientes
        # não pegarem o mesmo apelido ou a última vaga ao mesmo tempo
        with lock:
            lotado = len(clientes) >= MAX_CLIENTES
            livre = nickname != '' and nickname not in clientes
            if livre and not lotado:
                clientes[nickname] = client
        if lotado:
            enviar(client, 'LOTADO: Servidor cheio (máx. {} clientes).'.format(MAX_CLIENTES))
            return None
        if livre:
            enviar(client, 'CONECTADO')
            return nickname
        enviar(client, 'NICK_INVALIDO: Apelido "{}" vazio ou já em uso.'.format(nickname))
    return None


# Atende um cliente do começo ao fim (roda em uma thread por cliente)
def handle(client, addr):
    nickname = None
    linhas = client.makefile('r', encoding=char_format, errors='replace', newline='\n')
    try:
        nickname = entrar(client, linhas)
        if nickname is None:
            return
        print("Conectado: {} ({})".format(nickname, addr))
        broadcast('{} entrou no chat!'.format(nickname))

        # O for termina sozinho quando o cliente fecha a conexão
        for linha in linhas:
            texto = linha.strip()
            if texto == '/SAIR':
                enviar(client, 'Você saiu do chat.')
                break
            elif texto == '/USUARIOS':
                with lock:
                    lista = ', '.join(clientes)
                enviar(client, 'Usuários conectados: {}'.format(lista))
            elif texto.startswith('/NICK '):
                nickname = novo_nick(client, nickname, texto[6:].strip())
            elif texto.startswith('/'):
                enviar(client, 'Comando inválido. Comandos: /USUARIOS /NICK <apelido> /SAIR')
            elif texto:
                # Quem põe o apelido é o servidor: o cliente não fala no nome de outro
                broadcast('{}: {}'.format(nickname, texto))
    except OSError:
        pass  # conexão perdida
    finally:
        if nickname is not None:
            with lock:
                clientes.pop(nickname, None)
            broadcast('{} saiu do chat.'.format(nickname))
            print('{} saiu.'.format(nickname))
        linhas.close()
        client.close()


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('', port))
    server.listen()
    server.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar

    print("Servidor Online!")
    print("IP Servidor:", socket.gethostbyname(socket.gethostname()), "Porta:", port)

    try:
        while True:
            try:
                client, addr = server.accept()
            except socket.timeout:
                continue
            client.settimeout(None)
            print("Tentativa de conexão de {}".format(addr))
            threading.Thread(target=handle, args=(client, addr), daemon=True).start()
    except KeyboardInterrupt:
        print('\nServidor encerrado.')
    finally:
        server.close()


if __name__ == '__main__':
    main()
