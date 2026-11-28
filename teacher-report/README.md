# Teacher report

The teacher report is now a live dashboard served by the MCP server. See [../mcp-server/README.md](../mcp-server/README.md).

![Teacher dashboard with the sample data](../docs/teacher-dashboard.png)

This folder holds the sample data:

- `sample_reports.jsonl`: seven show-and-tell sessions ("What did you do on the weekend?"), one per child, each with the full conversation. Each child has a different main struggle: pronunciation (Aina, Mei Ling), hesitation (Wei Jie, Arjun), grammar (Ben), wrong words (Priya), and none (Siti).

Load it into the dashboard:

```bash
cd mcp-server && source .venv/bin/activate && python server.py --seed
```

Then open http://localhost:8765/dashboard.
