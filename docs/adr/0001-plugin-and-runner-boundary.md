# Separate plugin distribution from loop execution

The marketplace plugin packages reusable skills and Copilot agents, while a small CLI runner owns repeated fresh-context execution and resumable loop state. A plugin alone is not a process supervisor, and keeping execution separate lets the desktop app remain an interactive planning/review surface while the CLI runs bounded iterations.
