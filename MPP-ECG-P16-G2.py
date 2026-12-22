
import matplotlib.pyplot as plt

fs = 250 #frequência de amostragem, em Hz
dt = 1/fs #intervalo de tempo entre amostras, em s (dá 0,004s)

hora_inicial = 10*3600 + 15*60      # hora de início (10h 15m 00,000s) em segundos desde a meia-noite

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
                        sinal.append(float(v))      # converte a string em número, e junta ao fim da lista
    
    except FileNotFoundError:                       # se o ficheiro não existir, python dá este erro
        print("Ficheiro não encontrado: ", nome)    
        return sinal,t                              # devolve as listas vazias, para programar não terminar com erro

    for i in range(len(sinal)):                     #posição de cada amostra
        t.append(i * dt)                            # a amostra i foi medida no instante i * 0,004s (dt)

    print(f" {len(sinal)} amostras carregadas")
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
        duracao = len(sinal) * dt # duração total para limitar os valores aceites

        t_inicial = ler_float("Insira o tempo inicial (s): ", minimo=0, maximo=duracao) #valida os valores introduzidos
        t_final = ler_float("Insira o tempo final (s): ", minimo=0, maximo=duracao)

        if t_inicial >= t_final:                                    # intervalo sem sentido: não desenha
            print("O tempo inicial tem de ser menor que o tempo final.")
        else:
            sinal_parcial = []                                      # vai guardar os valores do sinal dentro do intervalo
            tempo_parcial = []                                      # vai guardar os instantes de tempo correspondentes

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


# (D) - função detetar batimentos (picos R = máximos locais)
# considerar apenas picos separados >= 0.2s
# assinalar picos com marcadores
def detetar_batimentos(sinal,t):
    
    if len(sinal) == 0:         # se lista estiver vazia, ficheiro ainda não foi carregado                               
        print("Carregue primeiro o ficheiro!!")
        return [] #devolve uma lista vazia em vez de None

    else:
        limiar = ler_float("Limiar (mV): ") 

        picos = []     # guarda as posições dos picos R
        for i in range(1, len(sinal)-1):

            if sinal[i] > sinal[i-1] and sinal[i] > sinal[i+1] and sinal[i] > limiar:  # máximo local, maior que o sinal anterior e o seguinte e acima do limiar

                if len(picos) == 0:
                    picos.append(i)   # caso a lista estiver vazia, primeiro pico a ser guardado

                elif t[i] - t[picos[-1]] >= 0.2:  # está a mais de 0.02s do pico último pico guardado
                    picos.append(i)

                else:  # está a menos de 0,2 s do último pico logo pertence ao mesmo batimento porque pode ter mais do que um max. local
                    if sinal[i] > sinal[picos[-1]]:    # fica só o maior dos dois (se o novo for maior, substitui o último)
                        picos[-1] = i

        print(f"Foram detetados {len(picos)} picos.")

        tempos_picos = [t[i] for i in picos]
        valores_picos = [sinal[i] for i in picos]

        plt.figure(figsize=(12, 4))
        plt.plot(t, sinal, linewidth=0.6)               # mostra o sinal inteiro
        plt.plot(tempos_picos, valores_picos, "rv")     # desenha triângulos vermelhos nos picos
        plt.title("Picos R detetados (primeiros 10 segundos)")                             
        plt.xlabel("Tempo (s)")
        plt.ylabel("mV")
        plt.grid()
        plt.xlim(0, 10)     # apenas mostra valores de t entre 0 e 10 s
        plt.show()

        return picos

# função auxiliar para calcular intervalos RR (em segundos) entre picos R consecutivos
# recebe as listas t e picos (índices) e devolve a lista rr
def calcular_rr(t, picos):
    rr = []                                         # lista vazia para juntar os intervalos RR
    for i in range(len(picos) - 1):                 # percorre até ao penúltimo pico
        intervalo = t[picos[i + 1]] - t[picos[i]]   # diferença de tempo entre o pico seguinte e o atual
        rr.append(intervalo)                        # juntar intervalo ao fim da lista
    return rr


