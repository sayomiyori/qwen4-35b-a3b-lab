<div align="center">

<img src="assets/hero-banner.svg" alt="qwen4-35b-a3b-lab — Замеры Qwen4-35B-A3B на 1× и 3× RTX 3090" width="100%" />

<p>
  <a href="README.md">English</a> ·
  <strong>Русский</strong>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="docs/stages.md">Лог 21 этапа</a> ·
  <a href="docs/setup.md">Запуск</a> ·
  <a href="docs/faq.md">FAQ</a> ·
  <a href="llms.txt"><code>llms.txt</code></a> ·
  <a href="https://github.com/sayomiyori/3x3090-ai-lab">3x3090-ai-lab</a>
</p>

<p>
  <a href="assets/dashboard/badge-short-code.svg"><img src="assets/dashboard/badge-short-code.svg" alt="644 tok/s: декод короткого кода на одной карте" width="260" /></a>
  <a href="assets/dashboard/badge-long-code.svg"><img src="assets/dashboard/badge-long-code.svg" alt="477 tok/s: декод длинного кода на одной карте" width="260" /></a>
  <a href="assets/dashboard/badge-batch-8.svg"><img src="assets/dashboard/badge-batch-8.svg" alt="1 314 tok/s агрегат на 8 агентов (QEngine TP3), около 164 tok/s каждому" width="260" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-prefill.svg"><img src="assets/dashboard/badge-prefill.svg" alt="7 688 tok/s префилл на контексте 100K" width="260" /></a>
  <a href="assets/dashboard/badge-context.svg"><img src="assets/dashboard/badge-context.svg" alt="512K максимальный стабильный контекст" width="260" /></a>
  <a href="assets/dashboard/badge-prefix-cache.svg"><img src="assets/dashboard/badge-prefix-cache.svg" alt="0,00 с TTFT при попадании в префикс-кэш" width="260" /></a>
</p>

<p>
  <a href="#кратко">Кратко</a> ·
  <a href="#одна-rtx-3090">Одна 3090</a> ·
  <a href="#замеры">Замеры</a> ·
  <a href="#заявленное-против-измеренного">Заявленное vs факт</a> ·
  <a href="#топология-стенда">Стенд</a> ·
  <a href="#движки-и-веса">Движки и веса</a> ·
  <a href="#как-воспроизвести">Запуск</a> ·
  <a href="#оговорки">Оговорки</a> ·
  <a href="#документация">Документы</a>
</p>

</div>

---

Два дня замеров **Qwen4-35B-A3B** (35B MoE, ~3B активных параметров, 20B n-gram таблица на NVMe/RAM) на моём сервере **3× RTX 3090 (72 ГиБ VRAM, `sm_86`, без NVLink)** + **AMD EPYC 7543** + **503 ГиБ RAM** на шести движках, которые реально запускались (seppia, Strata, llama.cpp, Maya, vLLM, QEngine — всего разобрано семь), и пяти наборах весов/драфтеров, со всеми командами запуска.

Каждая цифра ниже снята на этом стенде. Неподтверждённые или нестабильные режимы — **контекст 1M на `int8` KV** (падает в генерации; `seal2` держит 1M с иголками 2/2), **HumanEval** и чужие заявления о **1 039 tok/s**, не воспроизведённые даже на их собственном стенде — явно вынесены в ограничения.

---

## Одна RTX 3090

Второй карты нет — почти всё из этого репозитория работает и так. Подробная страница по одной карте: [**docs/single-rtx-3090-benchmarks.md**](docs/single-rtx-3090-benchmarks.md) (по-английски), там же точные флаги, бюджет VRAM и команды.

| Показатель | Результат | Условия |
| :--- | ---: | :--- |
| Декод, короткий код | **644,6 tok/s** | `seppia` + сток `UD-IQ4_XS` + `DFlash2`, окно 524 288 |
| Декод, длинный код (B-tree, 10 852 ток.) | **477,5 tok/s** (541,2 на стоковых весах) | TTFT 50-66 мс |
| Декод, свободный текст | **251,3 tok/s** | драфтер не попадает |
| Префилл на 100K | **7 688 tok/s** | `int8` KV |
| Декод на глубине 100K | **209 tok/s** | иголки 2/2 |
| Префилл / декод на 487K | **5 478 / 231 tok/s** | окно 512K, 20,6 ГиБ VRAM |
| Стабильный контекст | **512K** на `int8` KV; до **1M** только на `seal2` | `int8` на 1M падает в генерации; `seal2` держит 974K иголки 2/2 (23,4 ГиБ) |
| VRAM на 512K | **20,6 из 24 ГиБ** | веса + `int8` KV + драфтер |

