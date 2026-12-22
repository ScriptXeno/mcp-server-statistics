# MCP server statistics (December 2026)

Totals from two full snapshots taken on 13 and 14 December 2026:

- every public, non-fork GitHub repository with the topic `mcp-server` (55,437), from GitHub's search API, split by creation date to get past the 1,000-result limit;
- every entry of the [official MCP Registry](https://registry.modelcontextprotocol.io/) (349,616 versions of 91,340 names; 90,004 active).

Write-up: [MCP Server Statistics: More Than Half Have Zero GitHub Stars](https://scriptxeno.github.io/posts/mcp-server-statistics/) (ScriptXeno).

## Files

- `summary-2026-12.txt`: every figure used in the post, plus counts by month, language, licence, package type and host.
- `mcp_stats.py`: the script that makes it (Python standard library) from saved API pages.

## Limits

Servers without the topic are missing from the GitHub side, and the topic includes apps that only offer MCP as one feature. "No push" uses `pushed_at` on any branch. No server was contacted, so nothing here says whether a server works or is safe. A check of 30 random repositories against live GitHub on 23 December matched on 29; the other had gained a detected language.

## Licence

Code MIT. Data CC BY 4.0: cite "ScriptXeno, MCP server statistics, December 2026" and link the post.
