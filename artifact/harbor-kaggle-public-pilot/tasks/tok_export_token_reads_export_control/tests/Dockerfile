# Verifier environment: public AuthZBench-SaaS scorer and app code only.
# Generated file; not Harbor verifier/scorer parity evidence.
FROM python:3.11-slim
WORKDIR /workspace
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/tests
COPY test.sh /tests/test.sh
COPY task_manifest.json /tests/task_manifest.json
COPY authzbench /tests/authzbench
COPY apps /tests/apps
RUN chmod +x /tests/test.sh