# (F) função frequência cardíaca, calcula FC média, mínima e máxima + mostrar histograma dos RR
def frequencia_cardiaca(t, picos):
    if len(picos) == 0:                                       # testa se os picos já foram detetados
        print("Necessário detetar os batimentos primeiro!")   # obriga a detetar os batimentos antes
    elif len(picos) < 2:                                      # precisamos de pelo menos 2 picos para haver 1 intervalo RR
        print("São necessários pelo menos 2 picos para calcular a frequência cardíaca.")
    else:
        rr = calcular_rr(t, picos)                  # obter lista de intervalos RR

        media_rr = sum(rr) / len(rr)                # média dos intervalos RR
        fc_media = 60 / media_rr                    # frequência cardíaca média (bpm)
        fc_min = 60 / max(rr)                       # maior intervalo RR corresponde à menor FC
        fc_max = 60 / min(rr)                       # menor intervalo RR corresponde à maior FC

        print(f"FC média: {fc_media:.1f} bpm")
        print(f"FC mínima: {fc_min:.1f} bpm")
        print(f"FC máxima: {fc_max:.1f} bpm")


        n_classes = ler_inteiro("Insira o número de classes para o histograma: ", minimo=1) # ler número classes hitograma

        # fazer figura 3 (histograma dos intervalos RR)

        plt.figure(figsize=(12, 4))
        plt.hist(rr, bins=n_classes, edgecolor="black")
        plt.title(f"FC média {fc_media:.0f} bpm")
        plt.xlabel("Intervalo RR (s)")
        plt.ylabel("N.º de batimentos")
        plt.grid()
        plt.show()


