from confluent_kafka import KafkaError, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic

SERVIDOR = 'localhost:9092'
TOPICO = 'leituras'
PARTICOES = 3


# Cria o tópico, se ainda não existir. Devolve False se o Kafka não responder.
def criar_topico():
    # log_level 0 esconde os avisos de conexão que a biblioteca repete na tela
    admin = AdminClient({'bootstrap.servers': SERVIDOR, 'log_level': 0})
    pedido = admin.create_topics([NewTopic(TOPICO, PARTICOES, 1)], request_timeout=10)
    try:
        pedido[TOPICO].result()
    except KafkaException as erro:
        if erro.args[0].code() != KafkaError.TOPIC_ALREADY_EXISTS:
            print('Não consegui conectar ao Kafka:', erro.args[0].str())
            return False
    return True
