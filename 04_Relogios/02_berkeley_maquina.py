import json
import socket
import sys
import threading

from relogio import Relogio, formatar

HOST = '127.0.0.1'
PORT = 6202


def enviar(skt, mensagem):
    skt.sendall((json.dumps(mensagem) + '\n').encode('utf-8'))


# Responde ao coordenador (roda em thread separada)
def atender(skt, relogio):
    try:
        for linha in skt.makefile('r', encoding='utf-8', newline='\n'):
            mensagem = json.loads(linha)
            if 'ajuste' in mensagem:
                antes = formatar(relogio.agora())
                relogio.ajustar(mensagem['ajuste'])
                # Um sistema real não volta a hora de uma vez, porque um arquivo
                # poderia parecer criado no futuro: ele atrasa o relógio aos poucos
                print(f'{antes} -> {formatar(relogio.agora())} (ajuste {mensagem["ajuste"]:+.3f} s)')
            else:
                enviar(skt, {'hora': relogio.agora()})
    except OSError:
        pass
    print('O coordenador fechou a conexão.')


def main():
    try:
        nome, relogio = sys.argv[1], Relogio(float(sys.argv[2]))
    except (IndexError, ValueError):
        print('Uso: python 02_berkeley_maquina.py <nome> <erro do relógio em segundos>')
        return
    try:
        skt = socket.create_connection((HOST, PORT))
        enviar(skt, {'nome': nome})
    except OSError as erro:
        print('Erro ao conectar:', erro)
        return
    print(f'{nome}: meu relógio marca {formatar(relogio.agora())}')

    thread = threading.Thread(target=atender, args=(skt, relogio), daemon=True)
    thread.start()
    try:
        while thread.is_alive():
            thread.join(1)  # espera de 1 em 1 s para o Ctrl+C funcionar
    except KeyboardInterrupt:
        print('Máquina encerrada.')


if __name__ == '__main__':
    main()
