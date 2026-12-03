# 17. Gerar a população de um novo ano (Alteryx)

Quando sair o total do ano, do IBGE ou de uma estimativa da SMS, o fluxo do Alteryx gera o arquivo **`pop_bairro_idade_raca_AAAA.csv`**:
- no mesmo formato e com o mesmo `DICIONARIO.xlsx` dos anos de 2000 a 2026;
- com a mesma metodologia da versão 5.1.

Ele fica em `ANO;DS;NOME_DS;COD_BAIRRO;NOME_BAIRRO;COD_PB;NOME_PB;IDADE;FXET;SEXO;RACA;FREQ`.

## Material

| | |
|---|---|
| ⬇️ **Pacote para baixar (zip)** | [downloads/gerar_pop_ano.zip](https://github.com/05071982/Protocolo-metodologico-populacao-salvador-ds-raca/raw/main/downloads/gerar_pop_ano.zip) |
| 📁 Pasta no repositório | [gerar_pop_ano/](https://github.com/05071982/Protocolo-metodologico-populacao-salvador-ds-raca/tree/main/gerar_pop_ano) |
| 📄 Passo a passo (LEIAME) | [gerar_pop_ano/LEIAME.txt](https://github.com/05071982/Protocolo-metodologico-populacao-salvador-ds-raca/blob/main/gerar_pop_ano/LEIAME.txt) |
| ⚙️ Fluxo do Alteryx | [gerar_pop_ano.yxmd](https://github.com/05071982/Protocolo-metodologico-populacao-salvador-ds-raca/blob/main/gerar_pop_ano/gerar_pop_ano.yxmd) |
| 🧮 Script de cálculo (R) | [gerar_pop_ano.R](https://github.com/05071982/Protocolo-metodologico-populacao-salvador-ds-raca/blob/main/gerar_pop_ano/gerar_pop_ano.R) |
| 📚 Dicionário | [dicionario/DICIONARIO.xlsx](https://github.com/05071982/Protocolo-metodologico-populacao-salvador-ds-raca/raw/main/gerar_pop_ano/dicionario/DICIONARIO.xlsx) |

## Instalação (só na primeira vez)

1. Baixe o zip e descompacte **direto no disco C:**. Deve ficar assim:

   ```
   C:\gerar_pop_ano\gerar_pop_ano.yxmd   ← fluxo do Alteryx
   C:\gerar_pop_ano\gerar_pop_ano.R      ← script que faz o cálculo
   C:\gerar_pop_ano\coeficientes\        ← coeficientes (valem até 2040)
   C:\gerar_pop_ano\dicionario\          ← DICIONARIO.xlsx
   C:\gerar_pop_ano\saida\               ← onde os arquivos são gravados
   ```

2. O computador precisa ter o **R instalado**; não é preciso abrir o R nem o RStudio. O fluxo está configurado para `C:\Program Files\R\R-4.3.2\bin\Rscript.exe`.

## A cada atualização

1. Abra `C:\gerar_pop_ano\gerar_pop_ano.yxmd` no Alteryx. Se aparecer o aviso "Atualizar para o AMP Engine", pode fechar.
2. Na **ferramenta 1 ("EDITE AQUI")**, preencha:
   - **ANO**: o ano, por exemplo 2027;
   - **TOTAL**: a população total de Salvador, só números, por exemplo 2550000;
   - **FONTE**: de onde veio o número (IBGE, TCU/IBGE ou SMS).
3. Clique em **Executar** (Ctrl+R). Leva poucos segundos.
4. Confira a **ferramenta 3**: há uma linha por Distrito Sanitário, e a linha **DS 99 (SALVADOR)** tem exatamente o total digitado.
5. Pegue o arquivo em `C:\gerar_pop_ano\saida\pop_bairro_idade_raca_AAAA.csv` e carregue no TabNet ou no BI, junto com os anos anteriores.

**O IBGE revisou o número?** Repita os passos 2 a 5 com o novo total; o arquivo do ano é substituído.

## Problemas comuns

| Situação | O que fazer |
|---|---|
| Erro na ferramenta 2 depois de atualizar o R | Ferramenta 2 (Executar Comando) → **Comando → Navegar** → `C:\Program Files\R\R-x.y.z\bin\Rscript.exe` da nova versão → salve o fluxo. |
| Mensagem "TOTAL vazio" | Preencha o TOTAL na ferramenta 1. |
| "Não há coeficientes para AAAA" | Os coeficientes vão até 2040. Depois disso, gere novos com [`R/08_coeficientes_alteryx.R`](https://github.com/05071982/Protocolo-metodologico-populacao-salvador-ds-raca/blob/main/R/08_coeficientes_alteryx.R). |
| A pasta mudou de lugar | Na ferramenta 2, ajuste Fonte de gravação (`parametros.csv`), Diretório de trabalho e Ler resultados (`saida\resumo_ultimo_ano.csv`). |

## Sem o Alteryx (opcional)

No prompt de comando:

```
"C:\Program Files\R\R-4.3.2\bin\Rscript.exe" C:\gerar_pop_ano\gerar_pop_ano.R 2027 2550000 IBGE
```

## Como o cálculo é feito

1. **Total por DS, sexo, faixa e raça.** O total do ano é multiplicado pela participação de cada célula DS × sexo × faixa × raça, segundo a tendência entre os Censos 2010 e 2022, e arredondado pelo maior resto ([página 4](04-Metodo-passo-a-passo)).
2. **Bairros.** Cada célula do DS é repartida entre os bairros pela proporção do Censo 2022.
3. **Idade simples.** Cada faixa é repartida pela proporção de cada idade dentro dela. O arredondamento respeita, ao mesmo tempo, o total do bairro e o total de cada idade no DS ([página 12](12-Idade-simples)).

**Por que o Alteryx chama o R:** a etapa 3 é um arredondamento sequencial com duas margens. As ferramentas padrão do Alteryx não fazem esse cálculo sem macro iterativa, e uma versão simplificada mudaria até 32 pessoas por idade num DS. Chamando o R, o resultado é idêntico ao da série.

**Conferência:** com o total de 2026 (2.559.945), o script reproduz byte a byte o arquivo `pop_bairro_idade_raca_2026.csv` que já está em uso.

Para gerar todas as bases de uma vez (tabela do TabNet, série por PB e arquivos por ano), use `R/00_atualizar_ano.R` ([página 7](07-Como-atualizar-a-base)).
