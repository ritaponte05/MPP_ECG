# Miniprojeto ECG — Divisão do trabalho (3 pessoas)

## Resumo do projeto

Programa em Python, com menu, que lê `ecg.csv` (3 min de ECG, 250 Hz, 8 valores por linha),
mostra o sinal, deteta os picos R, calcula a frequência cardíaca e grava os batimentos.
Só se pode usar o que foi dado nas aulas: funções, `if`, ciclos, listas/tuplos, conjuntos,
dicionários, ficheiros e `matplotlib`. **Nada de numpy, pandas, scipy, etc.**

Valores de referência (confirmados no `ecg.csv`, úteis para verificar resultados):

| Grandeza | Valor esperado |
|---|---|
| Nº de amostras | 45 000 |
| Duração do registo | 180,0 s |
| Amplitude | entre -2,566 mV e 2,392 mV |
| Picos R (limiar 0,5 mV, separação ≥ 0,2 s) | ~197 |
| FC média | ~66 bpm (como na Figura 3) |
| FC mínima / máxima | ~43 bpm / ~117 bpm |

---

## 1. Contrato comum (combinar ANTES de começar e não alterar)

É este contrato que permite a cada pessoa trabalhar sozinha. Se toda a gente respeitar
os nomes, os parâmetros e os tipos abaixo, no fim basta juntar o código.

### Constantes

```python
FS = 250                    # frequência de amostragem (Hz)
DT = 1 / FS                 # 0.004 s entre amostras
HORA_INICIAL = 10*3600 + 15*60   # 10h15m00,000s em segundos desde a meia-noite
SEPARACAO_MIN = 0.2         # separação mínima entre picos R (s)
```

### Estruturas de dados

| Nome | Tipo | Conteúdo |
|---|---|---|
| `sinal` | `list[float]` | valores do ECG em mV, pela ordem de aquisição |
| `t` | `list[float]` | tempo de cada amostra em segundos: `t[i] = i * DT` (começa em 0.0) |
| `picos` | `list[int]` | **índices** (posições em `sinal`/`t`) dos picos R, por ordem crescente |

Regras:
- `t` calcula-se como `i * DT` (não somar `DT` repetidamente, para não acumular erros).
- `picos` guarda **índices**, não tempos. O tempo do pico `k` é `t[picos[k]]` e o valor é `sinal[picos[k]]`.
- Intervalos RR (em segundos): `rr[k] = t[picos[k+1]] - t[picos[k]]` (há `len(picos) - 1` intervalos).
- FC em bpm: `60 / RR`. FC média = `60 / média(rr)`; FC mín = `60 / max(rr)`; FC máx = `60 / min(rr)`.

### Assinaturas das funções

| Função | Dono | Recebe | Devolve |
|---|---|---|---|
| `menu()` | A | — | letra escolhida (maiúscula) |
| `carregar_ficheiro(nome="ecg.csv")` | A | nome do ficheiro | `(sinal, t)` |
| `visualizar_sinal(sinal, t)` | A | — | nada (mostra gráfico + imprime duração) |
| `ampliar(sinal, t)` | A | — | nada (pede t inicial/final, mostra gráfico) |
| `detetar_batimentos(sinal, t)` | B | — | `picos` (pede limiar, mostra gráfico) |
| `ler_float(msg, minimo=None, maximo=None)` | B | texto da pergunta e limites | `float` válido |
| `ler_inteiro(msg, minimo=None, maximo=None)` | B | texto da pergunta e limites | `int` válido |
| `calcular_rr(t, picos)` | C | — | lista de intervalos RR (s) |
| `frequencia_cardiaca(t, picos)` | C | — | nada (imprime FC e mostra histograma) |
| `gravar_batimentos(t, picos, nome="batimentos.txt")` | C | — | nada (escreve ficheiro) |
| `irregularidades(sinal, t, picos)` *(opcional)* | C | — | nada (imprime horas, mostra gráfico) |
| `formatar_hora(segundos)` | C | segundos desde o início do registo | string `"hh:mm:ss.sss"` |

