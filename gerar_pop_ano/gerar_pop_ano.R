# =====================================================================
# gerar_pop_ano.R — gera pop_bairro_idade_raca_AAAA.csv para um novo ano
#
# Mesmo formato dos arquivos em uso (separador ";", UTF-8):
#   ANO;DS;NOME_DS;COD_BAIRRO;NOME_BAIRRO;COD_PB;NOME_PB;IDADE;FXET;SEXO;RACA;FREQ
# Mesma metodologia da base 2000–2026 (versão 5.1):
#   1. total do ano × participação de cada célula DS × sexo × faixa × raça
#      (tendência entre os Censos 2010 e 2022), arredondada pelo maior resto;
#   2. cada célula do DS repartida entre os bairros pela proporção de 2022;
#   3. idade simples: proporção de cada idade dentro da faixa (DS × sexo),
#      arredondada com as duas margens (bairro × raça × faixa e DS × idade).
#
# USO (só R base, sem pacotes):
#   - Edite ANO, TOTAL e FONTE abaixo e rode o script inteiro
#     (no RStudio: abra e clique em Source), com a pasta deste script
#     como diretório de trabalho; ou
#   - pela linha de comando: Rscript gerar_pop_ano.R 2027 2550000 IBGE ; ou
#   - pelo Alteryx (gerar_pop_ano.yxmd), que grava parametros.csv e chama este script.
#   Prioridade: argumentos > valores abaixo (se TOTAL preenchido) > parametros.csv.
# Precisa da pasta coeficientes/ ao lado deste script.
# Saída: saida/pop_bairro_idade_raca_AAAA.csv
# =====================================================================
ANO   <- 2027
TOTAL <- NA            # população total de Salvador no ano, ex.: 2550000
FONTE <- "IBGE"
# ---------------------------------------------------------------------

