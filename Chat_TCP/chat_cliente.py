import socket
import threading

char_format = 'utf-8'
encerrado = threading.Event()


# Cada mensagem termina em '\n', para o outro lado saber onde ela acaba
def enviar(client_socket, texto):
    client_socket.sendall((texto + '\n').encode(char_format))


# Recebe mensagens do servidor e exibe no terminal (roda em thread separada)
def receber(linhas):
    try:
        for linha in linhas:
            print(linha.rstrip('\n'))
    except OSError:
        pass
    if not encerrado.is_set():
        encerrado.set()
        print('Conexão encerrada. Aperte Enter para sair.')


# Lê o que o usuário digita e envia ao servidor
def escrever(client_socket):
    while not encerrado.is_set():
        try:
            text = input('').strip()
        except (KeyboardInterrupt, EOFError):
            text = '/SAIR'

        if encerrado.is_set() or not text:
            continue

        if text == '/NICK':
            novonick = input('Novo apelido: ').strip()
            if not novonick:
                print('Apelido inválido.')
                continue
            text = '/NICK ' + novonick

        if text == '/SAIR':
            encerrado.set()
        try:
            enviar(client_socket, text)
        except OSError:
            break


# Negocia o apelido com o servidor. Devolve True se entrou no chat.
def entrar(client_socket, linhas, nickname):
    for linha in linhas:
        msg = linha.rstrip('\n')
        if msg == 'NICK':
            enviar(client_socket, nickname)
        elif msg.startswith('NICK_INVALIDO:'):
            print(msg)
            enviar(client_socket, input('Digite outro apelido: ').strip())
        elif msg == 'CONECTADO':
            return True
        else:
            print(msg)  # servidor lotado
            return False
    print('O servidor fechou a conexão.')
    return False


# Ponto de entrada: solicita comando inicial ao usuário
def main():
    print('Bem Vindo - uCHAT\nDigite /ENTRAR para iniciar')
    if input('').strip() != '/ENTRAR':
        print('Comando não reconhecido. Use /ENTRAR para conectar.')
        return

    print("Login no uCHAT: informe IP do servidor, porta e apelido.")
    server_ip = input("IP_Servidor: ").strip()
    port     = input("Porta: ").strip()
    nickname = input("Apelido: ").strip()

    try:
        client_socket = socket.create_connection((server_ip, int(port)))
    except (OSError, ValueError, OverflowError) as e:
        print('Erro ao conectar:', e)
        return

    linhas = client_socket.makefile('r', encoding=char_format, errors='replace', newline='\n')
    try:
        if entrar(client_socket, linhas, nickname):
            print('Conectado ao chat! Digite /USUARIOS, /NICK <apelido> ou /SAIR.')
            rcve_thread = threading.Thread(target=receber, args=(linhas,), daemon=True)
            rcve_thread.start()
            escrever(client_socket)
            rcve_thread.join(2)  # espera a despedida do servidor
    except OSError as e:
        print('Conexão perdida:', e)
    finally:
        client_socket.close()


if __name__ == '__main__':
    main()