### Regras gerais

- Cada opção do menu é **uma função própria** (exigido no enunciado).
- As funções **não usam variáveis globais** para os dados: recebem tudo por parâmetro.
- Gráficos: sempre com título, `xlabel("Tempo (s)")`, `ylabel("mV")` (ou equivalente) e `grid()`.
- Enquanto não houver integração, cada pessoa usa `float(input(...))` / `int(input(...))`
  normalmente; no fim troca-se por `ler_float` / `ler_inteiro` (é uma substituição direta).
- Decisão para `batimentos.txt`: o **primeiro pico** não tem pico anterior → escreve-se `-` no lugar do RR.
- Cada pessoa regista os seus próprios prompts de IA (ver secção 5).

### Organização dos ficheiros

```
ecg.py           # Pessoa A — programa principal (menu + C, V, A, T)
deteccao.py      # Pessoa B — deteção de picos (D)
entrada.py       # Pessoa B — validação de entradas (opcional 8)
frequencia.py    # Pessoa C — F, G e I
grupo.txt        # todos (cada um preenche a sua parte)
```

Se o professor exigir um único ficheiro, na integração copiam-se as funções todas para `ecg.py`.

---

## 2. Pessoa A — Programa principal, carregamento e visualização

**Opções:** (C)arregar, (V)isualizar, (A)mpliar, (T)erminar e o menu.

### Tarefas

1. **`carregar_ficheiro(nome)`**
   - Abrir o ficheiro, ler linha a linha, `strip()` + `split(",")`, converter cada valor para `float`
     e juntar tudo numa única lista `sinal` (pela ordem em que aparecem).
   - Ignorar valores vazios (ex.: linha final incompleta ou vazia).
   - Criar `t` com `t[i] = i * DT`.
   - Imprimir nº de amostras carregadas. Tratar ficheiro inexistente sem o programa rebentar.
2. **`visualizar_sinal(sinal, t)`**
   - Gráfico do ECG completo (como Figura 1) com etiquetas nos eixos.
   - Imprimir a duração total (`len(sinal) * DT` → 180,0 s).
3. **`ampliar(sinal, t)`**
   - Pedir instante inicial e final (s); mostrar só as amostras com `t_ini <= t[i] <= t_fim`.
   - Verificar que `0 <= t_ini < t_fim <= duração` (pedir de novo se não).
   - Dica: os índices são `int(t_ini / DT)` e `int(t_fim / DT)` — não é preciso percorrer a lista toda.
4. **Menu e programa principal (`main`)**
   - Ciclo `while` que mostra o menu, lê a opção (aceitar maiúsculas e minúsculas) e chama a função.
   - Guardar o estado em variáveis locais do `main` (`sinal`, `t`, `picos`), começando vazias.
   - Impedir opções que precisam de dados ainda não existentes:
     - V, A, D sem ficheiro carregado → mensagem "Carregue primeiro o ficheiro".
     - F, G, I sem picos detetados → mensagem "Detete primeiro os batimentos".
   - Opção inválida → mensagem e repetir o menu.
   - Incluir no menu a opção `(I)rregularidades` (opcional, da Pessoa C).

### Como testar sozinho
Não depende de ninguém: só precisa do `ecg.csv`. Para as opções D, F, G, I criar funções
provisórias no próprio `ecg.py` que apenas fazem `print("por implementar")` e devolvem `[]`
quando aplicável — são substituídas na integração por `from deteccao import ...` etc.

### Critérios de "feito"
- `len(sinal) == 45000`, `t[0] == 0.0`, `t[-1] ≈ 179.996`, duração impressa = 180 s.
- O gráfico completo é parecido com a Figura 1.
- Ampliar 0–10 s mostra ~11 batimentos, como na Figura 2.
- O menu nunca termina com erro.

