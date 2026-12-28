import json
import socket
import threading

from termostato import Termostato

# RPC (Remote Procedure Call) feito do zero: o cliente manda o nome da função e
# os parâmetros, o servidor executa e devolve o resultado. As bibliotecas de RPC
# fazem isto por baixo.

HOST = '127.0.0.1'
PORT = 6101

termostato = Termostato()

# Só estas funções podem ser chamadas de fora
FUNCOES = {'ler': termostato.ler, 'mudar_alvo': termostato.mudar_alvo}


def executar(pedido):
    try:
        funcao = FUNCOES[pedido['funcao']]
    except KeyError:
        return {'erro': 'função não existe'}
    try:
        return {'resultado': funcao(*pedido['parametros'])}
    except (ValueError, TypeError, KeyError) as erro:
        # O erro acontece aqui, mas quem precisa saber é o cliente
        return {'erro': str(erro)}


# Uma thread por cliente. Cada mensagem é um JSON terminado em '\n'.
def atender(cliente):
    try:
        with cliente, cliente.makefile('r', encoding='utf-8', newline='\n') as linhas:
            for linha in linhas:
                resposta = executar(json.loads(linha))
                print('Recebido:', linha.strip())
                cliente.sendall((json.dumps(resposta) + '\n').encode('utf-8'))
    except (OSError, ValueError, TypeError):
        pass  # conexão perdida ou mensagem inválida


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    server.settimeout(1)  # acorda a cada 1 s para o Ctrl+C funcionar
    print(f'--- Servidor RPC na porta {PORT} ---')
    try:
        while True:
            try:
                cliente, address = server.accept()
            except socket.timeout:
                continue
            cliente.settimeout(None)
            threading.Thread(target=atender, args=(cliente,), daemon=True).start()
    except KeyboardInterrupt:
        print('Servidor encerrado.')


if __name__ == '__main__':
    main()
