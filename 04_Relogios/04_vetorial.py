from no import NOS, No, nome_do_no

# Relógio vetorial: em vez de um contador, um para cada nó. O vetor diz quantos
# eventos de cada nó este aqui já conhece.
#   - todo evento soma 1 na própria posição
#   - ao receber uma mensagem, fica com o maior valor de cada posição e soma 1 na sua
# Comparando dois vetores dá para saber se um evento pode ter causado o outro ou
# se foram concorrentes, coisa que o Lamport não consegue.


# A aconteceu antes de B se nenhuma posição de A é maior que a de B
def comparar(a, b):
    if a == b:
        return 'iguais'
    if all(x <= y for x, y in zip(a, b)):
        return 'antes'
    if all(x >= y for x, y in zip(a, b)):
        return 'depois'
    return 'concorrentes'


class RelogioVetorial:

    def __init__(self, nome):
        self.posicao = NOS.index(nome)
        self.vetor = [0] * len(NOS)

    def evento(self):
        self.vetor[self.posicao] += 1
        return self.vetor

    def receber(self, vetor):
        ultimo = list(self.vetor)
        self.vetor = [max(x, y) for x, y in zip(self.vetor, vetor)]
        self.evento()

        if not any(ultimo):
            return ''  # ainda não fiz nada para comparar
        if comparar(ultimo, vetor) == 'antes':
            return f'\n   meu último evento {ultimo} veio ANTES do envio {vetor}: pode ter causado'
        return f'\n   meu último evento {ultimo} e o envio {vetor} são CONCORRENTES: um não sabia do outro'

    def __str__(self):
        return str(self.vetor)


if __name__ == '__main__':
    nome = nome_do_no()
    No(nome, RelogioVetorial(nome), 6220).iniciar()
