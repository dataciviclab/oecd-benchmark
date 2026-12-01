# Dashboard Streamlit OECD Benchmark.
#
# Il build context e' la RADICE del repo, non `dashboard/`: a runtime la
# dashboard legge `registry/registry.json` e il peer set del contratto
# (compose/oecd-confronto/support/peer_set.csv), che stanno fuori da dashboard/.
#
#   docker build -f dashboard/Dockerfile -t oecd-dashboard .
#   docker run --rm -p 8501:8501 oecd-dashboard
#
# `sources.py` sta in /app e calcola `Path(__file__).parent.parent` = `/`,
# quindi `/registry/` e `/compose/` devono esistere a quel livello.
#
# git serve a pip: lab-connectors arriva da `git+https://…`.

FROM python:3.12-slim

WORKDIR /app

# git e' richiesto da `lab-connectors @ git+https://…` in requirements.txt:
# l'immagine slim non lo include e senza git il pip install fallisce.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

COPY dashboard/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY dashboard/ .

COPY registry/ /registry/
COPY compose/oecd-confronto/support/ /compose/oecd-confronto/support/

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
