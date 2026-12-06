FROM python:3.12.16-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt
COPY . . 

FROM python:3.12.16-slim
WORKDIR /app
#hadolint ignore=DL3008
RUN addgroup --system app && adduser --system --ingroup app app
#hadolint ignore=DL3008
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*
USER app
COPY --from=build /install /usr/local/
COPY --from=build /app /app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
CMD curl -f http://localhost:8080/health || exit 1
CMD [ "python" , "wsgi.py" ]