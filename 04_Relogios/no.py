import json
import socket
import sys
import threading

NOS = ['P1', 'P2', 'P3']

AJUDA = '''Comandos:
e <texto>    evento local
P2 <texto>   envia uma mensagem ao P2 (ou P1, P3)'''


# Parte comum ao Lamport e ao vetorial: um nó que faz eventos e troca mensagens.
# O que muda é o relógio, que precisa ter:
#   evento()          conta um evento deste nó e devolve o valor do relógio
#   receber(valor)    junta o relógio que veio na mensagem e devolve um comentário
class No:

    def __init__(self, nome, relogio, porta_base):
        self.nome = nome
        self.relogio = relogio
        self.porta_base = porta_base
        self.lock = threading.Lock()  # um evento por vez mexe no relógio
        self.skt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.skt.bind(('127.0.0.1', self.porta(nome)))

    def porta(self, nome):
        return self.porta_base + NOS.index(nome)

    def mostrar(self, texto):
        print(f'{self.relogio}  {texto}')

    def enviar(self, destino, texto):
        with self.lock:
            # A mensagem leva o relógio junto: é assim que um nó sabe do outro
            mensagem = {'de': self.nome, 'texto': texto, 'relogio': self.relogio.evento()}
            self.skt.sendto(json.dumps(mensagem).encode('utf-8'), ('127.0.0.1', self.porta(destino)))
            self.mostrar(f'enviei para {destino}: {texto}')

    # Roda em thread separada
    def ouvir(self):
        while True:
            try:
                data, address = self.skt.recvfrom(2048)
                mensagem = json.loads(data)
                with self.lock:
                    comentario = self.relogio.receber(mensagem['relogio'])
                    self.mostrar('recebi de {}: {}{}'.format(mensagem['de'], mensagem['texto'], comentario))
            except (OSError, ValueError, KeyError, TypeError):
                pass  # nó de destino desligado ou pacote inválido

    def iniciar(self):
        print(f'Nó {self.nome}\n{AJUDA}\n')
        threading.Thread(target=self.ouvir, daemon=True).start()
        try:
            while True:
                comando, _, texto = input('').strip().partition(' ')
                if comando.lower() == 'e':
                    with self.lock:
                        self.relogio.evento()
                        self.mostrar(f'evento local: {texto}')
                elif comando.upper() in NOS and comando.upper() != self.nome:
                    self.enviar(comando.upper(), texto)
                elif comando:
                    print(AJUDA)
        except (KeyboardInterrupt, EOFError):
            print('Nó encerrado.')


# Lê o nome do nó na linha de comando
def nome_do_no():
    if len(sys.argv) == 2 and sys.argv[1].upper() in NOS:
        return sys.argv[1].upper()
    print(f'Uso: python {sys.argv[0]} P1 | P2 | P3')
    sys.exit(1)
