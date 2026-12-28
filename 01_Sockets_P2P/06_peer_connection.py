import json
import socket
import sys
import threading

from rede import meu_ip

# Peer Connection: não existe servidor. Todo nó aceita conexões e também se
# conecta aos outros, e as mensagens vão direto de um para o outro.
# Basta conhecer um nó para entrar: ele informa os demais, e o novo nó se
# conecta a cada um. Se qualquer nó cair, os outros continuam conversando.

peers = {}  # (ip, porta) -> nome e socket de cada nó conectado
lock = threading.Lock()


def enviar(skt, mensagem):
    skt.sendall((json.dumps(mensagem) + '\n').encode('utf-8'))


# Guarda o nó que se apresentou. Quem recebeu a conexão (responder=eu) devolve a
# própria apresentação com a lista de nós. Tudo no mesmo lock, para que dois nós
# que chegam juntos se conheçam e nenhuma mensagem saia antes da apresentação.
def registrar(skt, ola, responder=None):
    address = (ola['ip'], ola['porta'])
    with lock:
        if responder:
            enviar(skt, dict(responder, peers=[a for a in peers if a != address]))
        novo = address not in peers
        peers[address] = {'nome': ola['nome'], 'skt': skt}
    if novo:
        print('* {} entrou ({}:{})'.format(ola['nome'], *address))
    return address


# Recebe as mensagens de um nó até ele sair
def ouvir(skt, linhas, address):
    nome = peers[address]['nome']
    try:
        for linha in linhas:
            print('{}: {}'.format(nome, json.loads(linha)['texto']))
    except (OSError, ValueError, KeyError, TypeError):
        pass
    # Se os dois nós se conectaram ao mesmo tempo há duas conexões, e só a
    # última está na lista; o fim da outra não significa que o nó saiu
    with lock:
        saiu = address in peers and peers[address]['skt'] is skt
        if saiu:
            del peers[address]
    skt.close()
    if saiu:
        print('* {} saiu'.format(nome))


# --- Lado que recebe a conexão

def atender(skt, eu):
    linhas = skt.makefile('r', encoding='utf-8', newline='\n')
    try:
        address = registrar(skt, json.loads(linhas.readline()), responder=eu)
    except (OSError, ValueError, KeyError, TypeError):
        skt.close()
        return
    ouvir(skt, linhas, address)


def aceitar(server, eu):
    while True:
        skt, address = server.accept()
        threading.Thread(target=atender, args=(skt, eu), daemon=True).start()


# --- Lado que inicia a conexão

def conectar(address, eu):
    pendentes = [tuple(address)]
    while pendentes:
        address = pendentes.pop()
        with lock:
            if address in peers or address == (eu['ip'], eu['porta']):
                continue
        try:
            skt = socket.create_connection(address, timeout=3)
            enviar(skt, eu)
            linhas = skt.makefile('r', encoding='utf-8', newline='\n')
            ola = json.loads(linhas.readline())
            skt.settimeout(None)
            novos = [tuple(p) for p in ola['peers']]
            address = registrar(skt, ola)
        except (OSError, ValueError, KeyError, TypeError, OverflowError) as erro:
            print('Erro ao conectar em {}:{} ({})'.format(*address, erro))
            continue
        threading.Thread(target=ouvir, args=(skt, linhas, address), daemon=True).start()
        pendentes += novos


def main():
    try:
        nome, porta = sys.argv[1], int(sys.argv[2])
        ip, porta_conhecido = sys.argv[3].split(':') if len(sys.argv) > 3 else (None, 0)
        conhecido = (ip, int(porta_conhecido))
    except (IndexError, ValueError):
        print('Uso: python 06_peer_connection.py <nome> <porta> [ip:porta de um nó conhecido]')
        return

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('', porta))
    server.listen()

    eu = {'nome': nome, 'ip': meu_ip(), 'porta': porta}
    print('Nó {} em {}:{} (Ctrl+C para sair)'.format(nome, eu['ip'], porta))
    threading.Thread(target=aceitar, args=(server, eu), daemon=True).start()
    if ip:
        conectar(conhecido, eu)

    try:
        while True:
            texto = input('').strip()
            if not texto:
                continue
            with lock:
                destinos = [p['skt'] for p in peers.values()]
            for skt in destinos:
                try:
                    enviar(skt, {'texto': texto})
                except OSError:
                    pass  # a thread que ouve esse nó cuida da remoção
    except (KeyboardInterrupt, EOFError):
        print('Nó encerrado.')


if __name__ == '__main__':
    main()
