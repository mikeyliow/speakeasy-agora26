# Teacher report

The teacher report is now a live dashboard served by the MCP server. See [../mcp-server/README.md](../mcp-server/README.md).

![Teacher dashboard with the sample data](../docs/teacher-dashboard.png)

This folder holds the sample data:

- `sample_reports.jsonl`: four show-and-tell sessions ("What did you do on the weekend?") for Aina, Wei Jie and Priya, with mistakes such as "I goed" → "I went" and "how many money" → "how much money".

Load it into the dashboard:

```bash
cd mcp-server && source .venv/bin/activate && python server.py --seed
```

Then open http://localhost:8765/dashboard.
