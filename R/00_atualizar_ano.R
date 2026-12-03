# =====================================================================
# 00_atualizar_ano.R — ATUALIZAÇÃO DA POPULAÇÃO EM UM PASSO
#
# 1. Preencha ANO, TOTAL e FONTE abaixo.
# 2. Com o diretório de trabalho na pasta do repositório (onde estão R/ e
#    dados/), rode o script inteiro:  source("R/00_atualizar_ano.R")
#
# O script grava o total em dados/entrada/totais_municipais.csv (substitui
# o valor se o ano já existir, guardando cópia de segurança), roda 04 → 07
# e mostra um resumo do ano por DS e por Prefeitura-Bairro.
# Toda a estrutura (DS, PB, bairro, sexo, faixa, idade simples, raça/cor)
# é recalculada a partir do novo total. Os anos já existentes não mudam.
#
# Pode ser rodado de novo quando o IBGE revisar o número: basta trocar
# TOTAL e FONTE.
# =====================================================================
ANO   <- 2027
TOTAL <- NA                          # população total de Salvador no ano (inteiro), ex.: 2550000
FONTE <- "IBGE"                      # ex.: "IBGE", "TCU/IBGE", "SMS (estimativa própria)"
# ---------------------------------------------------------------------

local({
  raiz <- getwd()
  if (!file.exists(file.path(raiz, "R", "04_atualizar_populacao.R")))
    stop("Defina o diretório de trabalho na pasta do repositório (onde estão R/ e dados/).")
  ano <- as.integer(ANO); total <- round(as.numeric(TOTAL))
  if (is.na(ano) || ano <= 2022) stop("ANO deve ser posterior a 2022 (2000, 2010 e 2022 são censos).")
  if (is.na(total) || total <= 0) stop("Preencha TOTAL com a população do ano (número positivo).")

  # ---- 1. grava o total ------------------------------------------------
  arq_t <- file.path(raiz, "dados/entrada/totais_municipais.csv")
  tot <- read.csv(arq_t, stringsAsFactors = FALSE)
  bkp <- file.path(raiz, "dados/entrada", sprintf("totais_municipais_backup_%s.csv", format(Sys.time(), "%Y%m%d_%H%M%S")))
  file.copy(arq_t, bkp)
  if (ano %in% tot$ANO) {
    cat(sprintf("Ano %d já existia (total %s, fonte %s): substituído.\n", ano,
                format(tot$TOTAL[tot$ANO == ano], big.mark = ".", decimal.mark = ","), tot$FONTE[tot$ANO == ano]))
    tot <- tot[tot$ANO != ano, ]
  }
  faltam <- setdiff(seq(2023, ano), tot$ANO)
  if (length(faltam) > 1 || (length(faltam) == 1 && faltam != ano))
    warning("Faltam totais para: ", paste(setdiff(faltam, ano), collapse = ", "), ". Esses anos não serão gerados.")
  tot <- rbind(tot, data.frame(ANO = ano, TOTAL = total, FONTE = FONTE, CENSITARIO = 0))
  tot <- tot[order(tot$ANO), ]
  write.csv(tot, arq_t, row.names = FALSE, fileEncoding = "UTF-8")
  cat(sprintf("Total de %d gravado: %s (%s). Cópia de segurança: %s\n", ano, format(total, big.mark = ".", decimal.mark = ","), FONTE, basename(bkp)))

  # ---- 2. recalcula a estrutura -----------------------------------------
  for (s in c("04_atualizar_populacao.R", "05_idade_simples.R", "06_bairro_idade_raca.R", "07_exportar_por_ano.R")) {
    cat("\n>>> Rodando", s, "\n")
    source(file.path(raiz, "R", s), local = new.env())
  }

  # ---- 3. resumo do ano --------------------------------------------------
  ult <- function(p) sort(list.files(file.path(raiz, "resultados"), pattern = p, full.names = TRUE), decreasing = TRUE)[1]
  pop <- read.csv(ult("^populacao_salvador_bairro_ds_\\d{4}_\\d{4}\\.csv$"))
  stopifnot(sum(pop$FREQ[pop$ANO == ano]) == total)
  ds <- read.csv(file.path(raiz, "dados/dicionarios/ds.csv"))
  pbd <- read.csv(file.path(raiz, "dados/dicionarios/prefeituras_bairro.csv"))
  resumo <- function(campo, nomes, rot) {
    a <- tapply(pop$FREQ[pop$ANO == ano], pop[[campo]][pop$ANO == ano], sum)
    b <- tapply(pop$FREQ[pop$ANO == ano - 1], pop[[campo]][pop$ANO == ano - 1], sum)
    out <- data.frame(COD = as.integer(names(a)), NOME = nomes[match(as.integer(names(a)), nomes[[1]]), 2],
                      POP_ANTERIOR = as.integer(b[names(a)]), POP = as.integer(a))
    out$VAR_PCT <- round(100 * (out$POP / out$POP_ANTERIOR - 1), 2)
    names(out)[1:2] <- rot; out
  }
  cat(sprintf("\n===== %d: %s habitantes (%s) =====\n", ano, format(total, big.mark = ".", decimal.mark = ","), FONTE))
  print(resumo("DS", ds, c("DS", "NOME_DS")), row.names = FALSE)
  print(resumo("COD_PB", pbd[, c("COD_PB", "NOME_PB")], c("COD_PB", "NOME_PB")), row.names = FALSE)
  cat("\nArquivos atualizados em resultados/ (tabela do TabNet, DS × idade, bairro × idade × raça,",
      "série por Prefeitura-Bairro e zip por ano).\n")
})
