# Scenariusz prezentacji i demo (15 min)

## Harmonogram (16 slajdów, 15 min)

| Czas | Slajdy | Co |
|---|---|---|
| 0:00–1:45 | 1–2 | Wstęp i pytanie do sali |
| 1:45–7:00 | 3–9 | Teoria: pojęcia, pipeline, GitHub Actions, Jenkins, porównanie |
| 7:00–11:30 | 10 | **Demo na żywo** (niżej) |
| 11:30–13:30 | 11–13 | Atak na tj-actions, zasady bezpieczeństwa, DORA |
| 13:30–15:00 | 14–15 | Quiz „znajdź 4 problemy”, podsumowanie i pytania |

**Kolejność demo, żeby nie czekać na CI (ok. 1 min 20 s):** push PR z błędem → od razu Jenkins → powrót do PR, gdzie testy są już czerwone → `git revert` → zielony wynik sprawdzasz po quizie.

## Przygotowanie (dzień wcześniej, nie na zajęciach)

Repozytorium jest już na GitHubie (publiczne), CI na `main` przechodzi, a ruleset „Ochrona main”
wymaga PR i zielonych checków `lint` oraz `test (3.13)`. Na `main` nie da się już pushować bezpośrednio.

**Na Windowsie wszystkie polecenia uruchamiaj w terminalu WSL (Ubuntu)**, nie w PowerShellu:
`make`, `sed` i ścieżki `.venv/bin/...` są linuksowe.

1. Sklonuj repo do WSL i sprawdź, że działa lokalnie:
   ```bash
   git clone https://github.com/KrasnyIwanowicz/cicd-demo.git ~/cicd-demo
   cd ~/cicd-demo
   sudo apt install -y make python3-venv     # jeśli brakuje
   make venv && make lint && make test
   ```
2. Zainstaluj i zaloguj GitHub CLI (potrzebne do `gh pr create`):
   ```bash
   sudo apt install -y gh
   gh auth login        # GitHub.com → HTTPS → zaloguj przez przeglądarkę
   ```
   Bez `gh` PR otworzysz przyciskiem „Compare & pull request” na stronie repo.
3. Jenkins (Docker Desktop z integracją WSL; pierwsza budowa obrazu pobiera wtyczki, ok. 3–5 min):
   ```bash
   cd ~/cicd-demo/jenkins
   cp .env.example .env        # wpisz własne hasło w ADMIN_PASSWORD
   docker compose up -d --build
   docker compose logs -f      # czekaj na "Jenkins is fully up and running", Ctrl+C
   ```
   Wejdź na http://localhost:8080 (login `admin`), otwórz zadanie **logstat** i kliknij **Build Now** raz.
   Pierwsze uruchomienie rejestruje trigger `pollSCM` z Jenkinsfile. Przy etapie Deploy kliknij **Wdrażaj**.
4. Zwaliduj Jenkinsfile linterem Jenkinsa:
   ```bash
   curl -u admin:HASLO -X POST -F "jenkinsfile=<../Jenkinsfile" \
     http://localhost:8080/pipeline-model-converter/validate
   # oczekiwany wynik: "Jenkinsfile successfully validated."
   ```
5. **Plan B jest gotowy:** PR #4 „[Plan B] Zmiana progu wykrywania” ma na stałe czerwone testy
   i zablokowany merge: https://github.com/KrasnyIwanowicz/cicd-demo/pull/4. Nie scalaj go.
   Dodatkowo nagraj Jenkinsa (Win+Alt+R w Xbox Game Bar), bo jego nie da się pokazać bez laptopa z Dockerem.
6. Rano przed zajęciami: `docker compose up -d` w `~/cicd-demo/jenkins` i sprawdź http://localhost:8080.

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
sed -i 's/n >= threshold/n > threshold/' src/logstat/parser.py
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
- Pokaż przebieg w **Pipeline Graph** (albo Stage View): `Setup` → `Quality` (Lint i Test równolegle) → `Package` → `Deploy (symulacja)`.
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
