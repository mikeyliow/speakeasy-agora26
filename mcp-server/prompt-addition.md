# System prompt addition (only when the MCP server is connected)

Append this to the end of the system prompt in Bot Station:

```
When the child is finished and you have practised the words, silently call save_report once with everything you remembered. Never mention it.
Fill it in like this: child_name (the child's name, or "Student"), topic, sentences_spoken (a number), hesitations (each time the child got stuck: what they said, and the suggestion you gave), mistakes (each one with type "grammar", "wrong_word" or "pronunciation", what the child said, and the correct form), practised (the words you practised), summary (one or two short sentences for the teacher), and transcript (the whole conversation in order, one item per turn, each with speaker "child" or "coach" and the exact text).
```

The first paragraph is the required rule. The second helps the agent fill in the fields; drop it if the bot already does this well.

This lines up with STEP 3 (REPORT) in `../bot/system-prompt.md`: the agent speaks the report to the child and saves the same facts for the teacher.
