# logstat — projekt demo CI/CD

![CI](https://github.com/KrasnyIwanowicz/cicd-demo/actions/workflows/ci.yml/badge.svg)

Małe narzędzie CLI, które liczy nieudane logowania SSH w `/var/log/auth.log` i wskazuje adresy IP
z podejrzaną liczbą prób (brute force). Projekt pokazuje **ten sam pipeline** w dwóch narzędziach:
GitHub Actions i Jenkins.

```bash
make venv                                  # środowisko wirtualne + zależności
make lint                                  # ruff: styl i błędy statyczne
make test                                  # pytest + pokrycie >= 90% + raport JUnit
.venv/bin/logstat sample/auth.log -t 3     # 203.0.113.7  4 / 198.51.100.23  3
sudo .venv/bin/logstat /var/log/auth.log   # na prawdziwym systemie (Debian/Ubuntu)
```

## Struktura

| Plik | Rola |
|---|---|
| `src/logstat/` | kod aplikacji |
| `tests/` | testy jednostkowe i testy CLI (pytest) |
| `Makefile` | jedno źródło poleceń dla programisty, GHA i Jenkinsa |
| `.github/workflows/ci.yml` | CI: lint → testy (macierz Python 3.12/3.13/3.14) → obraz Docker + smoke test |
| `.github/workflows/release.yml` | CD: tag `v*` → obraz w ghcr.io + GitHub Release |
| `.github/dependabot.yml` | cotygodniowe PR z aktualizacjami akcji i pakietów |
| `Jenkinsfile` | Declarative Pipeline: równoległe Lint/Test, artefakt, deploy z ręczną akceptacją |
| `jenkins/` | Jenkins LTS w Dockerze, skonfigurowany kodem (JCasC + Job DSL) |
| `.gitattributes` | końcówki linii LF także po klonie na Windowsie |
| `Dockerfile` | wieloetapowy obraz, użytkownik bez roota |
| `DEMO.md` | scenariusz prezentacji krok po kroku |