Одна карта — это не бутылочное горлышко для 35B MoE. Узкое место здесь — параллельность: у `seppia` нет батч-слотов, поэтому 4–8 агентов одновременно требуют трёх карт (см. ниже).

---

## Кратко

Одиночный стрим на одной RTX 3090 упирается в **644,6 tok/s** (устойчивое состояние, прогоны 2-3). Дальше ускоряться можно только количеством карт, и режим мультикарты решает, насколько: на одних и тех же трёх картах послойная раскладка даёт **173,5 tok/s** в одиночном стриме, а тензор-параллель — **458,7**, при этом агрегат на восьми агентах идёт **829,5 → 1 313,5 tok/s** (`Strata` layer split против `QEngine` TP3). Основная моя схема для параллельных агентов — три карты, `--batch 4..8` на `Strata` или TP3 на `QEngine`.

| Сценарий | Лучший результат на стенде | Движок и раскладка |
| :--- | ---: | :--- |
| Одиночный стрим, короткий код (600 ток.) | **644,6 tok/s** | `seppia`, 1 карта (сток `UD-IQ4_XS` + `DFlash2`) |
| Одиночный стрим, длинный код (B-tree 10,8K) | **477,5 tok/s** (541,2 сток) | `seppia`, 1 карта (`TTFT 50–66 мс`) |
| Одиночный стрим, свободный текст | **251,3 tok/s** | `seppia` / `Maya` / `Strata` |
| 4 агента одновременно | **559,5 tok/s** (557,6 @256K) | Форк `Strata`, 3 карты, `--batch 4` (~140/агент) |
| 8 агентов одновременно | **1 313,5 tok/s** (×2,05) | `QEngine` TP3, 3 карты, 262K (~164/агент); `Strata` layer split даёт 829,5 |
| 3 карты, тензор-параллель | **458,7 tok/s** одиночный стрим · **1 611 tok/s** на 16 стримах | `QEngine` TP3, 262K, драфты `MTP` |
| 24 стрима на двух картах | **1 697,4 tok/s** | `vLLM` PP2, 24 слота, окно 8K, W4A16 (~71/стрим) |
| Префилл на 100K | **7 688 tok/s** | `seppia` (1 карта, `int8` KV) |
| Декод на глубине 100K | **209 tok/s** (2/2 иголки) | `seppia` (1 карта) |
| Максимальный стабильный контекст | **512K** (487K иголки 2/2) | `seppia` (**177 tok/s**), `Strata` (133 tok/s) |
| Префикс-кэш (повтор 5 098 ток.) | **TTFT 0,00 с** (255×) | `seppia` (`0,61 с → 0,00 с`) |
| Отказы на uncensored-весах | **0 / 10** | `Unbound v1.1` на всех движках |
| Компиляция кода (Python B-tree + 6 тест-классов) | **да (7/7 панель)** | Каждый проверенный движок |

---

## Замеры

### 1. Одиночный стрим на одной RTX 3090

