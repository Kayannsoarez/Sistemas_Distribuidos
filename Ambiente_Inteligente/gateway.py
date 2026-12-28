import socket
import threading

from google.protobuf.message import DecodeError

import comunicacao
import smart_obj_pb2 as SmartObject

AJUDA = '''Comandos:
/LISTAR                    mostra os equipamentos e o último status
/LIGAR <id>                liga um equipamento
/DESLIGAR <id>             desliga um equipamento
/TEMPERATURA <id> <valor>  muda a temperatura do ar-condicionado
/DESCOBRIR                 procura equipamentos de novo
/SAIR                      encerra o Gateway'''

# id -> dados de cada equipamento conectado
equipamentos = {}
proximo_id = 1
lock = threading.Lock()

# ==================== DESCOBERTA (UDP multicast) ==================== #

# Pede que todos os equipamentos do grupo se identifiquem
def descobrir(grupo):
    mensagem = SmartObject.MensagemGrupo()
    mensagem.descoberta.SetInParent() # marca o campo, mesmo sem conteúdo
    comunicacao.enviar_ao_grupo(grupo, mensagem)


# Recebe as identificações: as respostas à descoberta e as dos
# equipamentos que ligaram depois do Gateway (roda em thread separada)
def ouvir_grupo(grupo):
    while True:
        try:
            data, address = grupo.recvfrom(1024)
            mensagem = SmartObject.MensagemGrupo.FromString(data)
        except (OSError, DecodeError):
            continue
        if mensagem.WhichOneof('conteudo') == 'identificacao':
            conectar(mensagem.identificacao)

# ======================== EQUIPAMENTOS (TCP) ======================== #

# Abre a conexão TCP com um equipamento que acabou de se identificar
def conectar(info):
    global proximo_id
    address = (info.ip, info.porta)

    with lock:
        if any(e['address'] == address for e in equipamentos.values()):
            return # já está conectado

    try:
        skt = socket.create_connection(address, timeout=3)
        skt.settimeout(None)
    except (OSError, OverflowError) as erro:
        print('Erro ao conectar em {}: {}'.format(info.nome, erro))
        return

    with lock:
        id = proximo_id
        proximo_id += 1
        equipamentos[id] = {'nome': info.nome, 'type': info.type, 'address': address,
                            'skt': skt, 'status': 'aguardando'}

    print('[{}] {} conectado ({}:{})'.format(id, info.nome, info.ip, info.porta))
    threading.Thread(target=receber_status, args=(id,), daemon=True).start()


# Guarda cada status enviado pelo equipamento (uma thread por equipamento)
def receber_status(id):
    equipamento = equipamentos[id]
    try:
        while True:
            status = comunicacao.receber(equipamento['skt'], SmartObject.Status())
            equipamento['status'] = status.data
            # Só mostra as respostas; o envio periódico encheria a tela
            if status.erro:
                print('[{}] ERRO: {}'.format(id, status.erro))
            elif status.resposta:
                print('[{}] {}: {}'.format(id, equipamento['nome'], status.data))
    except (OSError, DecodeError):
        with lock:
            equipamentos.pop(id, None)
        equipamento['skt'].close()
        print('[{}] {} desconectado'.format(id, equipamento['nome']))


def enviar_comando(id, acao, valor=0):
    with lock:
        equipamento = equipamentos.get(id)
    if equipamento is None:
        print('Não existe equipamento com o id', id)
        return
    try:
        comunicacao.enviar(equipamento['skt'], SmartObject.Comando(acao=acao, valor=valor))
    except OSError:
        print('O equipamento não respondeu.')

# ========================= LINHA DE COMANDO ========================= #

def listar():
    with lock:
        lista = list(equipamentos.items())
    if not lista:
        print('Nenhum equipamento conectado.')
    for id, e in lista:
        tipo = 'sensor' if e['type'] == SmartObject.SENSOR else 'atuador'
        print('[{}] {} ({}) - {}:{} - {}'.format(id, e['nome'], tipo, *e['address'], e['status']))


def main():
    print('--- Gateway do Ambiente Inteligente ---')
    print(AJUDA)

    grupo = comunicacao.entrar_no_grupo(comunicacao.meu_ip())
    threading.Thread(target=ouvir_grupo, args=(grupo,), daemon=True).start()
    descobrir(grupo)

    while True:
        try:
            partes = input('').split()
        except (KeyboardInterrupt, EOFError):
            break
        if not partes:
            continue

        cmd = partes[0].upper()
        try:
            if cmd == '/LISTAR':
                listar()
            elif cmd == '/LIGAR':
                enviar_comando(int(partes[1]), SmartObject.LIGAR)
            elif cmd == '/DESLIGAR':
                enviar_comando(int(partes[1]), SmartObject.DESLIGAR)
            elif cmd == '/TEMPERATURA':
                enviar_comando(int(partes[1]), SmartObject.MUDAR_TEMPERATURA, int(partes[2]))
            elif cmd == '/DESCOBRIR':
                descobrir(grupo)
            elif cmd == '/SAIR':
                break
            else:
                print(AJUDA)
        except (IndexError, ValueError):
            print('Uso incorreto.\n' + AJUDA)

    print('Gateway encerrado.')


if __name__ == '__main__':
    main()
