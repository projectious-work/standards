# Start a project

> Create a repository with a working program, tools, tests, and the installed standards.


```sh
git clone --branch {{< param version >}} https://github.com/projectious-work/standards /tmp/standards
python3 /tmp/standards/scripts/standards.py new-project ../billing-api --language python
```

The folder must be new or empty. The command downloads nothing. It ends with the commands that install the libraries and
run the checks; they need the tools of the language.

| `--language` | Project |
|---|---|
| `python`, `typescript`, `go`, `rust`, `zig`, `c`, `cpp` | A small program with tests |
| `web` | Pages with HTML and CSS |

A Go project also takes `--module`, the path of its module. You may use the templates without a notice (0BSD).

## Use another library

The [language guides](../../rules/languages/_index.md) recommend a library for each topic. A project names another
one in `standards.toml`:

```toml
[libraries.python]
http-client = "aiohttp"
```


---
Source: https://projectious-work.github.io/standards/docs/guides/new-project/index.md
