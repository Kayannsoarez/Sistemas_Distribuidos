import json
import random
import socket
import sys
import time

from relogio import Relogio, formatar

HOST = '127.0.0.1'
PORT = 6201
PERGUNTAS = 6


# Devolve quanto o relógio precisa andar e o tempo de ida e volta (RTT).
# Quando a resposta chega, a hora que veio nela já passou. Cristian supõe que a
# volta demorou metade do RTT; o erro dessa conta é de no máximo RTT/2.
def perguntar(skt, relogio, numero):
    inicio = time.monotonic()
    skt.sendto(json.dumps({'numero': numero}).encode('utf-8'), (HOST, PORT))
    while True:
        data, address = skt.recvfrom(1024)
        rtt = time.monotonic() - inicio
        resposta = json.loads(data)
        if resposta['numero'] == numero:  # ignora resposta atrasada
            hora_certa = resposta['hora'] + rtt / 2
            return hora_certa - relogio.agora(), rtt


def main():
    try:
        erro = float(sys.argv[1]) if len(sys.argv) > 1 else random.uniform(-30, 30)
    except ValueError:
        print('Uso: python 01_cristian_cliente.py [erro do relógio em segundos]')
        return
    relogio = Relogio(erro)
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.settimeout(2)
    print(f'Meu relógio: {formatar(relogio.agora())} (errado em {relogio.erro:+.3f} s)\n')

    # O atraso varia a cada pergunta. A de menor RTT é a mais confiável.
    melhor = None
    for numero in range(1, PERGUNTAS + 1):
        try:
            ajuste, rtt = perguntar(skt, relogio, numero)
        except (socket.timeout, ConnectionResetError):
            print(f'Pergunta {numero}: sem resposta')
            continue
        print(f'Pergunta {numero}: ajuste {ajuste:+.3f} s, RTT {rtt * 1000:.0f} ms')
        if melhor is None or rtt < melhor[1]:
            melhor = (ajuste, rtt)
    skt.close()

    if melhor is None:
        print('O servidor de hora não respondeu.')
        return
    ajuste, rtt = melhor
    relogio.ajustar(ajuste)
    print(f'\nUsei a de menor RTT ({rtt * 1000:.0f} ms): ajuste de {ajuste:+.3f} s')
    print(f'Meu relógio: {formatar(relogio.agora())} '
          f'(sobrou {relogio.erro * 1000:+.0f} ms de erro, o limite é {rtt * 500:.0f} ms)')


if __name__ == '__main__':
    main()
