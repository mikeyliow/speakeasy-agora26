# SpeakEasy teacher dashboard + MCP server (one process).
FROM python:3.12-slim
WORKDIR /app
COPY mcp-server/requirements.txt mcp-server/requirements.txt
RUN pip install --no-cache-dir -r mcp-server/requirements.txt
COPY mcp-server/server.py mcp-server/server.py
COPY teacher-report/sample_reports.jsonl teacher-report/sample_reports.jsonl
COPY docs/demo.mp4 docs/demo.mp4
# The platform sets PORT. --seed loads the sample students on every start.
CMD ["python", "mcp-server/server.py", "--seed"]
