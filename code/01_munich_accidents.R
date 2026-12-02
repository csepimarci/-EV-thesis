# =============================================================================
#  01_munich_accidents.R
#  Munich road accidents, 2016-2025 (side analysis, descriptive data step)
#
#  INPUT   data/raw/unfallatlas/Unfallorte20XX_CSV/*   (not in the repo, ~380 MB;
#          see data/README.md for the download steps)
#  OUTPUT  data/munich/munich_accidents.csv              one row per accident
#          data/munich/munich_monthly_by_group.csv       monthly counts by group and severity
#          data/munich/munich_yearly_by_group.csv        yearly counts and KSI share
#          data/munich/munich_car_pedestrian_by_light.csv
#
#  Run from the repository root:   Rscript code/01_munich_accidents.R
#  Packages: install.packages(c("readr","dplyr","tidyr"))
# =============================================================================
suppressMessages({library(readr); library(dplyr); library(tidyr)})

RAW <- "data/raw/unfallatlas"
OUT <- "data/munich"
if (!dir.exists(RAW)) stop("Raw Unfallatlas files not found in ", RAW,
                           " - see data/README.md. The processed CSVs in ", OUT, " are already in the repo.")
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)

# ---- 1. Read all years and keep Munich ---------------------------------------
# Munich (kreisfreie Stadt) = ULAND 09, UREGBEZ 1 (Oberbayern), UKREIS 62
files <- list.files(RAW, pattern = "\\.(csv|txt)$", recursive = TRUE, full.names = TRUE)
read_one <- function(p) {
  d <- read_delim(p, delim = ";", col_types = cols(.default = col_character()),
                  locale = locale(encoding = "UTF-8"), progress = FALSE)
  names(d) <- sub("^﻿", "", names(d))
  names(d)[names(d) == "IstSonstig"] <- "IstSonstige"   # spelling differs by year
  names(d)[names(d) == "LICHT"] <- "ULICHTVERH"         # 2017: light conditions named LICHT
  if (!"IstGkfz" %in% names(d)) d$IstGkfz <- "0"         # 2017: goods vehicles are in "other"
  d |> filter(as.integer(ULAND) == 9, as.integer(UREGBEZ) == 1, as.integer(UKREIS) == 62) |>
    transmute(year = as.integer(UJAHR), month = as.integer(UMONAT),
              severity = as.integer(UKATEGORIE), kind = as.integer(UART),
              car = as.integer(IstPKW), ped = as.integer(IstFuss), bike = as.integer(IstRad),
              moto = as.integer(IstKrad), goods = as.integer(IstGkfz), other = as.integer(IstSonstige),
              light = as.integer(ULICHTVERH))   # 0 daylight, 1 twilight, 2 darkness
}
M <- bind_rows(lapply(files, read_one))

# ---- 2. Who collided with whom (mutually exclusive groups) -------------------
M <- M |> mutate(
  group = case_when(
    car == 1 & ped == 1                    ~ "Car–pedestrian",
    car == 1 & bike == 1                   ~ "Car–bicycle",
    car == 1 & moto == 1                   ~ "Car–motorcycle",
    car == 1 & goods == 0 & other == 0     ~ "Car–car",
    car == 1                               ~ "Car–truck/bus/tram",
    TRUE                                   ~ "No car"),
  ksi  = as.integer(severity %in% c(1, 2)),   # killed or seriously injured
  date = as.Date(sprintf("%d-%02d-01", year, month)))
M$group <- factor(M$group, c("Car–pedestrian", "Car–bicycle", "Car–motorcycle", "Car–car",
                             "Car–truck/bus/tram", "No car"))
write_csv(M, file.path(OUT, "munich_accidents.csv"))

mon <- M |> count(date, group, name = "accidents") |>
  complete(date = seq(min(M$date), max(M$date), by = "month"), group, fill = list(accidents = 0)) |>
  left_join(M |> group_by(date, group) |>
              summarise(killed = sum(severity == 1), serious = sum(severity == 2),
                        slight = sum(severity == 3), .groups = "drop"), by = c("date", "group")) |>
  mutate(across(c(killed, serious, slight), ~ coalesce(.x, 0L)))
write_csv(mon, file.path(OUT, "munich_monthly_by_group.csv"))

yr <- M |> group_by(year, group) |>
  summarise(accidents = n(), killed = sum(severity == 1), serious = sum(severity == 2),
            slight = sum(severity == 3), ksi_share = 100 * mean(ksi), .groups = "drop")
write_csv(yr, file.path(OUT, "munich_yearly_by_group.csv"))

# car hits pedestrian: UART 6 (collision between vehicle and pedestrian) with a car involved
ped <- M |> filter(kind == 6, car == 1) |>
  mutate(light = ifelse(light == 0, "daylight", "twilight or darkness")) |>
  group_by(year, light) |>
  summarise(accidents = n(), killed = sum(severity == 1), serious = sum(severity == 2), .groups = "drop")
write_csv(ped, file.path(OUT, "munich_car_pedestrian_by_light.csv"))

print(yr |> group_by(group) |>
        summarise(accidents = sum(accidents), ksi_share = round(100 * (sum(killed) + sum(serious)) / sum(accidents), 1)))