# função auxiliar para convertermos segundos desde o início do registo para o formato "hh:mm:ss.sss"
def formatar_hora(segundos):
    total_segundos = hora_inicial + segundos      # soma os segundos contados às 10h 15m 00s
    total_ms = int(total_segundos * 1000)         # converte para milissegundos (inteiros para evitar erros de arredondamento)

    ms = total_ms % 1000                          
    segundos_int = total_ms // 1000               

    horas = (segundos_int // 3600) % 24           # horas (0 a 23  a 00:00 é no 0 e não no 24)
    minutos = (segundos_int % 3600) // 60         # minutos (0 a 59)
    segs = segundos_int % 60                      # segundos (0 a 59)

    return f"{horas:02d}:{minutos:02d}:{segs:02d}.{ms:03d}"


# (G) gravar no ficheiro a hora de cada pico R e o intervalo RR até ao pico anterior
def gravar_batimentos(t, picos, nome="batimentos.txt"):
    if len(picos) == 0:                                        # testar se os picos já foram detetados
        print("Necessário detetar os batimentos primeiro!")
    else:
        rr = calcular_rr(t, picos)                             # calcular intervalos RR

        with open(nome, "w") as f:                             # abrir ficheiro em modo escrita (write)
            for i in range(len(picos)):                        # percorrer todos os picos detetados
                hora_str = formatar_hora(t[picos[i]])
                if i == 0:                                     # primeiro pico não tem pico anterior
                    f.write(f"{hora_str}\t-\n")                # TAB (\t), por - por não haver pico anterior e (\n) para mudar de linha
                else:                                          # restantes usam o intervalo RR correspondente (índice i - 1)
                    f.write(f"{hora_str}\t{rr[i - 1]:.3f}\n")  # TAB (\t), intervalo RR com 3 casas decimais e (\n) para mudar de linha

        print(f"Foram gravadas {len(picos)} linhas em {nome}")


# (I) opcional para detetar irregularidades (RR difere mais de 20% da média dos 5 anteriores)
def irregularidades(sinal, t, picos):
    if len(picos) == 0:                                       # testar se os picos já foram detetados
        print("Necessário detetar os batimentos primeiro!")
    elif len(picos) < 7:                                      # precisa de pelo menos 6 intervalos RR (7 picos)
        print("São necessários pelo menos 7 picos para detetar irregularidades.")
    else:
        rr = calcular_rr(t, picos)

        t_normais = []                              # tempos dos batimentos normais
        v_normais = []                              # valores em mV dos batimentos normais
        t_irreg = []                                # tempos dos batimentos irregulares
        v_irreg = []                                # valores em mV dos batimentos irregulares

        # primeiros 6 picos (índice 0 a 5) não têm 5 intervalos RR anteriores por isso consideramos normais
        for i in range(6):
            idx = picos[i]
            t_normais.append(t[idx])
            v_normais.append(sinal[idx])

        # percorrer intervalos RR a partir do 6.º intervalo (índice i = 5)
        for i in range(5, len(rr)):
            media_5 = sum(rr[i - 5 : i]) / 5          # média dos 5 intervalos RR anteriores
            idx_atual = picos[i + 1]                  # índice pico no fim do intervalo rr[i]

            if abs(rr[i] - media_5) > 0.2 * media_5:  # ver se RR atual - média dos 5 anteriores é superior a 20% dessa média
                t_irreg.append(t[idx_atual])          # guardar tempo do batimento irregular
                v_irreg.append(sinal[idx_atual])      # guardar valor em mV do batimento irregular
                print(f"Batimento irregular às {formatar_hora(t[idx_atual])}")
            else:
                t_normais.append(t[idx_atual])
                v_normais.append(sinal[idx_atual])

        print(f"Total de batimentos irregulares: {len(t_irreg)}")

        # desenhar gráfico com picos normais a verde e irregulares a vermelho
        plt.figure(figsize=(12, 4))
        plt.plot(t, sinal, linewidth=0.6, label="Sinal ECG")
        plt.plot(t_normais, v_normais, "gv", label="Batimentos normais")
        plt.plot(t_irreg, v_irreg, "rv", label="Batimentos irregulares")
        plt.title("Batimentos irregulares")
        plt.xlabel("Tempo (s)")
        plt.ylabel("mV")
        plt.legend()
        plt.grid()
        plt.show()

# funções para validar os dados do utilizador
# ler_inteiro e ler_ float: ciclos que repetem o input até o valor ser válido
def ler_float(msg, minimo=None, maximo=None):
    
    while True:
        # strip() remove espaços no início e fim
        # replace(",",".") troca a vírgula pelo ponto, utilizador pode escrever 0.5 ou 0,5
        texto = input(msg).strip().replace(",", ".") 
     

        try:
            valor = float(texto)     # caso o utilizador inserir algo que não seja um float dá ValueError

        except ValueError:        
            print("Valor inválido: introduza um número real!")
            continue                 # volta ao início do ciclo e pede outra vez para inserir um valor

        if minimo is not None and valor < minimo:      # se não houver mínimo e se o valor for menor do que o mínimo indicado
            print(f"O valor tem de ser pelo menos {minimo}.")

        elif maximo is not None and valor > maximo:     # se não houver mínimo e se o valor é maior do que o máximo indicado

            print(f"O valor tem de ser no máximo {maximo}.")

        else:
            return valor       # caso o número inserido seja válido e esteja dentro dos limites

def ler_inteiro(msg, minimo=None, maximo=None):   # tem a mesma estrutura que a função acima mas é dedicada a ler números inteiros, em vez de reais

    while True:
        texto = input(msg).strip()

        try:
            valor = int(texto)

        except ValueError:   
            print("Valor inválido: introduza um número inteiro!")
            continue

        if minimo is not None and valor < minimo:
            print(f"O valor tem de ser pelo menos {minimo}.")

        elif maximo is not None and valor > maximo:

            print(f"O valor tem de ser no máximo {maximo}.")
            
        else:
            return valor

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
            picos = detetar_batimentos(sinal,t)   # necessário guardar a variável dos picos, para conseguir correr a opção F e G

        elif op == "F":
            frequencia_cardiaca(t,picos)

        elif op == "G":
            gravar_batimentos(t, picos, nome="batimentos.txt")

        elif op == "I":
            irregularidades(sinal,t,picos)
        
        else:
            print("Opção inválida!")


main()