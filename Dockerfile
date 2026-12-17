# Etap 1: budowa koła (wheel)
FROM python:3.13-slim AS build
WORKDIR /src
COPY pyproject.toml ./
COPY src ./src
RUN pip wheel --no-deps -w /dist .

# Etap 2: lekki obraz uruchomieniowy, użytkownik bez uprawnień roota
FROM python:3.13-slim
RUN useradd --create-home --uid 10001 app
COPY --from=build /dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm /tmp/*.whl
USER app
ENTRYPOINT ["logstat"]
