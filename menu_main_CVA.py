

import matplotlib.pyplot as plt

picos = [] #lista vazia para juntar picos


fs = 250 #frequência de amostragem, em Hz
dt = 1/fs #intervalo de tempo entre amostras, em s (dá 0,004s)

# ----- Funções -----

# (C) - função carregar ficheiro, para carregar dados do ecg.csv
# lê o ficheiro e devolve o sinal (mV) e os tempos respetivos (s)
def carregar_ficheiro(nome):
    sinal = [] #lista vazia para juntar os valores do sinal
    t = [] # lista vazia para juntar tempos correspondentes

    try:
        with open(nome,"r") as f:                   #abrir ficheiro, em modo read
            for linha in f:                         #1º ciclo que percorre as várias linhas do ficheirp
                valores = linha.strip().split(",")
                for v in valores:                   #2º ciclo, percorre valores em cada linha
                    if v == "":                     #ignora textos vazios
                        continue                    #passa logo ao valor seguinte
                    else:
                        sinal.append(float(v))      # converte a string en número, e junta ao fim da lista
    
    except FileNotFoundError:                       # se o ficheiro não existir, python dá este erro
        print("Ficheiro não encontrado: ", nome)    
        return sinal,t                              # devolve as listas vazias, para programar não terminar com erro

    for i in range(len(sinal)):                     #posição de cada amostra
        t.append(i * dt)                            # a amostra i foi medida no instante i * 0,004s (dt)

    print(f" {len(sinal)} amostras carregadas") #NÃO SEI SE FAZ SENTIDO MANTER ISTO
    return sinal, t

# (V) - função para desenhar o ECG completo e indica a duração total do registo
# recebe as listas sinal e tempo,e faz o plot do ECG completo
def visualizar_sinal(sinal,t):
    if len(sinal) == 0:                             #testar se o ficheiro foi carregado, antes do sinal ser visualizado
        print("Carregue primeiro o ficheiro!!")     #obriga o utilizador a carregar o ficheiro
    else:
        duracao = len(sinal) * dt
        print(f"Duração total: {duracao:.1f} s")    #imprime a duração total

        #elaboração da figura1 - ecg completo, numa figura + comprida
        plt.figure(figsize=(12, 4))                 # figura larga e baixa
        plt.plot(t, sinal, linewidth=0.6)           # tempo no eixo x, sinal no eixo y; linha fina por haver 45000 pontos
        plt.title("ECG completo")
        plt.xlabel("Tempo (s)")
        plt.ylabel("mV")
        plt.grid()
        plt.show()


# (A) função para desenhar apenas a parte do sinal correpondente ao intervalo de tempo introduzido pelo utilizador 
def ampliar(sinal,t):
    if len(sinal) == 0:                                             #igual à função V - só corre se for carregado o ficheiro antes
        print("Carregue primeiro o ficheiro!!")
    else:
        t_inicial = float(input("Insira o tempo inicial (s): "))    
        t_final = float(input("Insira o tempo final (s): "))

        sinal_parcial = []                                          # vai guardar os valores do sinal dentro do intervalo
        tempo_parcial = []                                          # vai guardar os instantes de tempo correspondentes

        for i in range(len(t)):                                 #percorre todo os instantes de tempo
            if t[i] >= t_inicial and t[i] <= t_final:           #se o instante etsiver dentro do intervalo de tempo:
                tempo_parcial.append(t[i])                      #guarda esse instante
                sinal_parcial.append(sinal[i])                  #e o valor do sinal correspondente
    
        plt.figure(figsize=(12, 4))
        plt.plot(tempo_parcial, sinal_parcial, linewidth=0.6)   #desenha só a parte escolhida
        plt.title("ECG ampliado")                               # já não é o ECG completo, é apenas uma porção ampliada
        plt.xlabel("Tempo (s)")
        plt.ylabel("mV")
        plt.grid()
        plt.show()


def menu():
    print()
    print("(C)arregar ficheiro")
    print("(V)isualizar o sinal")
    print("(A)mpliar")
    print("(D)eteção de batimentos")
    print("(F)requência cardíaca")
    print("(G)ravar batimentos")
    print("(I)rregularidades nos batimentos")
    print("(T)erminar")
    op = input("opção? ").strip().upper()   # converte para maiúsculas
    return op

def main():
    sinal = []      #valores do ECG já carregados
    t = []          #instantes de tempo correspondentes
    picos = []      #picos R detetados 
    op = ""
    while op != "T":
        op = menu()
        if op =="T":
            print("Fim.")

        elif op == "C":
            sinal_novo, t_novo = carregar_ficheiro("ecg.csv")
            if len(sinal_novo) > 0:         #só substitui se o carregamento correu bem
                sinal = sinal_novo
                t = t_novo
                picos = []                  #os picos antigos pertenciam ao sinal anterior

        elif op == "V":
            visualizar_sinal(sinal,t)

        elif op == "A":
            ampliar(sinal,t)

        elif op == "D":
            detetar_batimentos(sinal,t)

        elif op == "F":
            frequencia_cardiaca(msg, minimo=None, maximo=None)

        elif op == "G":
            gravar_batimentos(t, picos, nome="batimentos.txt")

        elif op == "I":
            irregularidades(sinal,t,picos)
        
        else:
            print("Opção inválida!")


main()