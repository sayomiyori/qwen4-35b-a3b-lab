<div align="center">

<img src="assets/hero-banner.svg" alt="qwen4-35b-a3b-lab — Замеры Qwen4-35B-A3B на 1×, 2× и 3× RTX 3090" width="100%" />

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/LANG-English-3A262B?style=flat-square&labelColor=140F11" alt="English" /></a>
  <img src="https://img.shields.io/badge/%D0%AF%D0%97%D0%AB%D0%9A-%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-DC2626?style=flat-square&labelColor=140F11" alt="Русский" />
  <a href="https://github.com/sayomiyori/qwen4-35b-a3b-lab/stargazers"><img src="https://img.shields.io/github/stars/sayomiyori/qwen4-35b-a3b-lab?style=flat-square&logo=github&logoColor=F4EEEC&color=DC2626&labelColor=140F11" alt="GitHub Stars" /></a>
  <a href="https://github.com/sayomiyori/qwen4-35b-a3b-lab/commits/main"><img src="https://img.shields.io/github/last-commit/sayomiyori/qwen4-35b-a3b-lab?style=flat-square&logo=git&logoColor=F4EEEC&color=8F292F&labelColor=140F11" alt="Last Commit" /></a>
  <a href="docs/single-rtx-3090-benchmarks.md"><img src="https://img.shields.io/badge/1%C3%97%203090-%D0%93%D0%B0%D0%B9%D0%B4-8F292F?style=flat-square&logo=nvidia&logoColor=F4EEEC&labelColor=140F11" alt="Гайд 1× 3090" /></a>
  <a href="docs/multi-card-3x3090.md"><img src="https://img.shields.io/badge/3%C3%97%203090-BAR1%20P2P-8F292F?style=flat-square&labelColor=140F11" alt="3× 3090 и BAR1 P2P" /></a>
  <a href="docs/stages.md"><img src="https://img.shields.io/badge/%D0%9B%D0%BE%D0%B3-34%20%D1%8D%D1%82%D0%B0%D0%BF%D0%B0-3A262B?style=flat-square&labelColor=140F11" alt="Лог 34 этапов" /></a>
  <a href="docs/setup.md"><img src="https://img.shields.io/badge/%D0%94%D0%BE%D0%BA-%D0%97%D0%B0%D0%BF%D1%83%D1%81%D0%BA-3A262B?style=flat-square&labelColor=140F11" alt="Запуск" /></a>
  <a href="docs/faq.md"><img src="https://img.shields.io/badge/Docs-FAQ-3A262B?style=flat-square&labelColor=140F11" alt="FAQ" /></a>
  <a href="https://github.com/sayomiyori/rtx3090-llm-benchmarks"><img src="https://img.shields.io/badge/%D0%A5%D0%B0%D0%B1-rtx3090--llm--benchmarks-DC2626?style=flat-square&logo=github&logoColor=F4EEEC&labelColor=140F11" alt="rtx3090-llm-benchmarks" /></a>
  <a href="llms.txt"><img src="https://img.shields.io/badge/Index-llms.txt-3A262B?style=flat-square&labelColor=140F11" alt="llms.txt" /></a>
  <a href="https://github.com/sayomiyori/3x3090-ai-lab"><img src="https://img.shields.io/badge/%D0%A1%D1%82%D0%B5%D0%BD%D0%B4-3x3090--ai--lab-3A262B?style=flat-square&logo=github&logoColor=F4EEEC&labelColor=140F11" alt="3x3090-ai-lab" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-short-code.svg"><img src="assets/dashboard/badge-short-code.svg" alt="691 tok/s: декод короткого кода на одной RTX 3090 (681 low / 632 off на seppia v0.8.5; 681 на QEngine 2.5 B; 916 на TP3 P2P)" width="32%" /></a>
  <a href="assets/dashboard/badge-long-code.svg"><img src="assets/dashboard/badge-long-code.svg" alt="758 tok/s: декод B-tree на QEngine 2.4 B TP2 BAR1 P2P (613 QE2.5 / 541 int8 / 467 qwen4_fast / 408 v0.8.5 на одной 3090)" width="32%" /></a>
  <a href="assets/dashboard/badge-batch-8.svg"><img src="assets/dashboard/badge-batch-8.svg" alt="4 729 tok/s агрегат на 48 потоках (QEngine 2.4 B --replicas 3; 1 330 @8 на seppia v0.8.5 int8 1x 3090; 1 819 @32 QEngine B)" width="32%" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-prefill.svg"><img src="assets/dashboard/badge-prefill.svg" alt="10 407 tok/s префилл на 104K (seppia v0.8.2 int8; 9 800 v0.8.5 int8; 9 622 v0.8.2 seal2; v0.8.5 SealKV 1 017, #605)" width="32%" /></a>
  <a href="assets/dashboard/badge-context.svg"><img src="assets/dashboard/badge-context.svg" alt="1M контекст подтверждён на seal2 KV (974K-1 021K, иголки 2/2, 22,8 ГиБ; v0.8.5 1M загружается в 23,4 ГиБ)" width="32%" /></a>
  <a href="assets/dashboard/badge-prefix-cache.svg"><img src="assets/dashboard/badge-prefix-cache.svg" alt="0,00 с TTFT при попадании в префикс-кэш (ускорение 255x)" width="32%" /></a>
</p>

<p>
  <a href="#одна-rtx-3090"><img src="https://img.shields.io/badge/01-%D0%9E%D0%B4%D0%BD%D0%B0%203090-DC2626?style=flat-square&labelColor=140F11" alt="Одна 3090" /></a>
  <a href="#кратко"><img src="https://img.shields.io/badge/02-%D0%9A%D1%80%D0%B0%D1%82%D0%BA%D0%BE-8F292F?style=flat-square&labelColor=140F11" alt="Кратко" /></a>
  <a href="#замеры"><img src="https://img.shields.io/badge/03-%D0%97%D0%B0%D0%BC%D0%B5%D1%80%D1%8B-8F292F?style=flat-square&labelColor=140F11" alt="Замеры" /></a>
  <a href="#как-выжать-ещё-больше-toks"><img src="https://img.shields.io/badge/04-%D0%95%D1%89%D1%91%20TPS-8F292F?style=flat-square&labelColor=140F11" alt="Как выжать ещё TPS" /></a>
  <a href="#заявленное-против-измеренного"><img src="https://img.shields.io/badge/05-%D0%97%D0%B0%D1%8F%D0%B2%D0%BB%D0%B5%D0%BD%D0%BE%20vs%20%D0%A4%D0%B0%D0%BA%D1%82-3A262B?style=flat-square&labelColor=140F11" alt="Заявленное vs факт" /></a>
  <a href="#топология-стенда"><img src="https://img.shields.io/badge/06-%D0%A1%D1%82%D0%B5%D0%BD%D0%B4%20%D0%B8%20P2P-3A262B?style=flat-square&labelColor=140F11" alt="Стенд и P2P" /></a>
  <a href="#движки-и-веса"><img src="https://img.shields.io/badge/07-%D0%94%D0%B2%D0%B8%D0%B6%D0%BA%D0%B8%20%D0%B8%20%D0%B2%D0%B5%D1%81%D0%B0-3A262B?style=flat-square&labelColor=140F11" alt="Движки и веса" /></a>
  <a href="#как-воспроизвести"><img src="https://img.shields.io/badge/08-%D0%97%D0%B0%D0%BF%D1%83%D1%81%D0%BA-8F292F?style=flat-square&labelColor=140F11" alt="Запуск" /></a>
  <a href="#оговорки"><img src="https://img.shields.io/badge/09-%D0%9E%D0%B3%D0%BE%D0%B2%D0%BE%D1%80%D0%BA%D0%B8-3A262B?style=flat-square&labelColor=140F11" alt="Оговорки" /></a>
  <a href="#документация"><img src="https://img.shields.io/badge/10-%D0%94%D0%BE%D0%BA%D1%83%D0%BC%D0%B5%D0%BD%D1%82%D1%8B-3A262B?style=flat-square&labelColor=140F11" alt="Документы" /></a>
</p>

</div>

---

Аппаратно верифицированные замеры (8–25 декабря 2026, 34 этапа) модели **Qwen4-35B-A3B** (35B MoE, ~3B активных параметров на токен, таблица n-gram / PLE на 20B параметров на NVMe и в ОЗУ) на сервере **3× NVIDIA RTX 3090 (72 ГиБ VRAM, `sm_86`, 32 ГиБ Resizable BAR, без NVLink)** + **AMD EPYC 7543** + **503 ГиБ RAM** на восьми реально запущенных движках (`seppia`, `QEngine`, `qwen4_fast`, `Strata`, `llamAmpere`, `llama.cpp`, `Maya`, `vLLM`) и восьми наборах весов/драфтеров — со всеми флагами запуска, сырыми логами и Python-харнессом без внешних зависимостей.

Каждая цифра ниже снята на этом стенде. Неподтверждённые или падающие режимы — **контекст 1M на `int8` KV** (падает в `qsa_indexer.cu:1409`; на `seal2` 1M стабилен с иголками 2/2), **регрессия префилла SealKV в `seppia v0.8.5`** (все 4 формата `seal2`/`seal3`/`seal4`/`seal42` замедляются в 9,1–9,4× на 104K, [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605)), **1M на `vLLM`** (ёмкость KV 487K), **бенчмарки шире HumanEval 164** (`SWE-bench`/`MMLU` не запускались) и чужие заявления о **1 039 tok/s**, не воспроизведённые даже на их собственном стенде — явно вынесены в ограничения. Стоковые частоты и обратимый разгон **GDDR6X `+1000 МГц` (`10 501 МГц`)** разделены строго.

---

> **22.12.2026 (Этап 33):** Включён постоянный **BAR1 32 GiB** на всех 3 картах (`geforce-bar1-resize`) и исправлена опечатка порта ACS (`0000:c0:01.1` на `0000:c0:03.1` в `scripts/nvidia-p2p-rebuild.sh`): **`26,30–26,40 GB/s`** uni, **`51,96–52,14 GB/s`** bi, **`1,03–1,06 мкс`** P2P (`6/6` pass, чистый `dmesg`). Боевой GPU 0 (`hardpro-seppia-brain.service`) переведён с `seppia v0.6.4` (`cu132`) на **`seppia v0.8.2` (`ddf065c`, CUDA 13.4, `l2_hints=ON`, `moe_mma=ON`, `mega_graph=ON`, `Tree-DFlash2 int8 + Suffix`)**: код **`514,8 / 469,8 ток/с`** (**+17,3 %** к `v0.6.4` `438,8`), `40K` think **`242,0 / 246,1 ток/с`** (`22,02 ГиБ`, лимит `320 W`). Подробности: [`docs/stages.md`](docs/stages.md#этап-33--rebar-3-32-gib-фикс-acs-0000c0031-и-обновление-seppia-до-v082-ddf065c-cuda-134-22-декабря-2026).
>
> **25.12.2026 (Этап 34):** Проверен **`seppia v0.8.5` (`cu134`)** на изолированной GPU 1: сильный рост декода и батча (`seal2` `short_off` **`631,8`**, `low` **`681,1`**, HE **`155/164` за `41,1 с`**, `int8` **`1 330,4 @8`** +176 % к `v0.8.2`), но **все 4 формата SealKV (`seal2`/`seal3`/`seal4`/`seal42`) замедлились в 9,1–9,4× на префилле 104K** (`102,6–103,8 с` против `10,9–11,4 с` на `v0.8.2`; `int8` не затронут: **`10,65 с`**). Открыт issue [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605); боевой GPU 0 оставлен на `v0.8.2`. Подробности: [`docs/stages.md`](docs/stages.md).

## Одна RTX 3090

Второй карты нет — почти всё из репозитория работает на одной 24-гигабайтной карте. Подробная страница по одной карте: [**docs/single-rtx-3090-benchmarks.md**](docs/single-rtx-3090-benchmarks.md).

| Показатель | Результат (сток, если не указано OC) | Условия |
| :--- | ---: | :--- |
| Декод, короткий код (262K `int8` / 512K `seal2`) | **691,2** / **680,0** · **681,1** (`v0.8.5` `low`) | `seppia` `d1d7b4f` (`716,2` OC); `v0.8.5` `seal2` `631,8` `off` / `int8` `621,7`; `QEngine 2.5.0 B` `680,7` |
| Правки кода (`--drafter hybrid --suffix-corpus`) | **807,2 tok/s** (против `790,8`) | `seppia` `seal2` 512K + `DFlash2` + корпус `37M` (`500,4` B-tree, `639,9` короткий) |
| Декод, длинный код (B-tree 9–11,4K ток., компилируется) | **758,1** (`QEngine 2.4 B TP2`, `False`) · **541,2** (`int8`) / **500,4** (`hybrid` 512K) | `seppia` сток `UD-IQ4_XS` (`507,6` `Unbound`; `481,7` `seal2`; `470,7` `QEngine A-KF`) |
| Батч на **одной** карте (`@8` / `@32`, 262K) | **1 330,4** `@8` (`v0.8.5`) · **1 819,0** `@32` `B` | `seppia v0.8.5 int8` (`1 105,4 @4`, `1 330,4 @8`); `QEngine 2.5.0 B` `1 198,2 @8`; `2.4.0 B` `1 819,0 @32` |
| Публичный **HumanEval** (164 задачи, `python -I` `pass@1`) | **155 / 164 (94,5 %)** | сток `seppia v0.8.5 seal2` (**`41,1 с`**, `800,4` wall), `qwen4_fast` (`50,3 с`), `SC117` (`775,6`) |
| Декод, связный текст (эссе 800 слов, `T=0`) | **297,2 tok/s** (`244,0` @`temp=0.6`) | `seppia` `main` `cu135` (`QEngine` 1 карта: `294,4` / `293,5`) |
| Префилл на 104K | **10 407 tok/s** (`v0.8.2 int8`) · **9 800** (`v0.8.5 int8`) | `v0.8.2 seal2` **`9 622`** (`10,88 с`); `v0.8.5 seal2/3/4/42` падает до `1 017` (`#605`) |
| Декод реального текста на глубине 132K / 484K | **246 / 231 tok/s** | `seal2` 512K (`209 / 179 tok/s` на синтетическом needle-мусоре, 2/2) |
| Максимальный подтверждённый контекст | **1M** на `seal2` · **512K** на `int8` | `seal2`: **974 063** ток. сток (`136 tok/s`, `22,8 ГиБ`) и **1 021 463** ток. Unbound (`166 tok/s`, `20,2 ГиБ`), 2/2 |
| VRAM на 512K (`seal2` / `int8`) | **19,6–21,2** / **20,6 ГиБ** из 24 | `20 073–21 742 МиБ` (`seal2`); таблица n-gram 20B в ОЗУ (`0 ГиБ` VRAM) |

---

## Кратко

Одиночный стрим на одной RTX 3090 (сток) выходит на **691,2 tok/s** (`int8` 262K) и **680,0 tok/s** (`seal2` 512K, **153/164 = 93,3 % HumanEval**) на актуальном `seppia main` (`d1d7b4f`, CUDA 13.5), а `--drafter hybrid --suffix-corpus` поднимает `code_edit_probe` до **807,2 tok/s** (+2,1 %) и B-tree до **500,4 tok/s** (+3,9 %). На двух и трёх картах без NVLink связка `DFlash2` + **BAR1 P2P** (`26,37 GB/s`) в `QEngine 2.2.0` (`ad5e020`) даёт **686,0 / 734,6 tok/s** соло на `A-KF` (**93,3 % HumanEval**), **689,5 tok/s** B-tree на `TP2` с чекпойнтом `B` (`INT4-DenseINT4`), **2 704,3 tok/s** `@16` (`TP3` `B`) и **4 037,5 tok/s на 48 потоках** (`--replicas 3` `B`, или **4 441,0 tok/s** при обратимом разгоне GDDR6X `+1000 МГц`; **737,5 tok/s** соло на `TP3` `B` + OC). Разбор мультикарты и P2P: [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md); тюнинг 512K/1M: [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md).

| Сценарий | Лучший результат (сток, если не указано OC) | Движок, веса и раскладка |
| :--- | ---: | :--- |
| **1× 3090**, короткий код (262K `int8` / 512K `seal2`) | **691,2** / **680,0 tok/s** (`716,2` OC) | `seppia` `main` `d1d7b4f` (`cu135`), сток `UD-IQ4_XS` + `DFlash2` |
| **1× 3090**, правка кода (`--drafter hybrid`) | **807,2 tok/s** (против `790,8`) | `seppia` `seal2` 512K + `DFlash2` + корпус `37M` (`500,4` B-tree, `639,9` кор.) |
| **1× 3090**, длинный код (B-tree 9–11,4K ток.) | **541,2** (`int8`) / **500,4 tok/s** (`hybrid` 512K) | `seppia` сток `UD-IQ4_XS` (`507,6` `Unbound`; `481,7` `seal2`; `470,7` `QEngine A-KF`) |
| **1× 3090**, 8 / 32 потока параллельно (262K) | **1 330,4** `@8` (`v0.8.5`) · **1 819,0** `@32` `B` | `seppia v0.8.5 int8` (`1 105,4 @4`, `1 330,4 @8`); `QEngine 2.5.0 B` `1 198,2 @8`; `2.4.0 B` `1 819,0 @32` |
| **2× 3090**, тензор-параллель (`TP2` + BAR1 P2P) | **833,2** `B` (`830,8` `A-KF`) · **2 496,4** `@16` · **2 829,8** `@32` | `QEngine` 2.4.0 + `DFlash2`, 262K (`B`: `758,1` B-tree, `1 840,1` `@8`; `A-KF`: `2 775,4` `@32`) |
| **3× 3090**, гибрид `2+1` (`--replicas mixed`) | **845,1** соло · **2 014,1** `@8` · **2 781,4** `@16` · **3 183,1** `@48` | `QEngine` 2.4.0 `B` (TP2 + 1 карта за одним портом; лучший агрегат на 8–16 потоках) |
| **3× 3090**, тензор-параллель (`TP3` + BAR1 P2P) | **915,9** `B` (пик `953,2`) · **2 738,4** `@16` `A-KF` · **2 818,0** `@32` `B` | `QEngine` 2.4.0 + `DFlash2`, пул 3,1M (`A-KF`: `769,6` соло, `698,0/715,0` `club` код) |
| **3× 3090**, 3 реплики (`--replicas 3`, 262K/карта) | **4 729,0** `@48` · **3 859,1** `@32` · **4 040,6** `@64` | `QEngine` 2.4.0 `B` (`677,2` соло, `3 585,0` `@24`), сток `0 МГц`, `0` ошибок |
| **HumanEval** (164 задачи, `python -I` `pass@1`) | **155/164 (94,5 %)** `v0.8.5` / `SC117` / `qwen4_fast` | сток `seppia v0.8.5 seal2` (**`41,1 с`**, `800,4` wall), `qwen4_fast` (`50,3 с`), `SC117` (`775,6`) |
| Одиночный стрим, связный текст (`T=0`) | **297,2** (1× 3090) · **431,0 tok/s** (3× 3090) | `seppia` `main` `cu135` · `QEngine` TP3 BAR1 P2P |
| Префилл на 104K / декод на 132K и 484K | **10 407** (`v0.8.2`) · **9 800** (`v0.8.5 int8`) · **246 / 231** | `v0.8.2 seal2` **`9 622`**; `v0.8.5 seal2/3/4/42` падает до `1 017` (`#605`) |
| Максимальный подтверждённый контекст | **1M** (`974K–1 021K`, иголки 2/2) | `seppia` + `seal2` (**136 tok/s** сток в `22,8 ГиБ`; **166** Unbound в `20,2 ГиБ`); `int8` на 1M падает |
| Префикс-кэш (повтор 5 098 ток.) | **TTFT 0,00 с** (255×) | `seppia` (`0,61 с → 0,00 с`); `Strata` `1,22 с → 0,06 с` |
| Отказы / uncensored (`seal2` 512K, `0/10`) | **652,8** `SC117` (`617,0` `v1.1`) | `seppia main`: `SC117 UD-IQ4_XS` (`770,7` правка, **155/164 = 94,5 %** HE, −4,0 % к стоку); на `:8003` сток тоже `0/10` при `thinking=off` |

---

## Замеры

### 1. Одиночный стрим (и батч) на одной RTX 3090

<sub>Подробная страница по одной карте (VRAM, окружение, команды): [**docs/single-rtx-3090-benchmarks.md**](docs/single-rtx-3090-benchmarks.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-engines-single-gpu.svg"><img src="assets/dashboard/chart-engines-single-gpu.svg" alt="Скорость декода по движкам на одной RTX 3090: seppia cu135 691,2/541,2 (int8 262K), 680,0/481,7 (seal2 512K), seppia hybrid 639,9/500,4 (807,2 edit), QEngine B 522,7 (1 134,5 @8), QEngine A-KF 508,6/470,7, Strata 397,9/403,1, llama.cpp 213/208, Maya 155/128" width="100%" /></a>
</p>

Один и тот же промпт короткого кода (~600 ток. LRU-кэш) и длинного кода (Python B-tree + 6 `unittest`-классов на 9–11,4K токенов с проверкой `ast.parse`), жадный декод `T=0`, thinking off (`enable_thinking=false`), стоковые частоты:

| Движок | Веса и профиль KV | Короткий код (~600 ток.) | Длинный код (B-tree 9–11K) | Батч `@8` (1 карта) | TTFT |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **seppia** `main` (`d1d7b4f`, cu135) | Сток `UD-IQ4_XS` + `DFlash2` · `int8` 262K | **691,2** | **541,2**¹ | — | **60–80 мс** |
| **seppia** `main` (`d1d7b4f`, cu135) | Сток `UD-IQ4_XS` + `DFlash2` · `seal2` 512K | **680,0** | **481,7** | — | **60–80 мс** |
| **seppia** `main` (`--drafter hybrid`) | Сток `UD-IQ4_XS` + `DFlash2+Suffix` · `seal2` 512K | 639,9 (**807,2** правка) | **500,4** | — | 60–80 мс |
| **seppia** `main` (`d1d7b4f`, cu135) | `SC117 UD-IQ4_XS` (uncensored) + `DFlash2` · `seal2` 512K | **652,8** (**770,7** правка) | 518,6 (`compiles=False`⁴) | — | 60–80 мс |
| **seppia** `main` (`d1d7b4f`, cu135) | `Unbound v1.1 IQ4_XS` + `DFlash2` · `seal2` 512K | 617,0 (`712,2` правка) | 498,9 (`compiles=False`⁴) | — | 60–80 мс |
| **seppia** v0.6.3 / v0.6.4 | `Unbound v1.1 IQ4_XS` + `DFlash2` · `int8` 262K | 565,0 | 507,6 | — | 50–66 мс |
| **QEngine** `2.4.0` (`B`, `b6e103c`) | `INT4-DenseINT4` (`B`) + адапт. `DFlash2` · `fp8` 262K | **674,3** | — | **1 186,5** (`1 819,0 @32`) | 60–100 мс |
| **QEngine** `2.4.0` (`A-KF`, `b6e103c`) | `KF4-DenseINT8` (`A-KF`) + адапт. `DFlash2` · `fp8` 262K | **571,1** | — | **1 029,5** (`1 685,1 @32`) | 80 мс |
| **seppia** `main` (`9f594ce`, v0.7.0) | Сток `UD-IQ4_XS` + `DFlash2+Suffix` · `int8` 262K | 534,6 | — | **957,6** (`865,5 @4`) | 30–60 мс |
| **QEngine** `2.2.0` (`B`, `ad5e020`) | `INT4-DenseINT4` (`B`) + `DFlash2` · `fp8` 262K | **522,7** | 576,7³ (ошибка) | **1 134,5** | 50–80 мс |
| **QEngine** `2.2.0` (`A-KF`, `ad5e020`) | `KF4-DenseINT8` (`A-KF`) + `DFlash2` · `fp8` 262K | **508,6** | **470,7** | **1 004,1** | 80 мс |
| **Strata** (форк `alesha-pro`) | `Unbound v1.1 IQ3_XXS` + `DFlash2` · `int8` 262K | 397,9 (404,5²) | 403,1 | 431,8 (`--batch 4`) | 60 мс |
| **llamAmpere** `v0.9.0.5` (`cuda12`) | Сток `UD-IQ4_XS` + `DFlash2` · `SJ-KVaRN` 262K | **369,0** | **351,5** (`True`) | — (`-np 1`) | ~370 мс |
| **llama.cpp** `b13004` (`MTP n=4`) | `Unbound v1.1 IQ3_XXS` · `q8_0` 262K | 213,0 (222,0²) | 208,0 | — | ~270 мс |
| **llama.cpp** `b13413` (`DFlash2`) | Сток `UD-IQ4_XS` + `BF16 DFlash2` · `q8_0` 131K | 203,0 | 172,2 (`True`) | — | ~200 мс |
| **Maya** `v1.2.8` (`auto` draft) | Сток `UD-IQ4_XS` · `q8_0` 262K | 155,0 | 128,0 | — | — |
| **llama.cpp** (`alesha` uncensored) | `IQ3_XXS` (старая MTP-голова) | — | 139,9 | — | — |
| **llama.cpp** сток (без спекуляции) | Сток `UD-IQ4_XS` · `f16` 32K | 110–125 | — | — | 185–315 мс |

<sub>¹ `541,2 tok/s` снято на стоке `UD-IQ4_XS` + `int8` 262K (`v0.6.3`); `d1d7b4f` на том же профиле показал `531,2 tok/s`. ² `404,5` (`Strata`) и `222,0` (`llama.cpp`) — короткая проверка `code` (14–17 токенов) из контрольной панели 7/7. ³ На 1 карте `QEngine B` B-tree (`8 776` ток.) вернул `compiles=False`; на `TP2` (`689,5`) и `TP3` (`586,6`) `B` компилируется (`True`). ⁴ `SC117` (`10 209` ток.) и `Unbound v1.1` (`16 384` потолок) вернули `compiles=False` на B-tree, при этом на 164-задачном HumanEval дали **155/164 (`94,5 %`, `775,6` дек.)** и `153/164` (`93,3 %`, `707,8` дек.).</sub>

---

### 2. Масштабирование на 2–3 GPU (1 → 48 потоков), BAR1 P2P и глубина 1M

<sub>Полное сравнение раскладок и телеметрия BAR1 P2P: [**docs/multi-card-3x3090.md**](docs/multi-card-3x3090.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-scaling-multi-gpu.svg"><img src="assets/dashboard/chart-scaling-multi-gpu.svg" alt="График агрегатной пропускной способности от 1 до 48 потоков: QEngine B --replicas 3 даёт 4 037,5 tok/s на 48 потоках в стоке (4 441,0 с разгоном GDDR6X) и 3 703,4 на 32; QEngine B TP3 P2P даёт 2 704,3 @16; A-KF TP3 даёт 734,6 соло" width="100%" /></a>
</p>

#### Layer split против Tensor Parallel и Replicas (окно 262 144 везде, кроме `vLLM PP2` 8K)

| Конфигурация | Карт | P2P | Чекпойнт / Драфтер | 1 поток | 4 потока | 8 потоков | 16 потоков | 24 / 32 / 48 потоков |
| :--- | :---: | :---: | :--- | ---: | ---: | ---: | ---: | ---: |
| `Strata` `--batch 4` (упор в HBM 1 карты) | 1 | — | `IQ3_XXS` / `MTP` | 346,3 | 416,5 | 431,8 | — | — |
| `QEngine` 2.2.0 (`--devices 0`, `A-KF`) | 1 | — | `KF4-INT8` / `DFlash2` | 508,6 | 764,2 | 1 004,1 | — | — |
| **`QEngine` 2.2.0 (`--devices 0`, `B`)** | **1** | — | **`INT4-INT4` / `DFlash2`** | **522,7** | **816,8** | **1 134,5** | — | — |
| `Strata` `--layer-split auto --batch 8` | 3 | `CNS` | `IQ3_XXS` / `MTP` | 173,5 | 560,6 | 829,5 | — | — |
| `vLLM` 0.34.0 `PP2` W4A16 (окно 8K, 24 слота) | 2 | `CNS` | `W4A16` / `MTP` | 170,2 | 539,7 | 854,9 | 1 423,7 | **1 697,4** (@24) |
| `QEngine` 2.1.0 `TP3` (до фикса Issue #1) | 3 | `CNS` | `KF4-INT8` / `MTP` | 458,7 | 935,1 | 1 313,5 | 1 611,0 | — |
| `QEngine` 2.2.0 `TP2` (`0,1`, host `D3`, `A-KF`) | 2 | `CNS` | `KF4-INT8` / `DFlash2` | 557,6 | 846,1 | 1 206,8 | 1 514,6 | — |
| **`QEngine` 2.2.0 `TP2` (`0,1`, BAR1 P2P, `A-KF`)** | **2** | **`OK`** | **`KF4-INT8` / `DFlash2`** | **686,0** | **1 022,2** | **1 629,0** | **2 308,1** | — |
| **`QEngine` 2.2.0 `TP2` (`0,1`, BAR1 P2P, `B`)** | **2** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **666,5** | **1 024,2** | **1 496,4** | **2 084,0** | — |
| `QEngine` 2.2.0 `TP3` (`0,1,2`, через хост, `A-KF`) | 3 | `CNS` | `KF4-INT8` / `DFlash2` | 588,8 | 847,9 | 1 301,4 | 1 626,3 | — |
| **`QEngine` 2.2.0 `TP3` (`0,1,2`, BAR1 P2P, `A-KF`)** | **3** | **`OK`** | **`KF4-INT8` / `DFlash2`** | **734,6** | **1 063,8** | **1 889,7** | **2 610,3** | — |
| **`QEngine` 2.2.0 `TP3` (`0,1,2`, BAR1 P2P, `B`)** | **3** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **714,4** | **1 144,7** | **1 933,5** | **2 704,3** | — |
| `QEngine` 2.2.0 `--replicas 3` (`A-KF`, 48 слотов) | 3 | — | `KF4-INT8` / `DFlash2` | 439,4¹ | 1 053,2 | 1 666,9 | 2 320,8 | 3 026,8 / 3 425,6 / — |
| **`QEngine` 2.2.0 `--replicas 3` (`B`, 48 слотов)** | **3** | — | **`INT4-INT4` / `DFlash2`** | 425,0¹ | **1 190,8** | **1 793,6** | **2 536,3** | **3 362,7** / **3 703,4** / **4 037,5** |

<sub>¹ Волна батч-пробы на 400 токенов в 1 поток; проба короткого кода (600 токенов) на одной реплике даёт `508,6` (`A-KF`) / `522,7` (`B`). Все цифры — на стоковых частотах (`0 МГц`); обратимый разгон GDDR6X `+1000 МГц` даёт `737,5` на `TP3 B` и **`4 441,0 tok/s` @48** на `--replicas 3 B`.</sub>

Само по себе резервирование окна контекста стоит только VRAM, а не скорости (`Strata`, 3 карты, `--batch 4`): `32K` (`559,5 tok/s`), `131K` (`558,2 tok/s`) и **`262K`** (**`557,6 tok/s`**, `10,2 / 10,6 / 13,0 ГиБ` VRAM, TTFT `0,03–0,25 с`) укладываются в 0,3 %.

#### Глубина длинного контекста на одной RTX 3090 (`32K → 1M`, `seal2` KV)

<p align="center">
  <a href="assets/dashboard/chart-long-context.svg"><img src="assets/dashboard/chart-long-context.svg" alt="Двухпанельная диаграмма префилла и декода на глубине от 32K до 974K (окно 1M) на одной RTX 3090: 7 315 / 203 на 32K, 6 767 / 246 на реальном тексте 132K, 5 478 / 231 на реальном тексте 484K, 3 828 / 136 на 974K (иголки 2/2)" width="100%" /></a>
</p>

| Глубина и движок (`1× RTX 3090`, сток `UD-IQ4_XS`, если не указано) | Префилл | Декод | Иголки | Пик VRAM |
| :--- | ---: | ---: | :---: | ---: |
| 32K (`seppia` `v0.6.4`, `seal2` / 512K) | 7 315 tok/s | 203 tok/s | — | 21,2 ГиБ (`21 742 МиБ`) |
| 100K, синтетическая иголка (`int8` / 262K · `seal2` / 512K) | **7 688** / 7 069 tok/s | 185 / 209 tok/s | 2/2 | 20,6 / 21,2 ГиБ |
| **132K, реальный тех. текст** (`seal2` / 512K) | 6 767 tok/s | **246 tok/s** | — | 21,2 ГиБ |
| **484K, реальный тех. текст** (`seal2` / 512K) | 5 478 tok/s | **231 tok/s** | — | 21,2 ГиБ |
| 487K, синтетическая иголка (`seal2` / 512K) | 5 270 tok/s | 179 tok/s | 2/2 | 21,2 ГиБ |
| **974K, окно 1M (`seal2` / 1 048 576)** | **3 828 tok/s** | **136 tok/s** | **2/2** | **22,8 ГиБ** (`23 366 МиБ`) |
| **1 021K, окно 1M (`Unbound IQ4_XS`, `seal2`)** | **3 834 tok/s** | **166 tok/s** | **2/2** | **20,2 ГиБ** |
| 487K (`Strata`, `Unbound IQ3_XXS`, `int8` / 512K) | 3 265 tok/s | 133 tok/s | 2/2 | 21,8 ГиБ (`22 273 МиБ`) |

На реальном техническом тексте декод от 132K до 484K теряет всего **6 %** (**246 → 231 tok/s**). Синтетический needle-промпт читается ниже (**209 → 179 tok/s**), потому что случайный набор из 60 слов не даёт блоковому драфтеру предсказуемых продолжений (`1,11` принятых токенов за раунд против `1,82` на реальном тексте). `llama.cpp` окно 512K на 24 ГиБ не поднимает, а для 1M на `seppia` обязателен `--quant kv=seal2` (`int8` KV падает в `qsa_indexer.cu:1409`).

---

### 3. vLLM W4A16 на двух картах: базовый ориентир

<sub>Лончеры: [`docs/setup.md`](docs/setup.md#vllm-w4a16-tp2-and-pp2) · заметки: [`docs/engines.md`](docs/engines.md#vllm) · сырой вывод: [`benchmarks/raw/logs/vllm_bench.out`](benchmarks/raw/logs/vllm_bench.out)</sub>

Чекпойнт `W4A16-FP8PLE` на 42,58 ГиБ оставляет 23,08 ГиБ весов на устройстве с 23,56 ГиБ, поэтому `TP1` падает на старте с `CUDA out of memory`. На двух картах (снято до включения BAR1 P2P, `NCCL_P2P_DISABLE=1`):

| Раскладка | ctx / слоты | 1 поток | 4 потока | 8 потоков | 16 потоков | 24 потока |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| TP2 (Marlin W4A16, BF16 KV) | 262 144 / 8 | **226,5** | 337,8 | 745,2 | — | — |
| PP2 | 32 768 / 8 | 182,2 | — | 853,4 | — | — |
| PP2 | 8 192 / 24 | 170,2 | 539,7 | 854,9 | 1 423,7 | **1 697,4** |

B-tree в одиночном стриме на `TP2`: `prompt=184 out=9401`, TTFT `0,14 с`, **227,2 tok/s**, компилируется (10 классов). Агрегат `PP2` выходит на плато ~`1 700 tok/s` (`1 687,9` на 48 слотах) ценой окна **8K**, а 1M не помещается (`487 709` токенов ёмкости KV при 262K). На тех же двух картах при полном окне **262K** `QEngine 2.2.0 TP2 + DFlash2 + BAR1 P2P` даёт **686,0 tok/s** соло и **2 308,1 tok/s** на 16 потоках.

---

### 4. Сторонние стенды (`club-3090` и `c1json`), префикс-кэш и A/B сэмплинга

<p align="center">
  <a href="assets/dashboard/chart-prefix-cache.svg"><img src="assets/dashboard/chart-prefix-cache.svg" alt="Диаграмма TTFT при попадании в префикс-кэш на повторе промпта 5 098 токенов: seppia 0,61 с холодный против 0,00 с кэш (255x), Strata 1,22 с против 0,06 с (20x)" width="100%" /></a>
</p>

<details>
<summary>Раскрыть: сверка на каноническом стенде <code>club-3090</code> (Issue #1), разбор <code>c1json</code> (почему 1 039 не воспроизводится), префикс-кэш и сэмплинг</summary>

#### Канонический стенд `club-3090` (`bench/club_probe.py`, 3 прогрева + 5 замеров)

| Движок и раскладка | Карт | P2P | Проза (`temp=0.6` wall / dec) | Код (`temp=0.6` wall / dec) | Проза (`T=0` wall / dec) | Код (`T=0` wall / dec) |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: |
| `seppia` `main` `cu135` (`seal2` 512K) | 1 | — | 244,0 / 244,2 | 413,0 / 413,3 | 297,2 / 297,4 | 515,7 / 515,8 |
| `QEngine` 2.2.0 + `DFlash2` (262K) | 1 | — | 293,5 / 296,1 | 436,5 / 443,2 | 294,4 / 296,7 | 452,7 / 459,7 |
| `QEngine` 2.2.0 `TP2` + `DFlash2` | 2 | `CNS` | 332,0 / 335,6 | 472,7 / 483,0 | 337,7 / 341,4 | 488,2 / 497,9 |
| **`QEngine` 2.2.0 `TP2` + `DFlash2`** | **2** | **`OK`** | **398,7 / 402,8** | **601,6 / 613,8** | **402,0 / 406,1** | **598,8 / 610,3** |
| `QEngine` 2.2.0 `TP3` + `DFlash2` | 3 | `CNS` | 362,5 / 366,2 | 522,1 / 531,6 | 363,7 / 367,3 | 505,4 / 514,1 |
| **`QEngine` 2.2.0 `TP3` + `DFlash2`** | **3** | **`OK`** | **422,2 / 426,1** | **625,7 / 636,9** | **431,0 / 435,0** | **626,0 / 636,7** |

#### Структурный вывод на собственном стенде `alesha-pro/Strata` (`c1json`, 1× 3090, `decode_ms` движка)

| Вид промпта | Декод 1K | Префилл 1K | Декод 8K | Префилл 8K |
| :--- | ---: | ---: | ---: | ---: |
| `count` (1..600) | **553,9** | 3 499 | 534,3 | 4 187 |
| `table` (копирование чисел) | 453,5 | 3 661 | **464,7** | 3 980 |
| `array` (200 записей) | 402,3 | 3 404 | 409,9 | 4 366 |
| `extract` (документ → схема) | 403,2 | 3 341 | 341,3 | 3 842 |
| `csv` (вычисляемые столбцы) | 400,5 | 3 522 | 360,6 | 4 087 |
| `toolcall` (JSON-схема) | 213,3 | 2 854 | 217,0 | 3 646 |
| `free` (свободный текст) | 205,3 | 3 189 | 196,6 | 4 123 |

Заявленные **1 039 tok/s не воспроизводятся** на этом стенде — ни на их промптах, ни на их счётчике. Картина чётко делится на copy-heavy вывод (**400–554 tok/s**, драфтер попадает) и свободный текст (**197–217 tok/s**, драфтер промахивается).

#### Префикс-кэш (5 098 токенов дважды) и Greedy против сэмплинга (B-tree)

| Движок | TTFT 1-й | TTFT 2-й | `cached_tokens` | Greedy `T=0` B-tree | Sampled `T=1.0 p=.95 k=20` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `seppia` | 0,61 с | **0,00 с** | 5 098 | **482,7 tok/s** | 474,1 tok/s |
| `Strata` | 1,22 с | **0,06 с** | 5 093 | **400,4 tok/s** | 369,9 tok/s |

</details>

---

### 5. Агентный цикл: сервер реально дорешивает многошаговые задачи?

<sub>Методика и определения метрик: [`bench/agent_loop.md`](bench/agent_loop.md) · задачи: [`bench/agent_tasks/`](bench/agent_tasks/README.md) · сырой JSONL: [`bench/results/`](bench/results/README.md)</sub>

Девять задач (три на генерацию кода, три на отладку, три на несколько файлов), четыре инструмента, лимит 14 шагов и изолированный грейдер вне рабочей папки. Каждая конфигурация прошла набор последовательно и в 4 потока:

| Конфигурация | Решено (посл. / 4) | Средний e2e (посл. / 4) | Время на 9 задач (посл. / 4) | Агрегат (посл. / 4) |
| :--- | :--- | :--- | :--- | :--- |
| **seppia, 1× 3090** | 9/9 · 9/9 | **2,1 с** · 6,6 с | **19,1 с** · **17,4 с** | 276 · 284 tok/s |
| vLLM PP2, 2× 3090 | 9/9 · 9/9 | 4,4 с · 9,5 с | 39,5 с · 28,5 с | 139 · 262 tok/s |
| Strata, 3× 3090, batch 32 | 8/9 · 9/9 | 6,0 с · 22,1 с | 54,0 с · 58,0 с | 249 · 131 tok/s |

На коротких интерактивных шагах (медиана ~550 сгенерированных токенов) решает **скорость декода на один запрос**: `seppia` на одной карте держала `427 tok/s` на ход против `184` (`vLLM`) и `312` (`Strata`), закрыв все 9 задач за **19,1 с**. Прогон выполнен до включения `QEngine 2.2.0 TP3 + BAR1 P2P`, который теперь совмещает `~237 tok/s` на поток при 8 агентах (`1 889,7 tok/s` агрегат) с `734,6 tok/s` в одиночном режиме.

---

<a id="как-выжать-ещё-больше-toks"></a>

## Как выжать ещё больше tok/s

Все семь практических рычагов для `sm_86` теперь измерены вживую (отдельный 43-гигабайтный Docker-чекпойнт `HyperQwen` NVFP4 сознательно пропущен, так как 3-карточный `QEngine B --replicas 3` уже превосходит его при полном контексте 262K):

| Рычаг | Статус | Измеренный результат | Цена компромисса |
| :--- | :---: | :--- | :--- |
| **1. Сток `UD-IQ4_XS` + `seppia main` (`cu135`, слитые ядра `#141/#143/#145/#146`)** | **Внедрено** | `565 → 644,6 →` **`680,0`** (`seal2` 512K) / **`691,2 tok/s`** (`int8` 262K), `-1,6 ГиБ` VRAM | 1/10 отказов против 0/10 у `Unbound` |
| **2. `QEngine 2.2.0` + `RadixArk/Qwen4-35B-A3B-Dflash2` (`FLASH_DFLASH_MODEL`)** | **Внедрено** | **+28–35 %** соло (`414,2 → 557,6` TP2, `458,7 → 588,8` TP3); **`1 004,1` @8** на 1 карте | +0,23–0,27 ГБ VRAM на карту |
| **3. Постоянный bare-metal PCIe BAR1 P2P (`nvidia-open-p2p` DKMS + `gpu-unlock` + ACS off)** | **Внедрено** | Ещё **+23–25 %** соло (**`686,0` TP2, `734,6` TP3**) и **+52–61 %** батч TP @16 (**`2 610,3`**) | Требует ReBAR; скрипт [`scripts/nvidia-p2p-rebuild.sh`](scripts/nvidia-p2p-rebuild.sh) для апдейта драйвера |
| **4. `QEngine --replicas 3` (общая 20,8 ГБ pinned-таблица n-gram в ОЗУ)** | **Внедрено** | **`3 425,6` @32** (`A-KF`) → **`3 703,4` @32 / `4 037,5 tok/s` @48** (`B` сток) при 262K | Контекст одного запроса до 262K против 3,1M у TP3 |
| **5. Чекпойнт `QEngine B` (`bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine`)** | **Проверено** | **`522,7` / `1 134,5` @8** (1×), **`689,5`** B-tree (TP2), **`714,4` / `2 704,3` @16** (TP3), **`4 037,5` @48** (`rep3`) | HumanEval **`151/164` (92,1 %)** против `153/164` (-1,2 п.п.), на 1 карте B-tree `compiles=False` |
| **6. Обратимый разгон GDDR6X `+1000 МГц` (`NVML +2000` → `10 501 МГц`)** | **Проверено (OC)** | `seppia`: `691,2 →` **`716,2`** (`720,1` пик) / `680,0 →` **`702,1`** (**+3,3 %**); `QEngine B`: **`737,5`** (TP3) и **`4 441,0` @48** (+10,0 %) | Упирается в `350 Вт` на `TP3 @16` (`2 637,9`), температура памяти и ECC в `nvidia-smi` скрыты (`N/A`); **на 24/7 оставлен `0 МГц`** |
| **7. `seppia --drafter hybrid --suffix-corpus` (корпус `37M`, 512K)** | **Проверено** | `code_edit_probe`: `790,8 →` **`807,2 tok/s`** (+2,1 %); B-tree `481,7 →` **`500,4 tok/s`** (+3,9 %) | Короткий не-корпусной код падает на `-5,9 %` (`680,0 → 639,9`) |
| **8. `syv-ai/HyperQwen` NVFP4 + INT8 GDN-состояние** | **Пропущено** | Перекрыто на 262K тройкой реплик `QEngine B --replicas 3` (**`4 037,5–4 441,0 tok/s` @48**) | Нужен отдельный 43 ГБ Docker-чекпойнт и ~11 мин компиляции ядер ради слотов `≤8K` |

#### Публичный HumanEval (`164` задачи, `python -I` `pass@1`) и разгон GDDR6X `+1000 МГц`

| Конфигурация | Частоты | HumanEval `pass@1` | Средний декод (HE) | Короткий код (`T=0`) | Батч-агрегат | Лог |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `seppia` `main` `UD-IQ4_XS` + `DFlash2` (`seal2` 512K) | Сток (`0 МГц`) | **153 / 164 (93,3 %)** | 791,3 tok/s | 680,0 (`691,2` `int8`) | — | [`humaneval_seppia_seal2.txt`](benchmarks/raw/logs/humaneval_seppia_seal2.txt) |
| `seppia` `main` `SC117 UD-IQ4_XS` (`seal2` 512K) | Сток (`0 МГц`) | **155 / 164 (94,5 %)** | 775,6 tok/s | 652,8 (`770,7` правка) | — | [`humaneval_sc117_ud.txt`](benchmarks/raw/logs/humaneval_sc117_ud.txt) |
| `seppia` `main` `Unbound v1.1 IQ4_XS` (`seal2` 512K) | Сток (`0 МГц`) | **153 / 164 (93,3 %)** | 707,8 tok/s | 617,0 (`712,2` правка) | — | [`humaneval_unbound_v11.txt`](benchmarks/raw/logs/humaneval_unbound_v11.txt) |
| `QEngine` 2.2.0 `A-KF` `TP3` + BAR1 P2P | Сток (`0 МГц`) | **153 / 164 (93,3 %)** | 813,0 tok/s | **734,6** | **2 610,3** (`@16`) | [`humaneval_qe_akf_tp3.txt`](benchmarks/raw/logs/humaneval_qe_akf_tp3.txt) |
| `QEngine` 2.2.0 `B` (`INT4`) `TP3` + BAR1 P2P | Сток (`0 МГц`) | **151 / 164 (92,1 %)** | **848,2 tok/s** | 714,4 (`689,5` B-tree TP2) | **2 704,3** (`@16`) · **4 037,5** (`@48`) | [`humaneval_qe_b_tp3.txt`](benchmarks/raw/logs/humaneval_qe_b_tp3.txt) |
| `seppia` `int8` 262K / `seal2` 512K | **GDDR6X +1000 МГц** | — | — | **716,2** / **702,1 tok/s** | — | [`gddr6x_oc_seppia_results.txt`](benchmarks/raw/logs/gddr6x_oc_seppia_results.txt) |
| `QEngine` `B` (`1×` / `TP3` / `--replicas 3`) | **GDDR6X +1000 МГц** | — | — | **543,5** / **737,5 tok/s** | **1 165,6** (`1×@8`) · **4 441,0** (`rep3@48`) | [`gddr6x_oc_qe_b_rep3_results.txt`](benchmarks/raw/logs/gddr6x_oc_qe_b_rep3_results.txt) |

---

## Заявленное против измеренного

Внешние репозитории сверены через GitHub API **9–12 декабря 2026 года** (`quant-mind/Qwen4-35B-A3B-SM86-Fast` возвращает **404** и исключён). Полный разбор: [`docs/repos.md`](docs/repos.md).

| Репозиторий / движок | Заявляют (1× 3090, если не указано) | На моём стенде | Вывод |
| :--- | ---: | ---: | :--- |
| [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | код `430,5`, префилл `7 976` | **691,2 / 680,0** кор., **541,2** B-tree, префилл `7 688` | Декод выше, префилл паритет |
| [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | **607,7** код / **396,3** проза (2× 3090, `temp=0.6`) | `A-KF` TP2: **601,6 wall (`613,8` dec) / 398,7 проза**; `B` TP2: **639,9 (`654,0` dec) / 433,2**; `B` TP3 **687,7 (`703,6` dec)**; **734,6** соло (`A-KF`) | **Подтверждено** (`DFlash2` + BAR1 P2P, [Issue #1](https://github.com/sayomiyori/qwen4-35b-a3b-lab/issues/1)) |
| [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | **1 039** solo | 403,1 B-tree / 553,9 (`c1json`) | **Не воспроизводится** |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `dflash` | проза 208, код 435–452, HumanEval 692 | проза **297,2**, код **541,2–691,2**, **HumanEval 791,3 дек.** (`93,3 %` на `seppia`) | Здесь выше во всех режимах |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `conc` | **2 820 tok/s** на 96 запросах (1× 3090) | **1 134,5** @8 (`1×` `QEngine B`); **2 704,3** @16 (`TP3 B`); **4 037,5** @48 (`--replicas 3`, 262K) | Контейнер 43 ГБ пропущен; 3 карты на 262K выше 2 820 |
| [`lulakien/qwen4-35b-a3b-2x3090`](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | 546 код, 1 026 на 4 потоках, 1M ctx (vLLM) | **226,5** код, **337,8** @4, 1M не влезает по KV | **Ниже в 2,4×; 1M отклонён** |
| [`JakeATX/llamAmpere`](https://github.com/JakeATX/llamAmpere) | 323–343 (`temp=1`) | 507,6–691,2 | Здесь выше |
| Сток `llama.cpp` | 110–134 (158 с MTP) | **213,0** (`MTP n=4`) | 1,6× |
| [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.8` | 1,6× декод, 2,2× драфтинг | 155,0 против 691,2 у seppia | Отстаёт в 4,5× |

---

## Топология стенда

Мостов NVLink на машине нет — весь обмен между картами идёт по PCIe 4.0 ×16. С связкой `gpu-unlock/2.0.0` + `nvidia-open-p2p/580.196.07` DKMS + отключением ACS на корневых портах (`nvidia-p2p-acs.service`) на голом железе постоянно активен **полный трёхсторонний BAR1 P2P (`OK` по всем 6 направлениям, `26,31–26,37 GB/s`)**, переживающий перезагрузки и обновления ядра. Документация по хосту — в [`sayomiyori/3x3090-ai-lab`](https://github.com/sayomiyori/3x3090-ai-lab).

```mermaid
flowchart LR
    subgraph Host["Хост · EPYC 7543 · 503 ГиБ RAM · NVMe 915 ГиБ"]
        ENGRAM[("Таблица Engram / PLE 20B\nPinned RAM и Page Cache\n0 ГиБ VRAM")]
    end

    subgraph Daily["Повседневный режим (:8003 + :8095)"]
        G0["GPU 0 · RTX 3090 24 ГиБ\nseppia main cu135 :8003\nСток UD-IQ4_XS + DFlash2\n680 @512K seal2 · 691 @262K int8"]
        G1["GPU 1 · RTX 3090 24 ГиБ\nСвободна / A-B и пара TP2\n(PHB 26,37 GB/s BAR1 P2P)"]
        G2["GPU 2 · RTX 3090 24 ГиБ\nStrata :8095 (0/10 отказов)\nUnbound IQ3_XXS · 512K ctx\n403,1 B-tree · 133 @487K"]
    end

    subgraph Multi["Мультикарта QEngine 2.2.0 + DFlash2 (:8080)"]
        TP["TP2 / TP3 · BAR1 P2P (26,4 GB/s)\nA-KF TP3: 734,6 соло · 2 610 @16 · 93,3% HE\nB INT4: 689,5 B-tree TP2 · 2 704 @16 TP3"]
        REP["--replicas 3 · 48 слотов\n3 × 262K ctx · общая 20,8 ГБ host n-gram\nB: 3 703 @32 · 4 038 @48 (4 441 OC)"]
    end

    ENGRAM --> G0
    ENGRAM --> G2
    ENGRAM --> TP
    ENGRAM --> REP
    Daily -.->|"qe_tp2.sh / qe_tp3.sh / qe_replicas3.sh"| Multi

    classDef neutral fill:#140F11,stroke:#2C1F23,color:#F4EEEC
    classDef accent fill:#220D11,stroke:#DC2626,color:#F4EEEC
    classDef muted fill:#191215,stroke:#6E262B,color:#D8CCCE
    class G1,ENGRAM neutral
    class G0,TP,REP accent
    class G2 muted
```

| Узел | Характеристики |
| :--- | :--- |
| GPU | 3× NVIDIA RTX 3090 24 ГиБ (`sm_86`, лимит 350 Вт сток, без разгона, 32 ГиБ Resizable BAR, `boot_vga=0`, **без NVLink**) |
| Шины и P2P | `GPU 0 ↔ GPU 1` через PCIe 4.0 ×16 host bridge (`PHB`); `GPU 2` за вторым host bridge в NUMA 0 (`NODE`). Bare-metal BAR1 P2P **`OK` для всех 6 пар** (`26,31–26,37 GB/s` по `cudaMemcpyPeerAsync`; ранние замеры `CNS` от 8–10 декабря сохранены для сравнения) |
| CPU и ОЗУ | AMD EPYC 7543 (64 потока, Milan), **503 ГиБ** доступно Linux |
| Диск | NVMe 915 ГиБ (шарды GGUF/QEngine + таблица n-gram 20B в pinned/page cache) |
| ОС / драйвер / CUDA | Ubuntu 24.04.5, ядро `6.8.0-151-generic`, драйвер **`580.196.07`** (`nvidia-open-p2p` + `gpu-unlock/2.0.0` DKMS), CUDA `12.8–13.5` |

Снимки стенда с самой машины: [`logs/rig/rig-snapshot-2026-12-12-p2p.txt`](logs/rig/rig-snapshot-2026-12-12-p2p.txt) (BAR1 P2P `OK`) и [`logs/rig/rig-snapshot-2026-12-09.txt`](logs/rig/rig-snapshot-2026-12-09.txt) (сток `CNS`).

---

## Движки и веса

### Движки инференса ([`docs/engines.md`](docs/engines.md))

| Движок | Репозиторий | Версия | Итог |
| :--- | :--- | :--- | :--- |
| **seppia** | [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | `main` `d1d7b4f` (`cu135`) | **Лидер 1 GPU и 1M** — **691,2 / 680,0 tok/s**, `SealKV` 512K–1M в 24 ГиБ (только 1 слот) |
| **QEngine** | [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | `2.2.0` (`ad5e020`, `cu135`) | **Лидер мультикарты и батча** — `A-KF`: **734,6** соло TP3 P2P (`93,3%` HE); `B` (`INT4`): **689,5** B-tree TP2, **2 704,3** @16 TP3, **4 037,5** @48 `--replicas 3` (`4 441` OC) |
| **Strata** (форк) | [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | `ead3842` | Uncensored GGUF 512K (`403,1` B-tree) и 3-GPU layer split (`829,5` @8; под сплитом откат на `MTP`) |
| **Strata** (upstream) | [`Niko1221/Strata`](https://github.com/Niko1221/Strata) | `0.2.28` | База форка выше |
| **vLLM W4A16** | [`vllm-project/vllm`](https://github.com/vllm-project/vllm) | `0.34.0` (`cu130`) | Минимум 2 карты (TP1 OOM) — `226,5` соло TP2, **1 697,4 tok/s** на 24 слотах PP2 @8K |
| **llama.cpp** | [`ggml-org/llama.cpp`](https://github.com/ggml-org/llama.cpp) | `b13004` | Эталон совместимости (`213 tok/s` с `MTP n=4`), без 512K на 24 ГиБ |
| **Maya** | [`mw00/project-maya`](https://github.com/mw00/project-maya) | `v1.2.8` | `155 tok/s` (`auto`); полезен вектор `--ablate` |

Разобраны без запуска: [`kaiLLM`](https://github.com/the-kaitchup/kaiLLM), [`NInfer-3090`](https://github.com/ashalliants/ninfer-3090), [`llamAmpere`](https://github.com/JakeATX/llamAmpere), [`HyperQwen`](https://github.com/syv-ai/HyperQwen), [`Mooncake`](https://github.com/kvcache-ai/Mooncake).

### Веса и драфтеры ([`docs/weights.md`](docs/weights.md))

| Роль | Набор | Источник | Размер на диске / GPU |
| :--- | :--- | :--- | ---: |
| Скоростной эталон 1 GPU | **Сток `UD-IQ4_XS`** | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19,0 ГиБ (+ 11,5 ГиБ host engram) |
| Нативный чекпойнт QEngine (`A-KF`) | **`KF4-DenseINT8`** | [`bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine`](https://huggingface.co/bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine) | ~18,9 ГиБ GPU + 20,8 ГБ host n-gram |
| Скоростной QEngine (`B`) | **`INT4-DenseINT4`** | [`bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine`](https://huggingface.co/bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine) | ~22,2–23,5 ГиБ GPU + 20,8 ГБ host n-gram |
| Uncensored (`0/10` отказов) | **Unbound v1.1** | [`nokeepai/Qwen4-35B-A3B-Unbound-GGUF`](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14,8 ГиБ (`IQ3_XXS`) / 19,3 ГиБ (`IQ4_XS`) |
| Чекпойнт vLLM (2 карты) | **`W4A16-FP8PLE`** | [`Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE`](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE) | 42,58 ГиБ (23,6 ГиБ GPU + 19 ГиБ PLE) |
| Компактный GGUF | `GSQ-RCO IQ3_XXS` | [`ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14,03 ГиБ |
| Блоковый драфтер | **`DFlash2`** | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 МБ (`model.safetensors` / Radix) / 213 МиБ (`q4_0-sel4`) |
| Базовая модель | `Qwen4-35B-A3B` | [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 ГиБ (BF16) |

---

## Как воспроизвести

Полные профили, рецепт постоянного BAR1 P2P DKMS, сборка паков и возврат повседневного режима: [`docs/setup.md`](docs/setup.md). Лончеры: [`scripts/`](scripts). Пробы: [`bench/`](bench/README.md). Сырые артефакты: [`benchmarks/raw/`](benchmarks/raw/README.md).

```bash
# 1× RTX 3090: seppia main cu135 + сток UD-IQ4_XS + DFlash2, 512K seal2 (680,0 кор. / 481,7 B-tree; kv=int8 --ctx 262144 даёт 691,2)
CUDA_VISIBLE_DEVICES=0 seppia serve Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path ./dflash2-radix \
  --quant kv=seal2 --embed-host --ctx 524288 --port 8003

# 2× или 3× RTX 3090: QEngine 2.2.0 тензор-параллель + DFlash2 + BAR1 P2P (686,0 TP2 / 734,6 TP3 соло; 2 308 / 2 610 @16)
./scripts/qe_tp2.sh          # --devices 0,1, FLASH_DFLASH=1, --max-ctx 262144
./scripts/qe_tp3.sh          # --devices 0,1,2, FLASH_PAR=tp, FLASH_DFLASH=1, пул KV 3,07M

# 3× RTX 3090 максимальный флот: 3 независимые реплики 262K с общей 20,8 ГБ pinned n-gram (3 425,6 tok/s @32)
./scripts/qe_replicas3.sh    # --devices 0,1,2 --replicas 3, FLASH_DFLASH=1
```

Три неочевидных грабли, каждая из которых стоила вечера:
1. **Проверяйте в логе старта `QEngine`, что поднялся именно `DFlash2`**: без `<model_dir>/dflash2` или `FLASH_DFLASH_MODEL=/path/to/model.safetensors` Qwen4 молча откатывается на `[flash] DFlash2 drafter: none found ... MTP drafts`, теряя ~30 % скорости одиночного стрима.
2. **У `strata --serve` нет флага `--gpus`, а под `--layer-split` отключается `DFlash2`**: карты выбираются только через `CUDA_VISIBLE_DEVICES` (на старте все карты должны быть свободны), а под сплитом движок откатывается на `MTP` (`173,5 tok/s` соло).
3. **Контекст 1M на `seppia` требует `seal2` KV**: `--quant kv=int8` стабилен на 262K–512K, но на 1M падает в генерации (`qsa_indexer.cu:1409`).

---

## Оговорки

| Оговорка | Детали |
| :--- | :--- |
| Жадный против сэмплинга | Основные таблицы сняты при `greedy T=0`, если не указано иное; в `club-3090` приведены оба режима (`temp=0.6` и `T=0`) |
| HTTP против счётчика движка | Основные таблицы включают HTTP-сервер (`completion_tokens / (wall - TTFT)`); секция `c1json` считает по `decode_ms` движка |
| Разные кванты | `seppia` — `UD-IQ4_XS` (`19,0 ГиБ`) или `Unbound IQ4_XS` (`19,3 ГиБ`), `QEngine` — `KF4-DenseINT8` (`A-KF`), `Strata`/`llama.cpp` — `IQ3_XXS` (`14,8 ГиБ`), `vLLM` — `W4A16-FP8PLE` |
| `TP3` против `--replicas 3` | `TP3` объединяет пул KV на 3,07 млн токенов и даёт `734,6 tok/s` соло (`2 610,3` @16); `--replicas 3` поднимает три независимых инстанса по 262K (`508,6` соло, `3 425,6` @32) |
| Без P2P против BAR1 P2P | Оба набора многокарточных замеров (`CNS` и BAR1 P2P `OK`) сохранены в `docs/multi-card-3x3090.md` и `benchmarks/results.json` |
| Сток vs разгон GDDR6X | Все базовые таблицы — сток (`0 МГц`); обратимый разгон GDDR6X `+1000 МГц` (`10 501 МГц`, NVML `+2000`) вынесен отдельно и сбрасывается на выходе |
| Исключено | Бенчмарки шире 164-задачного `HumanEval` (`SWE-bench`/`MMLU`), `Vision` на `QEngine`/`Strata`/`vLLM` (замерен только на `seppia` GPU 0: панель `6/7`, `374,6 → 334,2 tok/s`, `reuse=none`), 43 ГБ контейнер `HyperQwen` и **1M на `int8` KV или `vLLM`** |

---

## Документация

| Документ | Содержание |
| :--- | :--- |
| [`PROJECT-MAP.md`](PROJECT-MAP.md) | Единая карта: границы репо, хронология 31 этапа, срез `GPU 0` на хосте и дерево файлов |
| [`docs/single-rtx-3090-benchmarks.md`](docs/single-rtx-3090-benchmarks.md) | Всё про **одну** 3090: 691,2 / 680,0 tok/s, 1 134,5 @8 (`B`), 512K–1M `seal2`, бюджет VRAM |
| [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md) | 2× и 3× 3090: layer split против TP2/TP3 и `--replicas 3`, `DFlash2` против `MTP`, без P2P против BAR1 P2P (`26,37 GB/s`) |
| [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md) | Что ускорило `seppia` на 512K/1M: сток против Unbound, реальный текст против needle, сборки `cu134`/`cu135` |
| [`docs/faq.md`](docs/faq.md) | Короткие ответы: 24 ГБ, лучший движок, DFlash2 против MTP, BAR1 P2P без NVLink, 8–48 агентов, выбор кванта |
| [`docs/stages.md`](docs/stages.md) | Хронологический инженерный лог на 31 этап со всеми замерами, тупиками и фиксами |
| [`docs/engines.md`](docs/engines.md) | 6 проверенных движков + 5 разобранных проектов: точные версии, флаги, ограничения |
| [`docs/weights.md`](docs/weights.md) | Наборы весов, паки `DFlash2`, объём на диске/GPU и особенности форматов |
| [`docs/repos.md`](docs/repos.md) | Ревизия 13 сторонних репозиториев, заявленные цифры против локальных замеров, проверка 404 |
| [`docs/methodology.md`](docs/methodology.md) | Железо, промпты, правила подсчёта, поправки при сравнении с чужими бенчмарками и ловушки |
| [`docs/setup.md`](docs/setup.md) | Команды запуска, порты, рецепт `QEngine` + BAR1 P2P DKMS, `vLLM` TP2/PP2, сборка паков |
| [`bench/`](bench/README.md) | Python-харнесс без зависимостей: панель 7/7, HumanEval 164, короткий/длинный код, `club_probe`, батч |
| [`bench/agent_loop.md`](bench/agent_loop.md) | Агентный бенчмарк из 9 задач: протокол, изолированный грейдер, последовательно и в 4 потока |
| [`benchmarks/results.json`](benchmarks/results.json) | Единый машиночитаемый источник (114 замеров + спецификация дашборда для `scripts/make-charts.py`) |
| [`benchmarks/raw/`](benchmarks/raw/README.md) | Сырые артефакты (панели, прогоны `c1json`, логи `QEngine`/`seppia`/`vLLM`) + `runs.csv` |
| [`logs/`](logs/README.md) | Логи старта движков и снимки стенда (`CNS` и BAR1 P2P `OK`) |
| [`scripts/`](scripts) | Лончеры и детерминированный генератор SVG-дашборда (`scripts/make-charts.py`) |

---

## Обновление движков (20–21 декабря): `seppia v0.8.2`, `QEngine 2.5.0`, `llamAmpere v0.9.1.2`

Сток (`0 МГц`), сырые санитизированные логи: [`results/engine-refresh-dec20/`](results/engine-refresh-dec20/).

| Движок / профиль | GPU | `short_code` | `btree` | `batch 1 / 4 / 8 / 32` (агр.) | `realdepth` (~104K) префилл / декод | Заметки |
|---|---:|---:|---:|---:|---:|---|
| `seppia v0.8.2` (`int8`) | 1× | 475,1 (`474,5` соло) | 386,5 (`True`, 10 кл.) | 478,2 / 481,0 / 481,1 / - | **10 407** / 288,1 | Самый быстрый холодный префилл 104K |
| `seppia v0.8.2` (`seal2`) | 1× | 464,2 (`514,3` `low`) | 360,2 (`False`, 10 кл.) | 439,2 / 576,1 / **791,9** / - | 9 622 / 263,1 | Фикс `@8` на `seal2`; `low` HE `151/164` (`474,7` wall), агент `9/9, 5,4с` |
| **`QEngine 2.5.0` (`B`)** | 1× | **680,7** (`697,1` прогрет.) | 613,0 (`False`, 10 кл.) | **612,1 / 835,4 / 1 198,2 / 1 655,5** | 8 337 / 259,6 | `0` ошибок на всех батчах |
| `QEngine 2.5.0` (`A-KF`) | 1× | 576,9 (`586,6` прогрет.) | - | 501,7 / - / 1 036,7 / - | - | `0` ошибок |
| `QEngine 2.5.0` (`B`, TP2) | 2× | 676,9 (`709,2` прогрет.) | 562,4 (`True`, 10 кл.) | 620,1 / - / 1 399,8 / 2 065,5 (`1 849,4` @16) | - | Откат на host-staged: P2P check упал на `[1,2]`, причина относительно `2.4.0` `[0,1,2]` не локализована |
| `llamAmpere v0.9.1.2` | 1× | 375,5 (`384,4` прогрет.) | 360,8 (`True`, 10 кл.) | - | 3 319 / 208,2 | Сборка `cuda12` |

Примечание: `qe250_tp2_b_realdepth.txt` оказался пустым (0 байт) и не включён в логи.

### Новый движок Dec 21: [`qwen4_fast v0.4.1`](https://github.com/chenwainuo/qwen4_fast) (`UD-IQ4_XS` `.q4iq`, `hybrid`, 262K `int8`)

1× RTX 3090 сток (`0 МГц`), чистый однопоточный прогон (`GPU1=23513MiB`). Сырые санитизированные логи: [`results/new-engines-dec21/`](results/new-engines-dec21/).

| Проба | Уровень | Результат |
|---|---|---|
| `short_code` | `off` / `low` | 633,5 (632,9–634,2) / 455,6 (455,3–455,7) ток/с |
| `btree` | `off` | 466,8 ток/с (`compiles=True`, 10 кл., `ttft=0,09с`, `out=10405`) |
| `club` T=0,6 / T=0 (`wall_tps`) | `off` | **308,3 / 505,2** \| **299,5 / 510,7** (новые рекорды 1× Qwen4) |
| `batch 1 / 4 / 8` (1-slot serialized) | `off` | **564,9** / 563,8 / 564,2 ток/с (`0` ошибок) |
| `realdepth @104,056` | `off` | 5 096 префилл / 280,8 декод (`20,4с` префилл) |
| **HumanEval (`max=16384`, `conc=1`)** | `off` | **155/164 (94,5 %) за `50,3с` — `666,5` agg wall / `981,8` mean decode** (`avg_ttft=70,3ms`) |
| `agent_loop serial` (9 задач) | `low` | 9/9, 6,0 с/задача (`301,8 tok/s`, 68 вызовов, 0,22 ремонта, `wall=53,7с`) |

Существующий шард 1 `UD-IQ4_XS` локально упакован через `tools/pack_gguf_iq.py` в `.q4iq` (prebuilt v0.4.1 не принимает сырой GGUF).

### 25 декабря (Этап 34): `seppia v0.8.5` (`cu134`) и матрица SealKV против `v0.8.2`

1× RTX 3090 сток (`0 МГц`, изолированная GPU 1, `40/40 resident`). Санитизированные логи: [`results/seppia-v085-dec25/`](results/seppia-v085-dec25/) и [`stage34_seppia_v085_sealkv.txt`](benchmarks/raw/logs/stage34_seppia_v085_sealkv.txt). Баг-репорт: [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605).

| Профиль (ctx) | `short_code` (`off` / `low`) | `btree` (`off`) | `batch 1 / 4 / 8` (агр.) | `realdepth` (~104K / 214K) префилл / декод | Заметки |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **`seppia v0.8.5` (`seal2` 512K)** | **631,8** / **681,1** | **405,5** (`True`, 10 кл.) | 584,1 / **909,5** / 882,0 | **102,585 с** (1 017) / 238,9 | `club T=0.6`: `269,8 / 450,8` wall (`T=0`: `298,6 / 512,1`); **HE `155/164` (`41,1 с`, `800,4` wall)**; агент serial `9/9, 56,8 с`, p4 `7/9, 33,2 с` |
| **`seppia v0.8.5` (`int8` 262K)** | **621,7** / — | **407,9** (`True`, 11 кл.) | 593,9 / **1 105,4** / **1 330,4** | **10,647 с** (9 800, `cpu_misses=0`) / 221,3 | Выше `QEngine 2.5.0 B` `@8` (`1 198,2`); не затронут `#605` |
| **`seppia v0.8.5` (`seal2` 1M)** | **627,6** / — | — | — | **262,434 с** (817 @214K) / 187,9 | `23,43 ГиБ` VRAM, `cpu_misses=0` |

**Матрица префилла SealKV на 104 339 токенах (`ctx=524288`, `40/40 resident`):**

| Формат KV | `v0.8.5` `short_off` | `v0.8.5` `42K` (`reuse=none`) | `v0.8.5` `104K` префилл | `v0.8.2` `104K` префилл | Замедление |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `int8` (262K, контроль) | 621,7 | — | **10,647 с** (`reuse=none`, 9 800 tok/s) | — | норма |
| `seal2` (512K) | 631,8 | 19,390 с (2 167 tok/s) | **102,585 с** (`reuse=none`, 1 017 tok/s) | **10,880 с** (9 590 tok/s) | **9,4×** |
| `seal2` (`--kv-resident off`) | — | — | **102,794 с** (`reuse=none`, 1 015 tok/s) | — | **9,4×** |
| `seal3` (512K) | 625,7 | 19,690 с (2 134 tok/s) | **84,155 с** (+62 339 ток, 741 tok/s; сумма 103,8 с) | **11,355 с** (9 189 tok/s) | **9,1×** |
| `seal4` (512K) | 640,6 | 19,476 с (2 157 tok/s) | **83,434 с** (+62 339 ток, 747 tok/s; сумма 102,9 с) | **11,168 с** (9 343 tok/s) | **9,2×** |
| `seal42` (512K) | 635,1 | 19,480 с (2 157 tok/s) | **83,610 с** (+62 339 ток, 746 tok/s; сумма 103,1 с) | **11,047 с** (9 445 tok/s) | **9,3×** |

Боевой GPU 0 оставлен на `seppia v0.8.2` (`ddf065c`, `seal2 512K`) до исправления `#605`.

---

## Лицензия

MIT — см. [`LICENSE`](LICENSE). Сторонние движки, кванты и веса сохраняют собственные лицензии; ссылки собраны в [`docs/engines.md`](docs/engines.md) и [`docs/weights.md`](docs/weights.md).

---

<div align="center">

<sub><a href="https://github.com/sayomiyori">@sayomiyori</a> · <a href="README.md">English version</a> · <a href="PROJECT-MAP.md">Карта проекта</a> · <a href="docs/single-rtx-3090-benchmarks.md">Single 3090</a> · <a href="docs/multi-card-3x3090.md">3× 3090 &amp; P2P</a> · <a href="docs/faq.md">FAQ</a> · <a href="docs/stages.md">Лог 34 этапов</a> · <a href="llms.txt">llms.txt</a> · <a href="https://github.com/sayomiyori/3x3090-ai-lab">3x3090-ai-lab</a></sub>

</div>