<sub>Подробная страница по одной карте (VRAM, окружение, команды): [**docs/single-rtx-3090-benchmarks.md**](docs/single-rtx-3090-benchmarks.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-engines-single-gpu.svg"><img src="assets/dashboard/chart-engines-single-gpu.svg" alt="Столбчатая диаграмма: скорость декода по движкам на одной RTX 3090 — seppia 565 и 507,6; сток seppia 541,2; Strata 398/404,5; llama.cpp 213/222; Maya 155/128" width="100%" /></a>
</p>

Одни и те же веса, где позволяют загрузчики, один и тот же B-tree промпт (10 852 токена на выходе), жадный декод `T=0`, thinking off (`enable_thinking=false`):

| Движок | Веса | Короткий код | Длинный код | B-tree | TTFT |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **seppia** | `Unbound v1.1 IQ4_XS` + `DFlash2` | **565** | **507,6** | — | **50–66 мс** |
| **seppia** | Сток `UD-IQ4_XS` + `DFlash2` | — | — | **541,2** | 66 мс |
| **Strata** (форк `alesha-pro`) | `Unbound v1.1 IQ3_XXS` + `DFlash2` | 398 | 404,5 | 403,1 | 60 мс |
| **llama.cpp** `b13004` (`MTP n=4`) | `Unbound v1.1 IQ3_XXS` | 213 | 222 | 208 | ~270 мс |
| **Maya** `v1.2.8` (`auto` draft) | Сток `UD-IQ4_XS` | 155 | — | 128 | — |
| **llama.cpp** (`alesha` uncensored) | `IQ3_XXS` (старая MTP-голова) | — | — | 139,9 | — |

Стоковый `llama.cpp` без MTP даёт на этом стенде **110–134 tok/s**; включение обновлённой головы MTP (`--spec-type draft-mtp --spec-draft-n-max 4`) поднимает скорость до **213 tok/s** (+75% к базе 122).

---

### 2. Масштабирование батча на 3 GPU и глубина контекста

<p align="center">
  <a href="assets/dashboard/chart-scaling-multi-gpu.svg"><img src="assets/dashboard/chart-scaling-multi-gpu.svg" alt="График: агрегатная пропускная способность на 1, 4, 8, 16 и 24 стримах — QEngine TP3 выходит на 1 611 tok/s на 16 стримах, около 101 на агента" width="100%" /></a>
</p>

#### Батч-слоты и послойная раскладка на 3 карты (`Strata` `--batch N --layer-split auto`)

| Конфигурация | 1 стрим | 4 стрима | 8 стримов |
| :--- | ---: | ---: | ---: |
| 1 карта, 1 слот (`DFlash2`) | **397,9** | 408,0 | 407,2 |
| 1 карта, `--batch 4` (упор в HBM) | 346,3 | 416,5 | 431,8 |
| 3 карты, `--batch 4` (layer split, `MTP`) | 173,8 | **559,5** | 585,1 |
| 3 карты, `--batch 8` (layer split, `MTP`) | 173,5 | 560,6 | **829,5** |
| 3 карты, **`QEngine` TP3** (тензор-параллель, `MTP`) | **458,7** | **935,1** | **1 313,5** |

Длина контекста стоит только памяти, не скорости (`Strata`, 3 карты, `--batch 4`):

| Окно контекста (`--max-context`) | Агрегат (4 стрима) | VRAM по картам (`GPU 0 / 1 / 2`) | TTFT (4 стрима) |
| ---: | ---: | :---: | :---: |
| `32 768` | 559,5 tok/s | `6 276 / 6 600 / 7 853 МиБ` | 0,02–0,23 с |
| `131 072` | 558,2 tok/s | `8 068 / 8 392 / 10 195 МиБ` | 0,02–0,24 с |
| **`262 144`** | **557,6 tok/s** | `10 486 / 10 810 / 13 353 МиБ` | **0,03–0,25 с** |

Четыре параллельных агента с рабочей историей **256K** держат **557,6 tok/s** (~140 tok/s каждому, TTFT до 250 мс) при запасе более 10 ГиБ на карту.

#### Глубина длинного контекста (1× RTX 3090, `int8` KV, две иголки на 25% и 75%)

<p align="center">
  <a href="assets/dashboard/chart-long-context.svg"><img src="assets/dashboard/chart-long-context.svg" alt="Диаграмма: префилл и декод на глубине — 7 688 tok/s префилл и 185 tok/s декод на 100K у seppia, 5 129 и 177 на 487K, 3 265 и 133 у Strata" width="100%" /></a>
</p>

| Глубина и движок | Префилл | Декод | Иголки | VRAM |
| :--- | ---: | ---: | :---: | ---: |
| 100K (`seppia`, `IQ4_XS`) | **7 688 tok/s** | **209 tok/s** | 2/2 | ~20,6 ГиБ |
| 487K (`seppia`, окно 512K) | **5 478 tok/s** | **231 tok/s** | real text | 21,7 ГиБ |
| 487K (`Strata`, окно 512K) | 3 265 tok/s | 133 tok/s | 2/2 | 22,3 |
| 974K (`seal2`, окно 1M) | 3 828 tok/s | 136 tok/s | 2/2 | 23,4 | ГиБ |

От 100K до 487K декод на `seppia` почти не падает (**185 → 177 tok/s**). `llama.cpp` 512K на 24 ГиБ не поднимает: KV не помещается рядом с 20,5 ГБ весов.

---

### 3. vLLM W4A16 на двух картах: потолок агрегата

<sub>Полный лончер и ограничения: [`docs/setup.md`](docs/setup.md#vllm-w4a16-tp2-and-pp2) · заметки по движку: [`docs/engines.md`](docs/engines.md#vllm) · сырой вывод: [`benchmarks/raw/logs/vllm_bench.out`](benchmarks/raw/logs/vllm_bench.out)</sub>

vLLM — единственный движок здесь, который не работает на одной карте: чекпойнт W4A16 на 42,58 ГиБ оставляет 23,08 ГиБ весов на карте с 23,56 ГиБ, и TP1 падает с `CUDA out of memory`. На двух картах он быстрее всех в конкурентной работе и медленнее всех в одиночном стриме:

| Раскладка | ctx / слоты | 1 стрим | 4 стрима | 8 стримов | 24 стрима |
| :--- | :--- | ---: | ---: | ---: | ---: |
| TP2 (Marlin W4A16) | 262 144 / 8 | **226,5** | 337,8 | 745,2 | — |
| PP2 | 32 768 / 8 | 182,2 | — | 853,4 | — |
| PP2 | 8 192 / 24 | 170,2 | 539,7 | 854,9 (16 → 1 423,7) | **1 697,4** |

B-tree в одиночном стриме: `prompt=184 out=9401`, TTFT 0,14 с, **227,2 tok/s**, код компилируется, 10 классов. Агрегат выходит на плато около 1 700 tok/s: 48 слотов дают 1 687,9, лишние запросы идут по ~35 tok/s. Приём MTP 81,8 % (2,64 токена за шаг), выгрузка PLE на NVMe в декоде не стоит ничего (0 МиБ за 5 с).

Цена — глубина контекста: конфигурация на 1 697 работает с окном 8K, а 1M не влезает — ёмкость KV при 262 144 составляет 487 709 токенов.

---

### 4. Чужой стенд `c1json`, префикс-кэш и A/B сэмплинга

<details>
<summary>Раскрыть: разбор стенда <code>c1json</code> (почему 1 039 не воспроизводится), префикс-кэш и сэмплинг</summary>

#### Структурный вывод на собственном стенде `alesha-pro/Strata` (`tools/bench/c1json`)
14 промптов, 7 видов структурного вывода на 1K и 8K, жадный декод, счёт по `decode_ms` самого движка по линейному протоколу (без HTTP):

| Вид промпта | Декод 1K | Декод 8K | Префилл 8K |
| :--- | ---: | ---: | ---: |
| `count` (1..600) | **553,9** | 534,3 | 4 187 |
| `table` (копирование чисел) | 453,5 | **464,7** | 3 980 |
| `array` (200 записей) | 402,3 | 409,9 | 4 366 |
| `extract` (документ → схема) | 403,2 | 341,3 | 3 842 |
| `csv` (вычисляемые столбцы) | 400,5 | 360,6 | 4 087 |
| `toolcall` (JSON-схема) | 213,3 | 217,0 | 3 646 |
| `free` (свободный текст) | 205,3 | 196,6 | 4 123 |

Заявленные **1 039 tok/s не воспроизводятся** на моём стенде — ни на их промптах, ни на их счётчике. Картина делится на copy-heavy (**400–554 tok/s**, драфтер попадает) и свободный текст (**205–217 tok/s**, промахивается).

#### Префикс-кэш (один промпт на 5 098 токенов дважды)

<p align="center">
  <a href="assets/dashboard/chart-prefix-cache.svg"><img src="assets/dashboard/chart-prefix-cache.svg" alt="Диаграмма: TTFT при попадании в префикс-кэш — seppia 0,61 с против 0,00 с, Strata 1,22 с против 0,06 с" width="100%" /></a>
</p>

| Движок | TTFT 1-й | TTFT 2-й | `cached_tokens` |
| :--- | ---: | ---: | ---: |
| seppia | 0,61 с | **0,00 с** | 5 098 |
| Strata | 1,22 с | **0,06 с** | 5 093 |

#### Жадный декод против сэмплинга (один и тот же B-tree промпт)

| Движок | Greedy `T=0` | Sampled `T=1.0 p=.95 k=20` |
| :--- | ---: | ---: |
| Strata | **400,4 tok/s** | 369,9 tok/s |
| seppia | **482,7 tok/s** | 474,1 tok/s |

Жадный `T=0` быстрее у обоих движков.

</details>

---

### 5. Агентный цикл: сервер действительно дорешивает задачу?

<sub>Методика, протокол и определения метрик: [`bench/agent_loop.md`](bench/agent_loop.md) · задачи: [`bench/agent_tasks/`](bench/agent_tasks/README.md) · сырой JSONL: [`bench/results/`](bench/results/README.md)</sub>

Девять небольших задач — три на генерацию кода, три на отладку, три на несколько файлов — четыре инструмента, скрытый грейдер и лимит в 14 шагов. Модель читает, правит, гоняет тесты и исправляет; грейдер копируется за пределы рабочей папки, поэтому его нельзя прочитать или отредактировать, и в конце он прогоняется ещё раз независимо от того, что модель заявила. Каждая конфигурация прошла одни и те же девять задач дважды: по одной и по четыре одновременно.

| Конфигурация | Решено (последовательно / 4) | Средний e2e (посл. / 4) | Время на 9 задач (посл. / 4) | Агрегат (посл. / 4) |
| :--- | :--- | :--- | :--- | :--- |
| **seppia, 1× 3090** | 9/9 · 9/9 | **2,1 с** · 6,6 с | **19,1 с** · **17,4 с** | 276 · 284 tok/s |
| vLLM PP2, 2× 3090 | 9/9 · 9/9 | 4,4 с · 9,5 с | 39,5 с · 28,5 с | 139 · 262 tok/s |
| Strata, 3× 3090, batch 32 | 8/9 · 9/9 | 6,0 с · 22,1 с | 54,0 с · 58,0 с | 249 · 131 tok/s |

Четыре вывода, которые важнее таблицы:

- **Победила одна карта.** seppia на одной 3090 решила все девять задач за 19,1 с и прошла 9/9; двухкарточный vLLM и трёхкарточный Strata потратили 39,5 и 54,0 с на ту же работу. На коротких агентных ходах время определяет число ходов, а каждый ход — декод на запрос: seppia держит 427 tok/s, против 184 у vLLM и 312 у Strata.
- **Масштабировался только vLLM.** Четыре струи сократили его время с 39,5 до 28,5 с и удвоили агрегат. У seppia нет батч-слотов (276 → 284 tok/s, без изменений, зато задержка задачи выросла втрое), а Strata ухудшилась — но тот прогон делил машину с трафиком владельца и доверия заслуживает меньше всех.
- **Скрытая переменная — декод на запрос.** Последовательно 427 / 184 / 312 tok/s, в четыре потока — 414 / 109 / 55. Батчинг покупает агрегат ценой скорости на агента, и на таких коротких задачах обмен не окупается по времени.
- **Одна и та же задача может пройти или упасть от планирования.** `a3-parse-duration` упала на последовательном прогоне Strata с `ValueError: invalid segment: '1h30m'` — парсер самой модели отверг валидный ввод — и прошла везде ещё при `temperature=0`. У одной попытки на задачу такой шум заложен конструктивно.

Две оговорки, без которых таблица читается неверно: запрошенные у vLLM 24 слота на деле были **8** при окне 32K (`Maximum concurrency for 32,768 tokens per request: 8.06x`), а задачи короткие (медиана ~550 сгенерированных токенов, самый большой промпт 13k). На многочасовой задаче по реальному репозиторию батчинг-движки выглядели бы иначе.

---

## Заявленное против измеренного

Внешние репозитории сверены через GitHub API **9 декабря 2026 года** (`quant-mind/Qwen4-35B-A3B-SM86-Fast` возвращает **404** и исключён). Полный разбор: [`docs/repos.md`](docs/repos.md).

| Репозиторий / движок | Заявляют (1× 3090, если не указано) | На моём стенде | Вывод |
| :--- | ---: | ---: | :--- |
| [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | код `430,5` | **507,6** | Выше здесь |
| [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | префилл `7 976` | 7 688 на 100K | Паритет |
| [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | **1 039** solo | 404,5 / 553,9 (`c1json`) | **Не воспроизводится** |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `dflash` | проза 208, код 435–452, HumanEval 692 | проза 205–217, код 507,6 | Код выше; HumanEval не мерил |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `conc` | **2 820 tok/s** на 96 запросах | 1 313,5 на 8 (3 карты, `QEngine` TP3) | **Ниже в 2,1×** |
| [`JakeATX/llamAmpere`](https://github.com/JakeATX/llamAmpere) | 323–343 (`temp=1`) | 507,6 / 565 | Выше здесь |
| [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | 607,7 код (2× 3090) | **458,7** короткий / **400,0** B-tree (TP3); 414,2 / 380,5 (TP2) | Ниже в 1,3×; 607,7 не воспроизводится |
| [`lulakien/qwen4-35b-a3b-2x3090`](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | 546 код, 1 026 на 4 стримах, 1M ctx | **226,5 код, 337,8 на 4**, 1M не влезает | Ниже в 2,4×; 1M отклонён |
| Сток `llama.cpp` | 110–134 (158 с MTP) | **213** (`MTP n=4`) | 1,6× |
| [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.8` | 1,6× декод, 2,2× драфтинг | 155 против 565 у seppia | Отстаёт в 3,6× |

Два структурных ограничения остаются, но оба уже, чем были: **массовая параллельность** (HyperQwen заявляет 96 слотов против 24 измеренных у vLLM; лучший агрегат на стенде — 1 697 tok/s на vLLM PP2, `QEngine` TP3 даёт 1 611 на трёх картах) и **контекст 1M** (держится только на `seal2`, на `int8` KV падает в генерации; у vLLM ёмкость KV кончается на 487 709 токенах).

---

## Топология стенда

Отсутствие NVLink принципиально: все многокарточные цифры здесь получены по чистому PCIe. По умолчанию используется **layer split** (`Strata`, `--batch`), но он не единственный режим: тензор-параллель на тех же трёх картах (`QEngine` TP3) сохраняет драфты и даёт 458,7 в одиночном стриме против 173,5 у сплита. Основная документация по хосту — в [`sayomiyori/3x3090-ai-lab`](https://github.com/sayomiyori/3x3090-ai-lab).

```mermaid
flowchart LR
    subgraph Host["Хост · EPYC 7543 · 503 ГиБ RAM · NVMe 915 ГиБ"]
        ENGRAM[("Таблица Engram 20B\nNVMe + 473 ГиБ Page Cache\n0 ГиБ VRAM")]
    end

    subgraph Daily["Повседневный режим (2 активные карты)"]
        G0["GPU 0 · RTX 3090 (24 ГиБ)\nseppia :8003\nUnbound IQ4_XS + DFlash2\n565 кор. / 507,6 B-tree"]
        G1["GPU 1 · RTX 3090 (24 ГиБ)\nСвободна / эксперименты\n(Maya / vLLM / c1json)"]
        G2["GPU 2 · RTX 3090 (24 ГиБ)\nStrata :8095\nUnbound IQ3_XXS · 512K ctx\n404,5 код / 133 @487K"]
    end

    subgraph Swarm["Режим 3-карточного батча (все 3 карты)"]
        BATCH["GPU 0 + 1 + 2 · Strata Layer Split :8095\n--layer-split auto --batch 4..8 --kv int8\n4 агента @256K: 557,6 tok/s · 8 агентов: 829,5 tok/s\n(QEngine TP3 на тех же картах: 1 313,5 tok/s)"]
    end

    ENGRAM --> G0
    ENGRAM --> G2
    ENGRAM --> BATCH
    Daily -.->|"Стоп :8003 и :8095 -> start-3gpu-batch.sh"| Swarm

    classDef neutral fill:#141011,stroke:#332629,color:#F2ECEA
    classDef accent fill:#240D10,stroke:#DC2626,color:#F2ECEA
    classDef muted fill:#1A1315,stroke:#6E262B,color:#DED4D6
    class G1,ENGRAM neutral
    class G0,BATCH accent
    class G2 muted
```

| Узел | Характеристики |
| :--- | :--- |
| GPU | 3× NVIDIA RTX 3090 24 ГиБ (`sm_86`, лимит 350 Вт, без разгона, **без NVLink**) |
| Шины | `GPU 0 ↔ GPU 1` через PCIe host bridge (`PHB`); `GPU 2` за вторым host bridge в **том же** NUMA-узле (`NODE`); PCIe 4.0 x16 (в простое линк опускается до gen 1); **P2P между картами нет** (`nvidia-smi topo -p2p` → `CNS` для всех пар) |
| CPU и ОЗУ | AMD EPYC 7543 (64 потока), **503 ГиБ** доступно Linux |
| Диск | NVMe 915 ГиБ (шарды GGUF + таблица n-gram 20B в page cache) |
| ОС / драйвер | Ubuntu 24.04.5, ядро 6.8.0-151, драйвер NVIDIA **580.178.04**, CUDA 12.8+ (`Strata` собрана на CUDA 12.8; в venv `vLLM` стоит `torch 2.14.0+cu130`) |

Снимок стенда с самой машины: [`logs/rig/rig-snapshot-2026-12-09.txt`](logs/rig/rig-snapshot-2026-12-09.txt).

---

## Движки и веса

### Движки инференса ([`docs/engines.md`](docs/engines.md))

| Движок | Репозиторий | Версия | Итог |
| :--- | :--- | :--- | :--- |
| **seppia** | [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | актуальная (`sm_86`) | Лидер одиночного стрима — `DFlash2` + `SealKV`, 512K стабильно на `int8` KV; 1M только на `seal2` (`int8` падает в генерации) |
| **Strata** (форк) | [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | `ead3842` | Лидер по батчу и 3 GPU — layer split + слоты; `DFlash2` откатывается на `MTP` под сплитом |
| **Strata** (upstream) | [`Niko1221/Strata`](https://github.com/Niko1221/Strata) | `0.2.28` | База форка выше |
| **llama.cpp** | [`ggml-org/llama.cpp`](https://github.com/ggml-org/llama.cpp) | `b13004` | Запасной эталон (`213 tok/s` с `MTP n=4`), без 512K на 24 ГиБ |
| **Maya** | [`mw00/project-maya`](https://github.com/mw00/project-maya) | `v1.2.8` | В 2,5–3,6× медленнее; интересен вектор `--ablate` |
| **vLLM W4A16** | [`vllm-project/vllm`](https://github.com/vllm-project/vllm) + [рецепт](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | `0.34.0` | Нужны две карты — 226,5 соло, **1 697 tok/s** на 24 слотах |
| **QEngine** | [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | 2.1.0 (`7793da1`), `FLASH_PAR=tp` | Замерен TP3 — **458,7** соло, **1 313,5** на 8, **1 611** на 16 на трёх картах; единственный движок, сохраняющий драфты между картами |

Разобраны без запуска: [`kaiLLM`](https://github.com/the-kaitchup/kaiLLM), [`NInfer-3090`](https://github.com/ashalliants/ninfer-3090), [`llamAmpere`](https://github.com/JakeATX/llamAmpere), [`HyperQwen`](https://github.com/syv-ai/HyperQwen), [`Mooncake`](https://github.com/kvcache-ai/Mooncake).

### Веса и драфтеры ([`docs/weights.md`](docs/weights.md))

| Роль | Набор | Источник | Размер |
| :--- | :--- | :--- | ---: |
| Uncensored по умолчанию | **Unbound v1.1** | [`nokeepai/Qwen4-35B-A3B-Unbound-GGUF`](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14,8 ГиБ (`IQ3_XXS`) / 19,3 ГиБ (`IQ4_XS`) |
| Стоковый эталон | `UD-IQ4_XS` | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19,0 ГиБ |
| Компактный квант | `GSQ-RCO IQ3_XXS` | [`ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14,03 ГиБ |
| Блоковый драфтер | `DFlash2` | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 МБ (Radix) / 213 МиБ (`q4_0-sel4`) |
| Базовая модель | `Qwen4-35B-A3B` | [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 ГиБ (BF16) |

---

## Как воспроизвести

Полные профили, порты, конвертация паков и возврат повседневного режима: [`docs/setup.md`](docs/setup.md). Что лежит в репозитории, а что готовить самому: [`setup.md` § что входит](docs/setup.md#what-ships-in-this-repository-and-what-you-bring-yourself). Лончеры: [`scripts/`](scripts). Пробы, которыми сняты цифры: [`bench/`](bench/README.md). Сырые выходы: [`benchmarks/raw/`](benchmarks/raw/README.md).

```bash
# Одиночный стрим: seppia + Unbound IQ4_XS + DFlash2 на одной 3090 (565 / 507,6 tok/s)
CUDA_VISIBLE_DEVICES=0 seppia serve Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path ./dflash2-radix \
  --quant kv=int8 --embed-host --ctx 262144 --port 8003

# 8 агентов: Strata с послойной раскладкой на трёх 3090 (829,5 tok/s агрегат, DFlash2 откатывается на MTP)
CUDA_VISIBLE_DEVICES=0,1,2 strata --serve --pack packs/unbound-iq3xxs \
  --native unbound/unbound-trunk40.gguf --kv int8 --max-context 262144 \
  --layer-split auto --batch 8 --batch-groups auto --spec 8 \
  --draft dflash2 --draft-model qwen4-gsq/dflash2-q4_0-sel4.pack

# 8 агентов: QEngine тензор-параллель на трёх картах (1 313,5 tok/s агрегат, драфты MTP сохраняются)
./scripts/qe_tp3.sh   # FLASH_PAR=tp, --devices 0,1,2, --max-ctx 262144, чекпойнт KF4-DenseINT8
```

Два неочевидных ограничения, каждое из которых стоило вечера:
1. У `strata --serve` **нет флага `--gpus`** (он существует только у `generate`). Карты задаются исключительно через `CUDA_VISIBLE_DEVICES`, а все три карты на старте должны быть свободны, иначе сплит молча отбросит занятую карту.
2. **`DFlash2` не стартует под `--layer-split`** — `Strata` молча откатывается на встроенный `MTP`, из-за чего одиночный стрим в трёхкарточном батче проседает до `173,5 tok/s`.

---

## Оговорки

Прочитать перед цитированием любой цифры выше:

| Оговорка | Детали |
| :--- | :--- |
| Жадный против сэмплинга | Мои замеры сняты при `greedy T=0`, если не указано иное; часть чужих цифр — `temp=1` |
| HTTP против счётчика движка | Основные таблицы включают обвязку HTTP-сервера; секция `c1json` считает по `decode_ms` движка |
| Разные кванты | `seppia` работает на `IQ4_XS` (19,3 ГиБ), `Strata` и `llama.cpp` — на `IQ3_XXS` (14,8 ГиБ), `vLLM` — на W4A16-чекпойнте safetensors с FP8 PLE |
| Строки vLLM | Сняты на **двух** картах (TP2/PP2), не на трёх; агрегат 1 697 идёт с окном 8K, поэтому он не сравнивается напрямую с батчем на 256K |
| Число прогонов | Большинство ячеек — 1 прогон; A/B (драфтинг, сэмплинг) — по 3 прогона, разброс ±0,5% |
| Драфтер в батче | Многокарточный батч работает на `MTP`, не на `DFlash2`, из-за ограничения layer split |
| Исключено | `HumanEval` и `Vision` не заявляются; **контекст 1M заявляется только на `seal2`** — на `int8` KV падает в генерации |

---

## Документация

| Документ | Содержание |
| :--- | :--- |
| [`docs/single-rtx-3090-benchmarks.md`](docs/single-rtx-3090-benchmarks.md) | Всё про **одну** 3090: 644,6 tok/s, контекст 512K, точные флаги, бюджет VRAM |
| [`docs/faq.md`](docs/faq.md) | Короткие ответы: влезает ли в 24 ГБ, какой движок, DFlash2 против MTP, без NVLink, 8 агентов, какой квант |
| [`docs/stages.md`](docs/stages.md) | Хронологический лог на 21 этап со всеми замерами и оговорками |
| [`docs/engines.md`](docs/engines.md) | 6 проверенных движков + 7 разобранных проектов: версии, флаги, ограничения |
| [`docs/weights.md`](docs/weights.md) | Наборы весов, драфтеры, размеры на диске и особенности форматов |
| [`docs/repos.md`](docs/repos.md) | Ревизия 13 сторонних репозиториев, заявленные цифры против моих замеров, проверка 404 |
| [`docs/methodology.md`](docs/methodology.md) | Железо, промпты (B-tree, короткий код, `c1json`, needle, concurrency), правила подсчёта и поправки при сравнении с чужими замерами |
| [`docs/setup.md`](docs/setup.md) | Команды запуска, порты, 3-GPU батч-лончер, рецепт vLLM TP2/PP2, сборка паков |
| [`bench/`](bench/README.md) | Харнесс: панель из 7 проверок, короткий/длинный код, иголки, батч, отказы — Python без зависимостей |
| [`bench/agent_loop.md`](bench/agent_loop.md) | Агентный цикл: протокол, 9 задач, определения метрик и чего он не мерит |
| [`bench/results/`](bench/results/README.md) | Сырой JSONL агентных прогонов (строка на попытку) и сгенерированный CSV |
| [`benchmarks/results.json`](benchmarks/results.json) | Те же цифры в машиночитаемом JSON — с условиями и ссылкой на источник |
| [`benchmarks/raw/`](benchmarks/raw/README.md) | Сырые артефакты (панели, прогоны `c1json`, логи vLLM/Strata) + `runs.csv`, строка на запрос |
| [`logs/`](logs/README.md) | Логи старта движков и снимок стенда (драйвер, PCIe, топология, P2P) |
| [`scripts/`](scripts) | Лончеры, которыми сняты таблицы |

---

## Лицензия

MIT — см. [`LICENSE`](LICENSE). Сторонние движки, кванты и веса сохраняют собственные лицензии; ссылки приведены в [`docs/engines.md`](docs/engines.md) и [`docs/weights.md`](docs/weights.md).

---

<div align="center">

<sub><a href="https://github.com/sayomiyori">@sayomiyori</a> · <a href="README.md">English</a> · <a href="docs/single-rtx-3090-benchmarks.md">Одна 3090</a> · <a href="docs/faq.md">FAQ</a> · <a href="docs/stages.md">Лог 21 этапа</a> · <a href="llms.txt">llms.txt</a> · <a href="https://github.com/sayomiyori/3x3090-ai-lab">3x3090-ai-lab</a></sub>

</div>