---

## 3. Pessoa B — Deteção de batimentos e validação de entradas

**Opções:** (D)eteção de batimentos + ponto opcional 8 (validação).

### Tarefas

1. **`detetar_batimentos(sinal, t)`** → devolve `picos`
   - Pedir o limiar (mV) ao utilizador (sugestão a mostrar: 0,5 mV).
   - Um índice `i` (entre 1 e `len(sinal)-2`) é candidato se
     `sinal[i] > sinal[i-1]` **e** `sinal[i] > sinal[i+1]` **e** `sinal[i] > limiar`.
   - Separação mínima de 0,2 s (= 50 amostras): se um candidato estiver a menos de 0,2 s do
     último pico guardado, ficar só com o **maior** dos dois (substituir se o novo for maior).
   - Imprimir o número de picos encontrados.
   - Gráfico do ECG com os picos marcados (triângulos vermelhos, como na Figura 2):
     `plot(t, sinal)` + `plot(tempos_picos, valores_picos, "rv")`.
     Sugestão: mostrar só os primeiros 10 s, ou o sinal completo e deixar o zoom do matplotlib.
2. **`ler_float(msg, minimo=None, maximo=None)`** e **`ler_inteiro(...)`** (opcional 8)
   - Ciclo que repete o `input` até o valor ser válido.
   - Usar `try/except ValueError` para texto em vez de número
     (se `try/except` não tiver sido dado nas aulas, justificar no `grupo.txt`; alternativa:
     validar a string à mão com `replace(".", "", 1)` + `isdigit()` e tratar o sinal `-`).
   - Se `minimo`/`maximo` não forem `None`, verificar os limites e explicar o erro.
   - Estas funções serão usadas por A (ampliar), B (limiar) e C (nº de classes).

### Como testar sozinho
Não depende de ninguém. Para obter os dados basta, no fundo de `deteccao.py`:

```python
if __name__ == "__main__":
    sinal = []
    for linha in open("ecg.csv"):
        for v in linha.strip().split(","):
            if v != "":
                sinal.append(float(v))
    t = [i * 0.004 for i in range(len(sinal))]
    picos = detetar_batimentos(sinal, t)
```

(Este bloco é só para testes e não interfere quando o ficheiro for importado.)

### Critérios de "feito"
- Com limiar 0,5 mV → cerca de **197** picos; nos primeiros 10 s o gráfico é igual à Figura 2.
- Nenhum par de picos consecutivos a menos de 0,2 s.
- `ler_float("x: ", 0, 10)` com entradas `abc`, `-3`, `20`, `5` → só aceita o `5`, sem rebentar.

---

## 4. Pessoa C — Frequência cardíaca, gravação e irregularidades

**Opções:** (F)requência cardíaca, (G)ravar batimentos + opcional (I)rregularidades.

### Tarefas

1. **`calcular_rr(t, picos)`** → lista com `t[picos[k+1]] - t[picos[k]]`.
2. **`frequencia_cardiaca(t, picos)`**
   - Calcular RR, FC média (`60 / média(rr)`), FC mínima (`60 / max(rr)`) e máxima (`60 / min(rr)`).
   - Imprimir os três valores (bpm, 0 ou 1 casa decimal).
   - Pedir o número de classes e mostrar o histograma dos RR com `plt.hist(rr, bins=n, edgecolor="black")`,
     título `"FC média XX bpm"`, eixos "Intervalo RR (s)" e "N.º de batimentos" (Figura 3).
3. **`formatar_hora(segundos)`** → `"hh:mm:ss.sss"`
   - Somar `HORA_INICIAL` (10:15:00), separar horas, minutos e segundos com `//` e `%`.
   - Ex.: `formatar_hora(0.0)` → `"10:15:00.000"`; `formatar_hora(65.5)` → `"10:16:05.500"`.
   - Atenção ao arredondamento: trabalhar em milissegundos inteiros (`round(s * 1000)`) evita `59.9999`.
