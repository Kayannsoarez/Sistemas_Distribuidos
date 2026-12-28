import socket
import struct

# Grupo multicast usado na descoberta dos equipamentos
GRUPO = '224.1.1.1'
PORTA_GRUPO = 5007


# Descobre o IP desta máquina na rede (o connect em UDP não envia nada)
def meu_ip():
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        skt.connect(('8.8.8.8', 80))
        return skt.getsockname()[0]
    except OSError:
        return '127.0.0.1'
    finally:
        skt.close()


# ========================= GRUPO MULTICAST ========================= #

# Cria um socket UDP que recebe tudo que for enviado ao grupo
def entrar_no_grupo(ip):
    skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Permite vários processos na mesma porta, todos na mesma máquina
    skt.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    skt.bind(('', PORTA_GRUPO))
    skt.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                   socket.inet_aton(GRUPO) + socket.inet_aton(ip))
    skt.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(ip))
    return skt


def enviar_ao_grupo(skt, mensagem):
    skt.sendto(mensagem.SerializeToString(), (GRUPO, PORTA_GRUPO))


# =============================== TCP =============================== #
# O TCP não separa as mensagens e o Protocol Buffers não diz onde uma termina.
# Por isso cada mensagem vai com 4 bytes na frente, que dizem o tamanho dela.

def enviar(skt, mensagem):
    dados = mensagem.SerializeToString()
    skt.sendall(struct.pack('!I', len(dados)) + dados)


# Lê exatamente n bytes, mesmo que cheguem em pedaços
def ler_bytes(skt, n):
    dados = b''
    while len(dados) < n:
        parte = skt.recv(n - len(dados))
        if not parte:
            raise ConnectionError('conexão fechada')
        dados += parte
    return dados


# Preenche a mensagem com os dados recebidos
def receber(skt, mensagem):
    tamanho, = struct.unpack('!I', ler_bytes(skt, 4))
    if tamanho > 4096:
        raise ConnectionError('mensagem grande demais')
    mensagem.ParseFromString(ler_bytes(skt, tamanho))
    return mensagem
