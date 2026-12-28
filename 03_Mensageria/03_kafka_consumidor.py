import sys

from confluent_kafka import OFFSET_BEGINNING, Consumer

from kafka_topico import SERVIDOR, TOPICO, criar_topico


def main():
    if len(sys.argv) < 2 or sys.argv[2:] not in ([], ['reler']):
        print('Uso: python 03_kafka_consumidor.py <grupo> [reler]')
        return
    grupo = sys.argv[1]
    reler = len(sys.argv) > 2
    if not criar_topico():
        return

    # Consumidores do mesmo grupo dividem as partições entre si (como a fila de
    # tarefas); grupos diferentes recebem tudo (como o publish/subscribe).
    # O Kafka guarda onde cada grupo parou; earliest vale para um grupo novo.
    consumidor = Consumer({'bootstrap.servers': SERVIDOR, 'group.id': grupo,
                           'auto.offset.reset': 'earliest'})

    # Chamada quando o Kafka reparte as partições: alguém entrou ou saiu do grupo
    def recebeu_particoes(consumidor, particoes):
        print('Minhas partições:', sorted(p.partition for p in particoes))
        if reler:
            for p in particoes:
                p.offset = OFFSET_BEGINNING
            consumidor.assign(particoes)

    consumidor.subscribe([TOPICO], on_assign=recebeu_particoes)
    print(f'Grupo {grupo} (Ctrl+C para sair)')

    try:
        while True:
            mensagem = consumidor.poll(1)
            if mensagem is None:
                continue
            if mensagem.error():
                print('Erro:', mensagem.error())
                continue
            print(f'{mensagem.key().decode("utf-8")}: {mensagem.value().decode("utf-8")} '
                  f'(partição {mensagem.partition()}, posição {mensagem.offset()})')
    except KeyboardInterrupt:
        print('Consumidor encerrado.')
    finally:
        consumidor.close()  # grava onde parou e avisa o grupo


if __name__ == '__main__':
    main()