4. **`gravar_batimentos(t, picos, nome)`**
   - Uma linha por pico: `hora<TAB>RR`, ex.: `10:15:00.880\t-` (primeiro) e `10:15:01.420\t0.540`.
   - Imprimir quantas linhas foram gravadas.
5. **`irregularidades(sinal, t, picos)`** *(opcional 7)*
   - Para cada RR a partir do 6.º: comparar com a média dos 5 RR anteriores;
     é irregular se `abs(rr[k] - media5) > 0.2 * media5`.
   - O batimento irregular é o pico no fim desse intervalo (`picos[k+1]`).
   - Imprimir a hora de cada um (`formatar_hora`) e o total.
   - Gráfico do ECG com picos normais num marcador e irregulares **a vermelho**.

### Como testar sozinho
Não precisa de esperar pela deteção da Pessoa B: usar picos falsos com o formato do contrato.

```python
if __name__ == "__main__":
    t = [i * 0.004 for i in range(45000)]
    sinal = [0.0] * 45000
    # picos falsos: maioria a ~0.9 s, alguns curtos (0.52 s) e longos (1.3 s)
    picos = []
    i = 200
    k = 0
    while i < 45000:
        picos.append(i)
        if k % 7 == 3:
            i += 130     # 0.52 s (extrassístole)
        elif k % 7 == 4:
            i += 325     # 1.30 s (pausa compensatória)
        else:
            i += 225     # 0.90 s
        k += 1
    frequencia_cardiaca(t, picos)
    gravar_batimentos(t, picos)
    irregularidades(sinal, t, picos)
```

Depois, para confirmar com dados reais, pode carregar o `ecg.csv` como no exemplo da Pessoa B.

### Critérios de "feito"
- Com os picos reais (quando integrados): FC média ≈ 66 bpm, mín ≈ 43, máx ≈ 117;
  histograma com 3 grupos (≈0,55 s, ≈0,9 s, ≈1,3 s) como na Figura 3.
- `batimentos.txt` abre num editor e tem uma linha por pico, separadas por TAB.
- Com os picos falsos, as extrassístoles (0,52 s) aparecem como irregulares.

---

## 5. Entrega e integração (no fim, todos juntos — ~1 h)

1. A pessoa A faz `from deteccao import detetar_batimentos`, `from entrada import ler_float, ler_inteiro`,
   `from frequencia import ...` e apaga as funções provisórias.
2. Substituir os `float(input(...))` / `int(input(...))` por `ler_float` / `ler_inteiro`.
3. Teste completo: C → V → A (0–10) → D (0,5) → F (20 classes) → G → I → T, e também entradas inválidas.
4. **`grupo.txt`**: cada pessoa escreve
   - as tarefas em que contribuiu;
   - **as suas próprias** interações com IA (ferramenta, prompt integral, resposta ou link,
     parte do projeto, aproveitamento, alterações);
   - no fim, a reflexão crítica (5–10 linhas) escrita em conjunto;
   - funções/bibliotecas fora da matéria e porquê (ex.: `try/except`, se for o caso).
5. **Cada elemento deve saber explicar o código dos outros** — na discussão qualquer um pode ser
   chamado a explicar qualquer parte. Reservem 30 min para cada pessoa explicar o seu módulo aos outros.

## Resumo da distribuição

| Pessoa | Opções | Funções | Depende de |
|---|---|---|---|
| A | C, V, A, T + menu | `carregar_ficheiro`, `visualizar_sinal`, `ampliar`, `menu`, `main` | ninguém (stubs) |
| B | D + validação (8) | `detetar_batimentos`, `ler_float`, `ler_inteiro` | ninguém (lê o CSV no teste) |
| C | F, G + I (7) | `calcular_rr`, `frequencia_cardiaca`, `formatar_hora`, `gravar_batimentos`, `irregularidades` | ninguém (picos falsos) |
