# Sistemas Distribuídos

Códigos em Python feitos para estudo da disciplina de Sistemas Distribuídos.

| Pasta | Conteúdo |
|---|---|
| [01_Sockets_P2P](01_Sockets_P2P) | UDP, TCP, broadcast, multicast e comunicação entre nós sem servidor |
| [02_RPC_Servicos_Web](02_RPC_Servicos_Web) | O mesmo serviço em RPC, gRPC, REST, SOAP e WebSocket |
| [03_Mensageria](03_Mensageria) | Fila de tarefas e publish/subscribe com RabbitMQ, e Kafka |
| [04_Relogios](04_Relogios) | Sincronização de relógio (Cristian e Berkeley) e ordem dos eventos (Lamport e vetorial) |
| [05_Trabalhos](05_Trabalhos) | Calculadora UDP, chat TCP, ambiente inteligente e Home Assistant |

## 01 - Sockets e P2P

| Arquivo | O que mostra |
|---|---|
| `01_udp_servidor.py`, `01_udp_cliente.py` | O servidor perde 40% dos pacotes de propósito, e o cliente reenvia até 5 vezes |
| `02_tcp_servidor.py`, `02_tcp_cliente.py` | Uma thread para cada cliente, todos usando a mesma agenda |
| `03_broadcast_emissor.py`, `03_broadcast_receptor.py` | Um envio chega a todas as máquinas da rede local |
| `04_multicast_emissor.py`, `04_multicast_receptor.py` | Um envio chega só a quem entrou no grupo |
| `05_peer_discovery.py` | Os nós se encontram sozinhos e percebem quando um deles sai ou cai |
| `06_peer_connection.py` | Conversa direta entre os nós; quem conhece um nó acaba conectado a todos |

| Forma de envio | Quem recebe | Tem conexão? | Garante entrega e ordem? |
|---|---|---|---|
| UDP | um destino | não | não |
| TCP | um destino | sim | sim, enquanto a conexão durar |
| Broadcast | todos da rede local | não | não |
| Multicast | quem entrou no grupo | não | não |

Os quatro primeiros são executados em pares: um terminal para o servidor (ou receptor) e outro para o cliente (ou emissor). O receptor do multicast recebe os grupos que vai ouvir:

```
python 04_multicast_receptor.py clima
python 04_multicast_receptor.py clima esportes
```

No P2P todos os nós rodam o mesmo programa, um em cada terminal:

```
python 05_peer_discovery.py ana
python 05_peer_discovery.py bia
```

```
python 06_peer_connection.py ana 7001
python 06_peer_connection.py bia 7002 127.0.0.1:7001
python 06_peer_connection.py caio 7003 127.0.0.1:7002
```

No último exemplo, encerre a `ana` com Ctrl+C: `bia` e `caio` continuam conversando.

## 02 - RPC e Serviços Web

Os cinco exemplos fazem a mesma coisa: leem a temperatura de um termostato simulado (`termostato.py`) e mudam o alvo dele. Assim dá para comparar cada forma de um programa usar outro.

| Exemplo | O que mostra |
|---|---|
| `01_rpc` | RPC feito do zero com sockets: chamar uma função remota como se fosse local |
| `02_grpc` | Código gerado a partir do `termostato.proto` e leituras chegando em sequência (streaming) |
| `03_rest` | Recursos com endereço, verbos do HTTP e códigos de status |
| `04_soap` | Mensagens em XML e funções criadas a partir do `termostato.wsdl` |
| `05_websocket` | O servidor envia a temperatura a cada segundo, sem o cliente perguntar |

| | RPC do zero | gRPC | REST | SOAP | WebSocket |
|---|---|---|---|---|---|
| Transporte | TCP | HTTP/2 | HTTP | HTTP | começa em HTTP e vira conexão aberta |
| Formato | JSON | binário | JSON | XML | livre (aqui, JSON) |
| Contrato | não tem | `.proto` | não é obrigatório | WSDL | não tem |
| Como o erro chega | campo `erro` | código de status do gRPC | código do HTTP | mensagem `Fault` | campo `erro` |
| Servidor envia sem ser perguntado | não | sim, no streaming | não | não | sim |
| Tamanho de uma leitura | 49 bytes | 11 bytes | 31 bytes | 244 bytes | 31 bytes |

O tamanho é só o da mensagem com a temperatura e o alvo, sem os cabeçalhos do protocolo.

```
pip install -r requirements.txt
python 01_rpc_servidor.py
python 01_rpc_cliente.py
```

Os outros exemplos são executados do mesmo jeito, trocando o número e o nome. O WebSocket também tem uma página: com o servidor rodando, abra o `05_websocket_pagina.html` no navegador.

## 03 - Mensageria

Quem envia e quem recebe não se conhecem: os dois falam só com o RabbitMQ ou com o Kafka, que guarda e entrega as mensagens.

