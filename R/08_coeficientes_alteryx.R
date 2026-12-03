# =====================================================================
# 08_coeficientes_alteryx.R — tabelas de coeficientes para o fluxo Alteryx
#
# O fluxo alteryx/atualizar_populacao.yxmd recebe ANO e TOTAL e reproduz o
# R/04 (DS, PB, bairro, sexo, faixa, raça) e o R/05 (DS × idade simples)
# multiplicando o total por coeficientes que dependem só do ano e das
# estruturas censitárias (não do total). Este script gera esses coeficientes.
# Rode de novo só se as estruturas (dados/estrutura) ou os dicionários mudarem
# ou se precisar de anos além de ANO_FIM.
#
# Saída: alteryx/coeficientes/
#   coef_ds_celula.csv   ANO, DS, SEXO, FXET, RACA, ORDEM, S
#   coef_unidade.csv     DS, SEXO, FXET, RACA, UNIDADE, COD_BAIRRO, COD_PB, SH
#   coef_idade.csv       ANO, DS, SEXO, FXET, IDADE, Q
#   bairros_sem_populacao.csv  DS, COD_PB, COD_BAIRRO, FXET, SEXO, RACA
# Números gravados com 22 casas decimais (sem notação científica), para o Alteryx chegar
# aos mesmos inteiros que o R.
# =====================================================================
ANO_INI <- 2023
ANO_FIM <- 2040
# ---------------------------------------------------------------------
local({
  raiz <- getwd()
  le <- function(a) { d <- read.csv(file.path(raiz, "dados/estrutura", a)); d[order(d$UNIDADE, d$SEXO, d$FXET, d$RACA), ] }
  e10 <- le("estrutura_2010_unidade.csv"); e22 <- le("estrutura_2022_unidade.csv")
  cel <- e10[, c("UNIDADE", "DS", "COD_BAIRRO", "SEXO", "FXET", "RACA")]
  C10 <- e10$POP; C22 <- e22$POP
  part <- function(C, eps) (C + eps) / sum(C + eps)
  chave_ds <- paste(cel$DS, cel$SEXO, cel$FXET, cel$RACA)
  ds_cel <- unique(cel[order(cel$DS, cel$SEXO, cel$FXET, cel$RACA), c("DS", "SEXO", "FXET", "RACA")])
  kds <- paste(ds_cel$DS, ds_cel$SEXO, ds_cel$FXET, ds_cel$RACA)
  D10 <- as.numeric(tapply(C10, factor(chave_ds, levels = kds), sum))
  D22 <- as.numeric(tapply(C22, factor(chave_ds, levels = kds), sum))
  d10 <- part(D10, 0.5); d22 <- part(D22, 0.5)
  D22u <- D22[match(chave_ds, kds)]
  tot_u <- tapply(C22, cel$UNIDADE, sum); tot_dsu <- tapply(tot_u, tapply(cel$DS, cel$UNIDADE, `[`, 1), sum)
  sh_fb <- as.numeric(tot_u[as.character(cel$UNIDADE)] / tot_dsu[as.character(cel$DS)])
  SH <- ifelse(D22u > 0, C22 / ifelse(D22u > 0, D22u, 1), sh_fb)
  g17 <- function(x) sprintf("%.22f", x)   # decimal fixo (sem notação científica), precisão total do double

  out <- file.path(raiz, "alteryx", "coeficientes"); dir.create(out, recursive = TRUE, showWarnings = FALSE)
  # 1. participação de cada célula DS × sexo × faixa × raça no total do ano (= R/04, extrapola)
  cd <- do.call(rbind, lapply(ANO_INI:ANO_FIM, function(ano) {
    w <- (ano - 2010) / 12
    s <- exp((1 - w) * log(d10) + w * log(d22)); s <- s / sum(s)
    data.frame(ANO = ano, ds_cel, ORDEM = seq_along(kds), S = g17(s))
  }))
  write.csv(cd, file.path(out, "coef_ds_celula.csv"), row.names = FALSE, quote = FALSE)
  # 2. repartição de cada célula do DS entre as unidades bairro × DS (proporção de 2022)
  dic <- read.csv(file.path(raiz, "dados/dicionarios/bairros.csv"))
  cu <- data.frame(cel[, c("DS", "SEXO", "FXET", "RACA", "UNIDADE", "COD_BAIRRO")],
                   COD_PB = dic$COD_PB[match(cel$COD_BAIRRO, dic$COD_BAIRRO)], SH = g17(SH))
  stopifnot(!anyNA(cu$COD_PB))
  write.csv(cu, file.path(out, "coef_unidade.csv"), row.names = FALSE, quote = FALSE)
  # 3. proporção de cada idade simples dentro da faixa, por DS × sexo (= R/05)
  prop <- read.csv(file.path(raiz, "dados/estrutura/proporcao_idade_simples_na_faixa.csv"))
  prop <- prop[order(prop$DS, prop$SEXO, prop$IDADE), ]
  eps <- 1e-6; grp <- paste(prop$DS, prop$SEXO, prop$FXET)
  ci <- do.call(rbind, lapply(ANO_INI:ANO_FIM, function(ano) {
    w <- (ano - 2010) / 12
    q <- exp((1 - w) * log(prop$P2010 + eps) + w * log(prop$P2022 + eps))
    data.frame(ANO = ano, prop[, c("DS", "SEXO", "FXET", "IDADE")], Q = g17(q / ave(q, grp, FUN = sum)))
  }))
  write.csv(ci, file.path(out, "coef_idade.csv"), row.names = FALSE, quote = FALSE)
  # 4. bairros oficiais sem população (linhas com FREQ = 0)
  sem <- dic[!dic$COD_BAIRRO %in% cel$COD_BAIRRO, ]
  z <- expand.grid(RACA = 1:5, FXET = 1:18, SEXO = 1:2, COD_BAIRRO = sem$COD_BAIRRO)
  z$DS <- sem$DS_PRINCIPAL[match(z$COD_BAIRRO, sem$COD_BAIRRO)]; z$COD_PB <- sem$COD_PB[match(z$COD_BAIRRO, sem$COD_BAIRRO)]
  write.csv(z[, c("DS", "COD_PB", "COD_BAIRRO", "FXET", "SEXO", "RACA")], file.path(out, "bairros_sem_populacao.csv"), row.names = FALSE, quote = FALSE)
  cat("Coeficientes gravados em", out, "para", ANO_INI, "a", ANO_FIM, "\n")
})
