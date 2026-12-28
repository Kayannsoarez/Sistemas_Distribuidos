import json
import socket
import statistics
import sys
import threading
import time

from relogio import Relogio, formatar

# Algoritmo de Berkeley: ninguém tem a hora certa. O coordenador pergunta a hora
# de todas as máquinas, calcula a média (a dele entra na conta) e manda para
# cada uma o quanto ela deve ajustar. Todas ficam iguais entre si, mesmo que
# não seja a hora real.

PORT = 6202
INTERVALO = 5
LIMITE = 60  # quem estiver mais longe que isso da maioria não entra na média

maquinas = {}  # nome -> socket e arquivo de leitura
lock = threading.Lock()


# Aceita as máquinas que chegam (roda em thread separada)
def aceitar(server):
    while True:
        skt, address = server.accept()
        skt.settimeout(2)
        try:
            linhas = skt.makefile('r', encoding='utf-8', newline='\n')
            nome = str(json.loads(linhas.readline())['nome'])
        except (OSError, ValueError, KeyError, TypeError):
            skt.close()
            continue
        with lock:
            repetido = nome in maquinas or nome == 'coordenador'
            if not repetido:
                maquinas[nome] = (skt, linhas)
        if repetido:
            linhas.close()  # a conexão só fecha depois que os dois são fechados
            skt.close()
        else:
            print(f'* {nome} entrou')


def enviar(skt, mensagem):
    skt.sendall((json.dumps(mensagem) + '\n').encode('utf-8'))


# Diferença entre o relógio da máquina e o do coordenador
def medir_diferenca(skt, linhas, relogio):
    inicio = time.monotonic()
    enviar(skt, {'pedido': 'hora'})
    hora = json.loads(linhas.readline())['hora']
    rtt = time.monotonic() - inicio
    return hora + rtt / 2 - relogio.agora()


def rodada(relogio):
    with lock:
        conectadas = dict(maquinas)
    diferencas = {'coordenador': 0.0}
    for nome, (skt, linhas) in conectadas.items():
        try:
            diferencas[nome] = medir_diferenca(skt, linhas, relogio)
        except (OSError, ValueError, KeyError, TypeError):
            with lock:
                del maquinas[nome]
            skt.close()
            print(f'* {nome} saiu')
    if len(diferencas) == 1:
        print('Nenhuma máquina conectada.')
        return

    # Um relógio muito errado estragaria a média. A mediana mostra onde está a
    # maioria, e quem está longe dela fica fora da conta, mas também é ajustado.
    mediana = statistics.median_low(diferencas.values())
    validas = [d for d in diferencas.values() if abs(d - mediana) <= LIMITE]
    media = sum(validas) / len(validas)

    print(f'\nHora combinada: {formatar(relogio.agora() + media)}')
    for nome, diferenca in diferencas.items():
        ajuste = media - diferenca
        fora = ' (fora da média)' if abs(diferenca - mediana) > LIMITE else ''
        print(f'  {nome:12} diferença {diferenca:+8.3f} s, ajuste {ajuste:+8.3f} s{fora}')
        if nome == 'coordenador':
            continue
        try:
            enviar(conectadas[nome][0], {'ajuste': ajuste})
        except OSError:
            pass  # a próxima rodada percebe que ela saiu
    relogio.ajustar(media)


def main():
    try:
        relogio = Relogio(float(sys.argv[1]) if len(sys.argv) > 1 else 0)
    except ValueError:
        print('Uso: python 02_berkeley_coordenador.py [erro do relógio em segundos]')
        return
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('', PORT))
    server.listen()
    print(f'--- Coordenador na porta {PORT}, uma rodada a cada {INTERVALO} s ---')
    threading.Thread(target=aceitar, args=(server,), daemon=True).start()

    try:
        while True:
            time.sleep(INTERVALO)
            rodada(relogio)
    except KeyboardInterrupt:
        print('Coordenador encerrado.')


if __name__ == '__main__':
    main()
