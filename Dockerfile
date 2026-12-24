FROM python:3.12-slim
WORKDIR /app
ENV HOST=0.0.0.0 PORT=8000 AGENT_DB=/app/data/state.db PYTHONUNBUFFERED=1
RUN groupadd -g 10001 agent && useradd -u 10001 -g agent -M agent && mkdir -p /app/data && chown -R agent:agent /app
COPY agent/ agent/
COPY web/ web/
USER agent
EXPOSE 8000
CMD ["python","-m","agent.server"]
