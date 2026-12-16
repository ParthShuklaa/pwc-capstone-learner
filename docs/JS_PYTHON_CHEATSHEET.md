# JavaScript to Python in 10 minutes

| You know (JS/Node) | Python here |
| --- | --- |
| `npm install` / `package.json` | `pip install -r requirements.txt` / `requirements.txt` |
| `node_modules` per project | a virtual env: `python -m venv .venv` then activate it |
| `const x = 5` | `x = 5` (no keyword, no semicolon) |
| `{ name: 'A' }` object | `{"name": "A"}` dict; read with `d["name"]` or `d.get("name")` |
| `[1, 2].map(x => x * 2)` | `[x * 2 for x in [1, 2]]` |
| `` `Hello ${name}` `` | `f"Hello {name}"` |
| `async function f() { await g() }` | `async def f(): await g()` |
| Blocks with `{ }` | Blocks with indentation (4 spaces) |
| `null`, `undefined` | `None` |
| `try { } catch (e) { }` | `try: ... except Exception as e: ...` |
| `module.exports` / `require` | `from app.llm import LLMClient` |
| Express `app.post('/runs', handler)` | FastAPI `@app.post("/runs")` above a function |
| zod schema | Pydantic `BaseModel` |
| Jest `test('...', () => {})` | pytest `def test_...():` with plain `assert` |
| `process.env.X` | `os.getenv("X")` |
| `new OpenAI({ baseURL })` | `OpenAI(base_url=...)`: same SDK, same parameters |
