# Protocolo Metodológico para estimativa populacional de Salvador

[![DOI](https://zenodo.org/badge/1452138178.svg)](https://doi.org/10.5281/zenodo.24096844)

**Base populacional de Salvador por Distrito Sanitário (DS), Prefeitura-Bairro (PB), bairro, sexo, faixa etária, idade simples e raça/cor — 2000 a 2026**

Sala de Situação em Saúde de Salvador (SDSS) · Secretaria Municipal da Saúde de Salvador (SMS)

---


> **Atualizar um novo ano?** Veja [Gerar a população de um novo ano (Alteryx)](17-Gerar-a-populacao-de-um-novo-ano), onde há o pacote para baixar e o passo a passo.

## Para que serve

Esta base é o **denominador populacional** do **TabNet Salvador**, do **Painel Sociodemográfico/Socioambiental** e de todos os painéis de BI da SMS que calculam taxas, coberturas e incidências. Ela responde a uma necessidade antiga: ter, em um único arquivo e com método documentado, a população de Salvador desagregada por

| Dimensão | Categorias |
|---|---|
| Ano | 2000 a 2026 (atualizável a cada nova estimativa) |
| Distrito Sanitário | 12 DS |
| Prefeitura-Bairro | 10 PBs (cada bairro em uma única PB) |
| Bairro | 172 bairros oficiais (Lei 9.278/2017 e alterações, incluindo o Aquarius, Lei 9.778/2024, e a Boa Vista do Lobato, Lei 9.919/2025) |
| Sexo | Masculino, Feminino |
| Faixa etária | 18 faixas (as mesmas do antigo `pop14`) |
| Raça/cor | Branca, Preta, Amarela, Parda, Indígena (códigos IBGE/SIM/SINASC) |

A tabela oficial tem o layout:

```
ANO | DS | COD_PB | COD_BAIRRO | FXET | SEXO | RACA | FREQ
```

## Em uma frase

Os **totais municipais** vêm do Censo nos anos censitários (2000, 2010, 2022) e das estimativas oficiais **TCU/IBGE** nos demais anos. A **distribuição interna** (DS × PB × bairro × sexo × idade × raça) vem dos setores censitários de 2010 e 2022, nos limites atuais de bairro, DS e PB, pelo **Método da Razão Censitária com razões variáveis**, uma evolução do método usado até 2023 no TabNet Salvador. Desde a **versão 4**, os três anos censitários (2000, 2010, 2022) fecham exatamente com o IBGE em sexo, idade, raça e DS, e 2001–2009 são interpolados entre os Censos 2000 e 2010 (ver [Diálogo entre bases](13-Dialogo-entre-bases)).

## Navegação

1. [Contexto e objetivos](01-Contexto-e-objetivos)
2. [Fontes de dados](02-Fontes-de-dados)
3. [Diagnóstico das bases existentes](03-Diagnostico-das-bases)
4. [Método passo a passo](04-Metodo-passo-a-passo)
5. [Comparação entre métodos: Lagrange × Razão fixa × Razão variável](05-Comparacao-entre-metodos)
6. [Resultados](06-Resultados)
7. [Como atualizar a base (ex.: total de 2027)](07-Como-atualizar-a-base)
8. [Códigos R](08-Codigos-R)
9. [Limitações](09-Limitacoes)
10. [Referências](10-Referencias)
11. [Histórico de versões](11-Historico-de-versoes)
12. [População por idade simples](12-Idade-simples)
13. [Diálogo entre bases: IBGE, SESAB e Município](13-Dialogo-entre-bases)
14. [Versão 5: setores censitários de 2010](14-Versao-5-setores-2010)

Documento-síntese: [Protocolo Metodológico para estimativa populacional de Salvador](Protocolo-Metodológico-para-estimativa-populacional-de-Salvador)

## Equipe

- **Jessidenes Teixeira de Freitas Mendes Leal**
- **Rafaella Santiago Coutinho Santos**

## Como citar

> Leal JTFM, Santos RSC. Protocolo metodológico para estimativa populacional de Salvador por distrito sanitário, prefeitura-bairro, bairro, sexo, idade e raça/cor, 2000–2026. Salvador: Secretaria Municipal da Saúde de Salvador; 2026. doi:10.5281/zenodo.24096844

DOI: https://doi.org/10.5281/zenodo.24096844 (sempre aponta para a versão mais recente).
