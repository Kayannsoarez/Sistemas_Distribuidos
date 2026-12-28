import json
import socket
import sys
import time
import uuid

from rede import meu_ip

# Peer Discovery: os nós se encontram sem servidor e sem saber o IP um do outro.
# Cada um se anuncia ao grupo multicast a cada 2 s. Quem ouve um anúncio novo
# acrescenta o nó na lista; quem fica 7 s sem se anunciar é dado como perdido.

GRUPO = '224.1.1.12'
PORT = 6005
INTERVALO = 2
VALIDADE = 7  # mais de 3 anúncios perdidos seguidos


def main():
    if len(sys.argv) != 2:
        print('Uso: python 05_peer_discovery.py <nome>')
        return
    nome = sys.argv[1]
    ip = meu_ip()
    meu_id = uuid.uuid4().hex  # diferencia dois nós com o mesmo nome

    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    skt.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    skt.bind(('', PORT))
    skt.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                   socket.inet_aton(GRUPO) + socket.inet_aton(ip))
    skt.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(ip))
    skt.settimeout(0.5)

    def anunciar(tipo):
        mensagem = {'tipo': tipo, 'id': meu_id, 'nome': nome}
        skt.sendto(json.dumps(mensagem).encode('utf-8'), (GRUPO, PORT))

    peers = {}  # id -> nome, IP e hora do último anúncio
    proximo_anuncio = 0

    def mostrar(evento):
        lista = ', '.join(f'{p["nome"]} ({p["ip"]})' for p in peers.values())
        print(f'{evento} | conhecidos: {lista or "nenhum"}')

    print(f'Nó {nome} procurando outros nós')
    try:
        while True:
            agora = time.monotonic()
            if agora >= proximo_anuncio:
                anunciar('estou aqui')
                proximo_anuncio = agora + INTERVALO

            for id in [id for id, p in peers.items() if agora - p['visto'] > VALIDADE]:
                perdido = peers.pop(id)
                mostrar(f'{perdido["nome"]} sumiu')

            try:
                data, address = skt.recvfrom(1024)
                mensagem = json.loads(data)
                tipo, id, nome_peer = mensagem['tipo'], mensagem['id'], mensagem['nome']
            except socket.timeout:
                continue
            except (ValueError, KeyError, TypeError):
                continue  # pacote que não é de um nó

            if id == meu_id:
                continue  # o próprio anúncio também volta pelo grupo
            if tipo == 'tchau':
                if peers.pop(id, None):
                    mostrar(f'{nome_peer} saiu')
            else:
                novo = id not in peers
                peers[id] = {'nome': nome_peer, 'ip': address[0], 'visto': time.monotonic()}
                if novo:
                    mostrar(f'{nome_peer} apareceu')
    except KeyboardInterrupt:
        anunciar('tchau')
        print('Nó encerrado.')
    finally:
        skt.close()


if __name__ == '__main__':
    main()
