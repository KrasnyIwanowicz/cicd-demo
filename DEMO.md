# Scenariusz prezentacji i demo (15 min)

## Harmonogram

| Czas | Co | Slajdy |
|---|---|---|
| 0:00–1:00 | Pytanie na start do sali: „Kto oddał projekt, który u niego działał, a u prowadzącego nie?” | 1–2 |
| 1:00–5:30 | Teoria: CI / Continuous Delivery / Continuous Deployment, anatomia pipeline'u, GitHub Actions, Jenkins | 3–8 |
| 5:30–6:00 | Porównanie GHA vs Jenkins | 9 |
| 6:00–11:00 | **Demo na żywo** (niżej) | 10 |
| 11:00–13:00 | Bezpieczeństwo pipeline'u (tj-actions), metryki DORA, dobre praktyki | 11–13 |
| 13:00–15:00 | Quiz „znajdź 3 błędy w workflow”, pytania | 14–15 |

## Przygotowanie (dzień wcześniej, nie na zajęciach)

1. Utwórz **publiczne** repo na GitHubie, np. `cicd-demo` (na publicznych repo standardowe runnery są darmowe).
   ```bash
   cd cicd-demo
   git add . && git commit -m "Initial commit"
   git remote add origin git@github.com:KrasnyIwanowicz/cicd-demo.git
   git push -u origin main
   ```
2. Sprawdź, że workflow **CI** na zakładce *Actions* jest zielony.
3. Włącz ochronę gałęzi: *Settings → Rules → Rulesets → New branch ruleset*, cel `main`,
   zaznacz **Require a pull request** i **Require status checks to pass** (dodaj `lint` i `test (3.13)`).
4. Jenkins (pierwsza budowa obrazu pobiera wtyczki, ok. 3–5 min):
   ```bash
   cd jenkins
   cp .env.example .env        # wpisz hasło i URL swojego repo
   docker compose up -d --build
   docker compose logs -f      # czekaj na "Jenkins is fully up and running"
   ```
   Wejdź na http://localhost:8080 (login `admin`), otwórz zadanie **logstat** i kliknij **Build Now** raz.
   Pierwsze uruchomienie rejestruje trigger `pollSCM` z Jenkinsfile.
5. Zwaliduj Jenkinsfile linterem Jenkinsa:
   ```bash
   curl -u admin:HASLO -X POST -F "jenkinsfile=<Jenkinsfile" \
     http://localhost:8080/pipeline-model-converter/validate
   # oczekiwany wynik: "Jenkinsfile successfully validated."
   ```
6. **Plan B:** nagraj całe demo (OBS lub `asciinema rec demo.cast`) i zrób zrzuty ekranu z zakładki Actions
   i Stage View. Wi-Fi na sali bywa zawodne, a nagranie ratuje 30% punktów za formę.

## Demo na żywo (5 min)

Dwa okna: terminal z dużą czcionką (Ctrl + `+`, min. 20 pt) i przeglądarka z repo.

**Krok 1 — lokalnie to samo co w CI (30 s)**
```bash
make venv && make lint && make test
```
Powiedz: „Pipeline nie robi niczego magicznego. Uruchamia te same polecenia z Makefile, tylko na czystej maszynie i przy każdym pushu.”

**Krok 2 — błąd trafia do PR i CI go łapie (2 min)**
```bash
git switch -c demo/bug
sed -i 's/if n >= threshold/if n > threshold/' src/logstat/parser.py
git commit -am "Zmiana progu wykrywania"
git push -u origin demo/bug
gh pr create --fill            # albo przycisk "Compare & pull request" w przeglądarce
```
W przeglądarce pokaż kolejno:
- zakładkę *Checks* w PR: `lint` zielony, 3 zadania `test` z macierzy czerwone,
- log kroku `make test`: `FAILED test_suspicious_threshold_is_inclusive`,
- przycisk **Merge** zablokowany przez ruleset.

**Krok 3 — poprawka (40 s)**
```bash
git revert --no-edit HEAD && git push
```
Checks zmieniają się na zielone. Zaznacz: zadanie `docker` buduje obraz i robi smoke test na `sample/auth.log`.

**Krok 4 — Jenkins (1,5 min)**
- http://localhost:8080 → **logstat** → **Build Now**.
- Pokaż **Stage View**: `Setup` → `Quality` (Lint i Test równolegle) → `Package` → `Deploy (symulacja)`.
- Etap Deploy czeka na **ręczną akceptację** (`input`). To różnica między *Continuous Delivery* (ktoś klika) a *Continuous Deployment* (bez kliknięcia).
- Pokaż *Test Result* (z `junit`) i artefakt `.whl` (z `archiveArtifacts`).

**Bonus, jeśli zostanie czas — CD przez tag**
```bash
git switch main && git pull
git tag v1.0.0 && git push origin v1.0.0
```
Workflow **Release** publikuje obraz w `ghcr.io` i tworzy wydanie z notatkami.

## Pytania, które mogą paść (przygotowane odpowiedzi)

- **„Czym się różni CI od CD?”** CI to częsta integracja z automatyczną budową i testami. Continuous Delivery to gotowość do wydania w każdej chwili, a wydanie zatwierdza człowiek. Continuous Deployment wdraża automatycznie każdą zmianę, która przeszła pipeline.
- **„Po co Jenkins, skoro jest GitHub Actions?”** Działa we własnej infrastrukturze (dane i sieć wewnętrzna), nie zależy od dostawcy repozytorium, ma ok. 2000 wtyczek. Kosztem jest utrzymanie: aktualizacje, wtyczki, bezpieczeństwo kontrolera.
- **„Czy można odpalić GitHub Actions lokalnie?”** Tak, narzędziem `act` (nektos/act) w Dockerze, np. `act -j lint`. Odwzorowanie runnera nie jest jednak w 100% wierne.
- **„Dlaczego `|| true` w smoke teście?”** `logstat` zwraca kod 1, gdy znajdzie podejrzane IP. W CI każdy niezerowy kod przerywa krok, więc sprawdzamy treść wyniku.
- **„Dlaczego buildy na kontrolerze Jenkinsa?”** Tylko na potrzeby demo. W produkcji kontroler ma 0 executorów, a buildy idą na osobne agenty.
