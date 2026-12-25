# Export GSE303070 Seurat RDS (Assay5, Nanostring layer) to flat tables for Python analysis.
# Only I/O extraction is done in R; all downstream statistics are in Python.
root <- "C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/manuscript_data"
rds_dir <- file.path(root, "GSE303070_rds")
out_dir <- root
# Use only the 352 Processed/*.rds members from the tar; two stray copies in the
# parent folder were extracted earlier for format testing and must not be double-counted.
files <- sort(list.files(file.path(rds_dir, "Processed"), pattern = "\\.rds$", full.names = TRUE))
cat("Found", length(files), "RDS files\n")

# Accumulate per-Sample_Slide gene sums in sparse-friendly list
ss_counts <- list()
ss_meta <- list()
manifest <- list()
cell_rows <- list()
all_genes <- character(0)

for (i in seq_along(files)) {
  f <- files[i]
  x <- readRDS(f)
  a <- x@assays[["Nanostring"]]
  cnt <- a@layers$counts            # dgCMatrix: genes x cells
  gn <- rownames(a@features)
  cn <- colnames(a)
  m <- x@meta.data
  stopifnot(identical(rownames(m), cn))

  ss <- as.character(unique(m$Sample_Slide))
  smp <- as.character(unique(m$Sample))
  st <- as.character(unique(m$Sample_type))
  sl <- unique(m$Slide_short)
  don <- as.character(unique(m$Donor))
  stopifnot(length(ss) == 1, length(smp) == 1, length(st) == 1)

  # gene-level column sums for this FOV, accumulated by gene NAME (V1/V2 panels differ)
  gs <- setNames(as.numeric(rowSums(cnt)), gn)
  cur <- ss_counts[[ss]]
  if (is.null(cur)) cur <- numeric(0)
  hit <- names(gs) %in% names(cur)
  if (any(hit)) cur[names(gs)[hit]] <- cur[names(gs)[hit]] + gs[hit]
  if (any(!hit)) cur <- c(cur, gs[!hit])
  ss_counts[[ss]] <- cur
  all_genes <- union(all_genes, gn)
  ss_meta[[ss]] <- data.frame(Sample_Slide = ss, Sample = smp, Sample_type = st,
                              Slide_short = sl, Donor = don,
                              n_fov_cells = ncol(cnt), n_fov_genes = length(gn),
                              fov_sum_counts = sum(cnt), stringsAsFactors = FALSE)
  manifest[[i]] <- data.frame(file = basename(f), Sample_Slide = ss, Sample = smp,
                              Sample_type = st, Slide_short = sl,
                              n_cells = ncol(cnt), n_genes = length(gn),
                              sum_counts = sum(cnt),
                              FXYD5_present = as.integer("FXYD5" %in% gn),
                              PIGR_present = as.integer("PIGR" %in% gn),
                              stringsAsFactors = FALSE)

  # cell-level marker rows (sparse extraction, no dense conversion of full matrix)
  marker_genes <- c("EPCAM","KRT8","KRT18","KRT19","CDH1","KRT7","ERBB2","KRT17","KRT5","KRT14",
                    "PTPRC","CD68","CD3E","CD3D","CD8A","CD4","CD79A","MS4A1","LYZ",
                    "COL1A1","COL1A2","DCN","FAP","LUM","PDGFRB","ACTA2","COL3A1",
                    "PIGR","CEACAM6","TACSTD2","AGR2","OLFM4","REG1A","KRT20","S100A8","S100A9","CXCL8")
  mk <- lapply(marker_genes, function(g) {
    if (g %in% gn) as.numeric(cnt[which(gn == g), ]) else rep(0, ncol(cnt))
  })
  names(mk) <- marker_genes
  fx <- if ("FXYD5" %in% gn) as.numeric(cnt[which(gn == "FXYD5"), ]) else rep(NA_real_, ncol(cnt))
  cell_rows[[i]] <- data.frame(
    Barcode = m$Barcode,
    Sample_Slide = ss, Sample = smp, Sample_type = st, Slide_short = sl,
    Donor = don, fov = m$fov,
    FXYD5 = fx,
    mk,
    total_counts = as.numeric(colSums(cnt)),
    n_genes = as.numeric(colSums(cnt > 0)),
    nCount_RNA = m$nCount_RNA, nFeature_RNA = m$nFeature_RNA,
    Manual_toplevel_pred = m$Manual_toplevel_pred,
    Quality = m$Quality,
    check.names = FALSE, stringsAsFactors = FALSE
  )
  if (i %% 50 == 0) cat("processed", i, "/", length(files), "\n")
}

# Pseudobulk matrix: genes x Sample_Slide
ss_names <- sort(names(ss_counts))
pb <- do.call(cbind, lapply(ss_counts[ss_names], function(v) {
  out <- numeric(length(all_genes)); names(out) <- all_genes
  out[names(v)] <- v; out
}))
colnames(pb) <- ss_names
write.csv(data.frame(Gene = rownames(pb), pb, check.names = FALSE),
          file.path(out_dir, "gse303070_pseudobulk_rawcounts.csv"), row.names = FALSE)

ss_df <- do.call(rbind, ss_meta[ss_names])
write.csv(ss_df, file.path(out_dir, "gse303070_sampleslide_manifest.csv"), row.names = FALSE)

man <- do.call(rbind, manifest)
write.csv(man, file.path(out_dir, "gse303070_rds_manifest.csv"), row.names = FALSE)

cells <- do.call(rbind, cell_rows)
write.csv(cells, file.path(out_dir, "gse303070_cell_markers.csv"), row.names = FALSE)

cat("DONE genes:", length(all_genes), "Sample_Slide:", length(ss_names),
    "cells:", nrow(cells), "\n")
cat("FXYD5 present in FOVs:", sum(man$FXYD5_present), "/", nrow(man),
    " PIGR present in FOVs:", sum(man$PIGR_present), "/", nrow(man), "\n")