| Exemplo | O que mostra |
|---|---|
| `01_tarefas` | Cada tarefa vai para um só trabalhador; se ele cair no meio, outro refaz |
| `02_topicos` | Cada assinante recebe só os tópicos que escolheu, como `sala.*` ou `*.temperatura` |
| `03_kafka` | Consumidores do mesmo grupo dividem as mensagens; grupos diferentes recebem todas e podem reler |

| | RabbitMQ | Kafka |
|---|---|---|
| Depois de lida, a mensagem | sai da fila | continua gravada |
| Reler mensagens antigas | não | sim |
| Ordem | dentro da fila | dentro de cada partição |
| Bom para | distribuir tarefas e rotear mensagens | grande volume de eventos e histórico |

RabbitMQ, com um terminal para cada programa:

```
docker run --rm -p 5672:5672 rabbitmq:3-alpine
pip install -r requirements.txt

python 01_tarefas_trabalhador.py
python 01_tarefas_trabalhador.py
python 01_tarefas_produtor.py 10

python 02_topicos_assinante.py "sala.*"
python 02_topicos_assinante.py "*.temperatura"
python 02_topicos_publicador.py
```

Para ver a tarefa ser refeita, encerre um trabalhador com Ctrl+C enquanto ele mostra `Fazendo`.

Kafka:

```
docker run --rm -p 9092:9092 apache/kafka-native:3.9.1

python 03_kafka_consumidor.py painel
python 03_kafka_consumidor.py painel
python 03_kafka_consumidor.py historico
python 03_kafka_produtor.py 12
```

Os dois `painel` dividem as mensagens e o `historico` recebe todas. Para ler tudo de novo desde o começo, use `python 03_kafka_consumidor.py historico reler`.

## 04 - Relógios

Cada máquina tem o seu relógio, e eles nunca marcam exatamente a mesma hora. Há dois caminhos: acertar os relógios ou ordenar os eventos sem usar a hora.

| Exemplo | Pergunta que responde | Como funciona |
|---|---|---|
| `01_cristian` | Que horas são? | Pergunta a um servidor e soma metade do tempo de ida e volta |
| `02_berkeley` | Que horas são? | O coordenador tira a média das máquinas e manda o ajuste de cada uma |
| `03_lamport` | O que veio antes? | Um contador por nó, enviado junto com cada mensagem |
| `04_vetorial` | O que pode ter causado o quê? | Um contador para cada nó, em um vetor |

O número passado ao cliente e às máquinas é o erro inicial do relógio, em segundos:

```
python 01_cristian_servidor.py
python 01_cristian_cliente.py 12.5

python 02_berkeley_coordenador.py
python 02_berkeley_maquina.py ana 6
python 02_berkeley_maquina.py bia -3
```

No Berkeley, a média é (0 + 6 - 3) / 3 = 1. O coordenador adianta 1 s, a `ana` atrasa 5 s e a `bia` adianta 4 s, e todos ficam iguais.

No Lamport e no vetorial são três nós, um em cada terminal. Digite `e <texto>` para um evento local e `P2 <texto>` para enviar uma mensagem ao P2:

```
python 03_lamport.py P1
python 03_lamport.py P2
python 03_lamport.py P3
```

Os mesmos eventos nos dois relógios:

| Ordem | Nó | Evento | Lamport | Vetorial |
|---|---|---|---|---|
| 1 | P1 | `e acendeu a luz` | 1 | [1, 0, 0] |
| 2 | P1 | `P2 luz acesa` | 2 | [2, 0, 0] |
| 3 | P2 | recebe de P1 | 3 | [2, 1, 0] |
| 4 | P3 | `e abriu a porta` | 1 | [0, 0, 1] |
| 5 | P3 | `P2 porta aberta` | 2 | [0, 0, 2] |
| 6 | P2 | recebe de P3 | 4 | [2, 2, 2] |

Pelo Lamport, "abriu a porta" (1) parece vir antes de "luz acesa" (2), mas P1 e P3 nunca se falaram. O vetorial mostra isso: [0, 0, 1] e [2, 0, 0] são concorrentes, porque cada um é maior que o outro em alguma posição.

## 05 - Trabalhos

### Calculadora UDP

O cliente envia a conta e o servidor devolve o resultado. Cada mensagem é um JSON em um único pacote UDP.

| Mensagem | Formato |
|---|---|
| Request | `{"id": 1, "n1": "7.5", "n2": "2", "op": "/"}` |
| Response | `{"id": 1, "resultado": 3.75}` |
| Response com erro | `{"id": 1, "resultado": "Erro: divisão por zero"}` |

`op` pode ser `+`, `-`, `*` ou `/`. O `id` liga a resposta ao pedido: como o UDP não garante entrega nem ordem, uma resposta atrasada é ignorada.

```
python calculadora_servidor.py
python calculadora_cliente.py
```

### Chat TCP

