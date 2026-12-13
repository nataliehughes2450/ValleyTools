# ValleyTools

Count text with Python 3.8+; no dependencies or installation needed.

```sh
python app.py notes.txt
# For a file containing "hello world" followed by a newline:
# {"characters": 12, "lines": 1, "words": 2}

python app.py --help
python -m unittest -v
```

## Counting rules

- Input must be UTF-8. Unreadable or invalid files produce a stderr error and exit status 2.
- An optional leading UTF-8 byte-order mark (BOM) is ignored when reading files; interior BOMs are preserved.
- Lines follow Python's `str.splitlines()`: an empty file has zero lines; a final newline adds no extra line.
- Words are separated by whitespace.
- Characters count Unicode code points, including whitespace, not bytes.
- CRLF and CR line endings are normalized to LF before counting.
- The entire file is read into memory; use this for small text files.

For Python use, import `summarize` from `app` and pass a string. Direct calls count the string as supplied, without newline normalization or BOM removal.

Maintained by Elang Halim, Depok.