local({
  a <- commandArgs(trailingOnly = TRUE)
  if (length(a) >= 2) { ANO <- as.integer(a[1]); TOTAL <- as.numeric(a[2]); if (length(a) >= 3) FONTE <- paste(a[-(1:2)], collapse = " ") }
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  base <- if (length(f)) dirname(normalizePath(f)) else getwd()
  pf <- file.path(base, "parametros.csv")
  if (length(a) < 2 && is.na(TOTAL) && file.exists(pf)) {        # vindo do Alteryx
    p <- read.csv(pf, stringsAsFactors = FALSE, check.names = FALSE, colClasses = "character")
    names(p) <- toupper(gsub("[^A-Za-z_]", "", names(p)))        # tira BOM e espaços
    ANO <- as.integer(p$ANO[1]); TOTAL <- suppressWarnings(as.numeric(gsub("[^0-9]", "", p$TOTAL[1]))); if (!is.null(p$FONTE)) FONTE <- p$FONTE[1]
    if (is.na(TOTAL)) stop("TOTAL vazio na ferramenta 1 do Alteryx: preencha a população do ano.")
  }
  co <- file.path(base, "coeficientes")
  if (!dir.exists(co)) stop("Pasta coeficientes/ não encontrada em ", base, ". Defina o diretório de trabalho na pasta do script.")
  ano <- as.integer(ANO); Tt <- round(as.numeric(TOTAL))
  if (is.na(Tt) || Tt <= 0) stop("Preencha TOTAL com a população do ano.")
  le <- function(x) read.csv(file.path(co, x), stringsAsFactors = FALSE, encoding = "UTF-8")
  cd <- le("coef_ds_celula.csv"); cd <- cd[cd$ANO == ano, ]
  if (!nrow(cd)) stop("Não há coeficientes para ", ano, " (disponíveis: ", paste(range(le("coef_ds_celula.csv")$ANO), collapse = "–"), ").")
  cd <- cd[order(cd$ORDEM), ]
  cu <- le("coef_unidade.csv"); ci <- le("coef_idade.csv"); ci <- ci[ci$ANO == ano, ]
  bai <- le("bairros.csv"); dsn <- le("ds.csv"); pbd <- le("prefeituras_bairro.csv")

  maior_resto <- function(x, total) {                      # igual a R/funcoes.R
    fl <- floor(x); rem <- as.integer(round(total - sum(fl)))
    if (rem > 0) { o <- order(-(x - fl), seq_along(x))[seq_len(rem)]; fl[o] <- fl[o] + 1 }
    as.integer(fl)
  }
  # ---- 1. células DS × sexo × faixa × raça
  cd$XD <- maior_resto(cd$S * Tt, Tt)
  kds <- paste(cd$DS, cd$SEXO, cd$FXET, cd$RACA)
  # ---- 2. bairros (maior resto dentro da célula do DS; desempate pela unidade)
  ch <- paste(cu$DS, cu$SEXO, cu$FXET, cu$RACA)
  XDu <- cd$XD[match(ch, kds)]
  X <- XDu * cu$SH; FL <- floor(X + 1e-9); FR <- X - FL
  falta <- XDu - ave(FL, ch, FUN = sum)
  o <- order(ch, -FR, cu$UNIDADE)
  pos <- integer(length(X)); pos[o] <- ave(seq_along(o), ch[o], FUN = seq_along)
  cu$FREQ <- as.integer(FL + (pos <= falta))
  stopifnot(sum(cu$FREQ) == Tt)
  # ---- 3a. DS × sexo × idade simples
  ft <- aggregate(FREQ ~ DS + SEXO + FXET, cu, sum)
  ci <- ci[order(ci$DS, ci$SEXO, ci$IDADE), ]
  ci$TOT <- ft$FREQ[match(paste(ci$DS, ci$SEXO, ci$FXET), paste(ft$DS, ft$SEXO, ft$FXET))]
  ci$TOT[is.na(ci$TOT)] <- 0
  g <- paste(ci$DS, ci$SEXO, ci$FXET)
  ci$FREQ <- 0L
  for (k in unique(g)) { m <- which(g == k); ci$FREQ[m] <- maior_resto(ci$Q[m] * ci$TOT[m][1], ci$TOT[m][1]) }
  # ---- 3b. bairro × raça × idade (arredondamento com duas margens, igual a R/06)
  cu <- cu[order(cu$DS, cu$SEXO, cu$FXET, cu$COD_BAIRRO, cu$RACA), ]
  kb <- split(seq_len(nrow(cu)), paste(cu$DS, cu$SEXO, cu$FXET), drop = TRUE)
  ki <- split(seq_len(nrow(ci)), g, drop = TRUE)
  saida <- vector("list", length(kb)); z <- 0
  for (gg in names(kb)) {
    ib <- kb[[gg]]; ia <- ki[[gg]]
    B <- cu$FREQ[ib]; A <- ci$FREQ[ia]; n <- length(B); m <- length(A)
    stopifnot(sum(A) == sum(B))
    if (m == 1) { Xm <- matrix(B, n, 1) } else {
      Xm <- if (sum(A) > 0) outer(B, A / sum(A)) else matrix(0, n, m)
      Xi <- floor(Xm); r <- B - rowSums(Xi); cc <- A - colSums(Xi)
      if (sum(r) > 0) {
        fr <- as.vector(t(Xm - Xi)); ordem <- order(-fr, seq_along(fr))
        for (q in ordem) {
          i <- (q - 1) %/% m + 1; j <- (q - 1) %% m + 1
          if (r[i] > 0 && cc[j] > 0) { Xi[i, j] <- Xi[i, j] + 1; r[i] <- r[i] - 1; cc[j] <- cc[j] - 1 }
        }
        for (i in which(r > 0)) for (j in which(cc > 0)) { d <- min(r[i], cc[j]); Xi[i, j] <- Xi[i, j] + d; r[i] <- r[i] - d; cc[j] <- cc[j] - d }
      }
      Xm <- Xi
    }
    z <- z + 1
    saida[[z]] <- data.frame(DS = cu$DS[ib][1], COD_BAIRRO = rep(cu$COD_BAIRRO[ib], each = m), IDADE = rep(ci$IDADE[ia], times = n),
                             FXET = cu$FXET[ib][1], SEXO = cu$SEXO[ib][1], RACA = rep(cu$RACA[ib], each = m), FREQ = as.integer(as.vector(t(Xm))))
  }
  res <- do.call(rbind, saida); res <- res[res$FREQ > 0, ]
  # bairros sem população: uma linha com FREQ = 0 (como nos anos anteriores)
  sem <- bai[!bai$COD_BAIRRO %in% cu$COD_BAIRRO, ]
  if (nrow(sem)) res <- rbind(res, data.frame(DS = sem$DS_PRINCIPAL, COD_BAIRRO = sem$COD_BAIRRO, IDADE = 0L, FXET = 1L, SEXO = 1L, RACA = 1L, FREQ = 0L))
  res$ANO <- ano
  res$NOME_DS <- dsn$NOME_DS[match(res$DS, dsn$DS)]
  res$NOME_BAIRRO <- bai$BAIRRO[match(res$COD_BAIRRO, bai$COD_BAIRRO)]
  res$COD_PB <- bai$COD_PB[match(res$COD_BAIRRO, bai$COD_BAIRRO)]
  res$NOME_PB <- pbd$NOME_PB[match(res$COD_PB, pbd$COD_PB)]
  res <- res[order(res$DS, res$COD_BAIRRO, res$IDADE, res$SEXO, res$RACA),
             c("ANO", "DS", "NOME_DS", "COD_BAIRRO", "NOME_BAIRRO", "COD_PB", "NOME_PB", "IDADE", "FXET", "SEXO", "RACA", "FREQ")]
  stopifnot(sum(res$FREQ) == Tt, !anyNA(res))
  dir.create(file.path(base, "saida"), showWarnings = FALSE)
  arq <- file.path(base, "saida", sprintf("pop_bairro_idade_raca_%d.csv", ano))
  con <- file(arq, "w", encoding = "UTF-8"); cat("﻿", file = con)
  write.table(res, con, sep = ";", row.names = FALSE, quote = FALSE); close(con)
  cat(sprintf("%d: %s habitantes (%s) | %d linhas | %s\n", ano, format(Tt, big.mark = ".", decimal.mark = ","), FONTE, nrow(res), arq))
  rs <- aggregate(FREQ ~ DS + NOME_DS, res, sum); names(rs)[3] <- "POP"; rs <- rs[order(rs$DS), ]
  rs <- rbind(rs, data.frame(DS = 99, NOME_DS = "SALVADOR", POP = sum(res$FREQ)))
  rs <- cbind(ANO = ano, rs, FONTE = FONTE, ARQUIVO = basename(arq))
  write.csv(rs, file.path(base, "saida", "resumo_ultimo_ano.csv"), row.names = FALSE, fileEncoding = "UTF-8")
  print(rs[, c("DS", "NOME_DS", "POP")], row.names = FALSE)
})