O servidor recebe a mensagem de cada cliente e repassa para todos. Cada mensagem é um texto em UTF-8 terminado em `\n`, porque o TCP não separa uma mensagem da outra.

| Cliente envia | Servidor responde |
|---|---|
| (ao conectar) | `NICK`, pedindo o apelido |
| `<apelido>` | `CONECTADO`, `NICK_INVALIDO: ...` ou `LOTADO: ...` |
| `<texto>` | `<apelido>: <texto>` para todos |
| `/USUARIOS` | `Usuários conectados: ...` só para quem pediu |
| `/NICK <novo>` | `<antigo> mudou o apelido para <novo>` para todos, ou `ERRO: ...` |
| `/SAIR` | `<apelido> saiu do chat.` para os demais |

O comando `/ENTRAR` é digitado no cliente, que pede o IP, a porta (1819) e o apelido.

```
python chat_servidor.py
python chat_cliente.py
```

### Ambiente Inteligente

O Gateway encontra os equipamentos da rede e os controla pela linha de comando. Cada equipamento é um processo: lâmpada, ar-condicionado e sensor de temperatura.

1. Ao iniciar, o Gateway envia uma `Descoberta` ao grupo multicast `224.1.1.1:5007`.
2. Cada equipamento responde com uma `Identificacao`. Ele também se identifica ao ligar, para o caso de o Gateway já estar rodando.
3. O Gateway abre uma conexão TCP com o IP e a porta informados. Por ela passam os comandos e os status.

As mensagens estão em [smart_obj.proto](05_Trabalhos/Ambiente_Inteligente/smart_obj.proto):

| Mensagem | Sentido | Campos |
|---|---|---|
| `Descoberta` | Gateway → grupo (UDP) | nenhum |
| `Identificacao` | equipamento → grupo (UDP) | nome, tipo, IP, porta |
| `Comando` | Gateway → equipamento (TCP) | ação, valor |
| `Status` | equipamento → Gateway (TCP) | dados, se é resposta a um comando, erro |

No TCP, cada mensagem leva 4 bytes na frente com o seu tamanho. O sensor envia uma leitura a cada 5 segundos; os outros enviam o status a cada 10 segundos e sempre que recebem um comando.

```
pip install -r requirements.txt
python gateway.py
python smart_lamp.py
python smart_ar.py
python sensor_temperatura.py
```

Comandos do Gateway: `/LISTAR`, `/LIGAR <id>`, `/DESLIGAR <id>`, `/TEMPERATURA <id> <valor>`, `/DESCOBRIR` e `/SAIR`.

### Home Assistant

Os sensores publicam as leituras no RabbitMQ, o Home Assistant assina as filas e aciona os atuadores por gRPC. O usuário acompanha e controla tudo por uma página web.

| Sensor | Exchange no RabbitMQ | Intervalo | Atuador relacionado | Porta gRPC |
|---|---|---|---|---|
| Luminosidade | `luz_log` | 5 s | Lâmpada | 50051 |
| Temperatura | `temp_log` | 3 s | Ventilador | 50052 |
| Campainha | `camp_log` | 3 s | Portão | 50053 |

Os sensores são simulados e reagem aos atuadores: com a lâmpada acesa a luminosidade sobe, e com o ventilador ligado a temperatura cai aos poucos, de 26 °C até perto de 20 °C. Para isso, o Home Assistant publica o estado dos atuadores na exchange `atuador_log`. A campainha toca sozinha a cada 18 segundos, sem depender do portão.

| Comunicação | Formato |
|---|---|
| Sensor → Home Assistant | `SmartObject` (id, nome, tipo e dado), em [smart_obj.proto](05_Trabalhos/Home_Assistant/smart_obj.proto) |
| Home Assistant → sensores | o mesmo `SmartObject`, com o nome do atuador e o estado (0 ou 1) |
| Home Assistant → atuador | métodos como `ligarLampada()` e `desligarLampada()`, que recebem e devolvem um status (0 ou 1) |
| Página → Home Assistant | `GET /values` devolve um JSON com todos os valores; `POST /lampada`, `/ventilador` ou `/portao` com `0` ou `1` |

```
docker run --rm -p 5672:5672 rabbitmq:3-alpine
pip install -r requirements.txt
python home_assistant.py
python sensor_luz.py
python sensor_temperatura.py
python sensor_campainha.py
python smart_lamp_server.py
python smart_ventilador_server.py
python smart_portao_server.py
```

A página fica em `http://localhost:8080`. Os atuadores rodam simulados; para usar o Arduino, grave os códigos da pasta `arduino` e informe a porta serial, por exemplo `python smart_lamp_server.py /dev/ttyUSB0`.

## Como executar

É preciso ter Python 3.8 ou mais novo. Os comandos são executados dentro da pasta de cada exemplo ou trabalho, com um terminal para cada programa.

## Autor

Kayann Soares
