import socket
import threading
import time

from google.protobuf.message import DecodeError

import comunicacao
import smart_obj_pb2 as SmartObject


# Parte comum a todos os equipamentos: identificação e conversa com o Gateway.
# Cada equipamento muda só o ler_status e, se for atuador, o executar.
class Equipamento:

    def __init__(self, nome, type, intervalo):
        self.nome = nome
        self.type = type
        self.intervalo = intervalo  # segundos entre dois envios de status
        self.gateways = []
        self.lock = threading.Lock()

        self.ip = comunicacao.meu_ip()
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(('', 0))  # porta 0: o sistema escolhe uma livre
        self.server.listen()
        self.porta = self.server.getsockname()[1]
        self.grupo = comunicacao.entrar_no_grupo(self.ip)

    # Devolve o texto com o estado atual do equipamento
    def ler_status(self):
        raise NotImplementedError

    # Executa o comando e devolve a mensagem de erro ('' se deu certo)
    def executar(self, comando):
        return 'este equipamento não aceita comandos'

    # --- Identificação (UDP multicast)

    def identificar(self):
        mensagem = SmartObject.MensagemGrupo()
        mensagem.identificacao.nome = self.nome
        mensagem.identificacao.type = self.type
        mensagem.identificacao.ip = self.ip
        mensagem.identificacao.porta = self.porta
        comunicacao.enviar_ao_grupo(self.grupo, mensagem)

    # Responde sempre que um Gateway pedir identificação
    def ouvir_grupo(self):
        while True:
            try:
                data, address = self.grupo.recvfrom(1024)
                mensagem = SmartObject.MensagemGrupo.FromString(data)
                if mensagem.WhichOneof('conteudo') == 'descoberta':
                    self.identificar()
            except (OSError, DecodeError):
                pass

    # --- Conversa com o Gateway (TCP)

    # O lock evita que duas threads misturem bytes no mesmo socket
    def enviar_status(self, resposta=False, erro=''):
        status = SmartObject.Status(data=self.ler_status(), resposta=resposta, erro=erro)
        with self.lock:
            for gateway in list(self.gateways):
                try:
                    comunicacao.enviar(gateway, status)
                except OSError:
                    self.gateways.remove(gateway)

    def atender(self, gateway, address):
        print('Gateway conectado:', address[0])
        with self.lock:
            self.gateways.append(gateway)
        self.enviar_status()
        try:
            while True:
                comando = comunicacao.receber(gateway, SmartObject.Comando())
                erro = self.executar(comando)
                print('Comando {}: {}'.format(SmartObject.Acao.Name(comando.acao), erro or self.ler_status()))
                self.enviar_status(resposta=True, erro=erro)
        except (OSError, ValueError, DecodeError):
            print('Gateway desconectado:', address[0])
        with self.lock:
            if gateway in self.gateways:
                self.gateways.remove(gateway)
        gateway.close()

    def aceitar(self):
        while True:
            gateway, address = self.server.accept()
            threading.Thread(target=self.atender, args=(gateway, address), daemon=True).start()

    def iniciar(self):
        print('{} em {}:{}'.format(self.nome, self.ip, self.porta))
        threading.Thread(target=self.aceitar, daemon=True).start()
        threading.Thread(target=self.ouvir_grupo, daemon=True).start()
        self.identificar()
        try:
            while True:
                time.sleep(self.intervalo)
                self.enviar_status()
        except KeyboardInterrupt:
            print('Equipamento encerrado.')
