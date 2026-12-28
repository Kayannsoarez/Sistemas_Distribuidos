import sys

import pika

# Fila de tarefas: cada tarefa é feita por um único trabalhador. O produtor não
# espera: deixa a tarefa na fila, e quem estiver livre pega.

FILA = 'tarefas'


def main():
    quantidade = int(sys.argv[1]) if len(sys.argv) > 1 else 10

    connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
    channel = connection.channel()
    # durable: a fila continua existindo se o RabbitMQ reiniciar
    channel.queue_declare(queue=FILA, durable=True)

    for i in range(1, quantidade + 1):
        tarefa = f'relatorio {i}'
        channel.basic_publish(exchange='', routing_key=FILA, body=tarefa.encode('utf-8'),
                              # delivery_mode 2: a mensagem é gravada em disco
                              properties=pika.BasicProperties(delivery_mode=2))
        print('Na fila:', tarefa)
    connection.close()


if __name__ == '__main__':
    try:
        main()
    except pika.exceptions.AMQPConnectionError:
        print('Não consegui conectar ao RabbitMQ.')
    except ValueError:
        print('Uso: python 01_tarefas_produtor.py [quantidade]')
