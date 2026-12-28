import socket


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
